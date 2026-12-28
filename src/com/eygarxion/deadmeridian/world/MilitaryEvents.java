package com.eygarxion.deadmeridian.world;

import com.eygarxion.deadmeridian.DeadMeridian;
import com.eygarxion.deadmeridian.block.Sleepable;
import com.eygarxion.deadmeridian.entity.Bandit;
import com.eygarxion.deadmeridian.entity.Soldier;
import com.eygarxion.deadmeridian.entity.Survivor;
import com.eygarxion.deadmeridian.entity.Trades;
import com.eygarxion.deadmeridian.registry.ModEntities;
import com.eygarxion.deadmeridian.registry.ModTags;
import com.eygarxion.deadmeridian.story.StoryEvents;
import com.eygarxion.deadmeridian.world.structure.FlatJigsawStructure;
import net.minecraft.core.BlockPos;
import net.minecraft.core.Direction;
import net.minecraft.core.Holder;
import net.minecraft.core.registries.Registries;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.tags.TagKey;
import net.minecraft.util.RandomSource;
import net.minecraft.world.entity.Entity;
import net.minecraft.world.entity.Mob;
import net.minecraft.world.entity.MobSpawnType;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.level.ChunkPos;
import net.minecraft.world.level.Level;
import net.minecraft.world.level.biome.Biome;
import net.minecraft.world.level.levelgen.Heightmap;
import net.minecraft.world.level.levelgen.structure.BoundingBox;
import net.minecraft.world.level.levelgen.structure.Structure;
import net.minecraft.world.level.levelgen.structure.StructurePiece;
import net.minecraft.world.level.levelgen.structure.StructureStart;
import net.minecraft.world.phys.AABB;
import net.neoforged.bus.api.SubscribeEvent;
import net.neoforged.neoforge.common.Tags;
import net.neoforged.neoforge.event.EventHooks;
import net.neoforged.neoforge.event.entity.EntityJoinLevelEvent;
import net.neoforged.neoforge.event.tick.LevelTickEvent;

import java.util.ArrayList;
import java.util.HashSet;
import java.util.List;
import java.util.Set;

public final class MilitaryEvents {
    private static final TagKey<Structure> SAFE_ZONE = TagKey.create(Registries.STRUCTURE, DeadMeridian.id("safe_zone"));
    private static final int[][] PROBES = {{0, 0}, {48, 0}, {-48, 0}, {0, 48}, {0, -48}, {96, 0}, {-96, 0}, {0, 96}, {0, -96}, {64, 64}, {-64, 64},
            {64, -64}, {-64, -64}};
    private static final int GATE_INSET = 7;
    private static final int CORNER_INSET = 13;
    private static final int POST_RADIUS = 9;
    private static final long REFILL = 24000L * 2;
    private static final int GUARD_TARGET = 4;
    private static final int PROFESSOR_GUARDS = 6;
    private static final int PATROL_CAP = 3;
    private static final double STRAY = 48.0;
    private static final int CIVILIAN_TARGET = 5;
    private static final int PATROL_INTERVAL = 600;
    private static final float PATROL_CHANCE = 0.006F;
    private static final long PATROL_GRACE = 24000L;
    private static final double PATROL_CLEAR = 112.0;
    private static final double DESPAWN_FAR = 176.0;

    private MilitaryEvents() {
    }

    @SubscribeEvent
    public static void onLevelTick(LevelTickEvent.Post event) {
        if (!(event.getLevel() instanceof ServerLevel level) || level.dimension() != Level.OVERWORLD) {
            return;
        }
        long time = level.getGameTime();
        if (time % 100 == 13) {
            scanZones(level);
        }
        if (time % 200 == 41) {
            cleanup(level);
        }
        if (time > PATROL_GRACE && time % PATROL_INTERVAL == 77 && level.getRandom().nextFloat() < PATROL_CHANCE) {
            List<ServerPlayer> players = level.players().stream().filter(player -> !player.isSpectator()).toList();
            if (!players.isEmpty()) {
                tryPatrol(level, players.get(level.getRandom().nextInt(players.size())));
            }
        }
    }

    @SubscribeEvent
    public static void onJoin(EntityJoinLevelEvent event) {
        if (event.loadedFromDisk() || !(event.getLevel() instanceof ServerLevel level) || level.dimension() != Level.OVERWORLD) {
            return;
        }
        Entity entity = event.getEntity();
        boolean hostile = entity instanceof Mob mob && mob.getType().is(ModTags.ZOMBIES) || entity instanceof Bandit && !(entity instanceof Soldier);
        if (hostile && SafeZones.get(level).inside(entity.getX(), entity.getZ(), 6)) {
            event.setCanceled(true);
        }
    }

    private static void scanZones(ServerLevel level) {
        SafeZones zones = SafeZones.get(level);
        var registry = level.registryAccess().registryOrThrow(Registries.STRUCTURE);
        Set<BlockPos> seen = new HashSet<>();
        for (ServerPlayer player : level.players()) {
            BlockPos origin = player.blockPosition();
            for (int[] probe : PROBES) {
                BlockPos pos = origin.offset(probe[0], 0, probe[1]);
                if (!Chunks.ready(level, pos)) {
                    continue;
                }
                for (StructureStart start : level.structureManager().startsForStructure(new ChunkPos(pos),
                        structure -> registry.wrapAsHolder(structure).is(SAFE_ZONE))) {
                    BoundingBox box = BoundingBox.encapsulatingBoxes(start.getPieces().stream().map(StructurePiece::getBoundingBox).toList())
                            .orElse(start.getBoundingBox());
                    int offset = start.getStructure() instanceof FlatJigsawStructure flat ? flat.floorOffset() : 1;
                    BlockPos center = new BlockPos(box.getCenter().getX(), box.minY() + 2 - offset, box.getCenter().getZ());
                    if (!seen.add(center)) {
                        continue;
                    }
                    int radius = Math.max(box.getXSpan(), box.getZSpan()) / 2;
                    ResourceLocation key = registry.getKey(start.getStructure());
                    int kind = key != null && key.getPath().contains("desert") ? 0 : key != null && key.getPath().contains("professor") ? 2 : 1;
                    SafeZones.Zone zone = zones.register(center, radius, kind);
                    if (!loaded(level, box)) {
                        continue;
                    }
                    if (kind == 2) {
                        StoryEvents.ensureProfessor(level);
                    }
                    if ((level.getGameTime() - zone.populated > REFILL || zone.populated == 0) && populate(level, zone, box)) {
                        zones.markPopulated(zone, level.getGameTime());
                    }
                }
            }
        }
    }

    private static boolean loaded(ServerLevel level, BoundingBox box) {
        for (int x = box.minX() >> 4; x <= box.maxX() >> 4; x++) {
            for (int z = box.minZ() >> 4; z <= box.maxZ() >> 4; z++) {
                if (!Chunks.ready(level, x, z) || !level.areEntitiesLoaded(ChunkPos.asLong(x, z))) {
                    return false;
                }
            }
        }
        return true;
    }

    private static boolean populate(ServerLevel level, SafeZones.Zone zone, BoundingBox box) {
        RandomSource random = level.getRandom();
        int inner = Math.max(8, zone.radius - 8);
        AABB area = AABB.of(box).inflate(8.0);
        int scale = zone.kind == 2 ? 2 : 1;
        int guardTarget = zone.kind == 2 ? PROFESSOR_GUARDS : GUARD_TARGET;
        int civilianTarget = CIVILIAN_TARGET * scale;
        int camo = zone.kind == 0 ? Soldier.DESERT : Soldier.FOREST;
        posts(level, zone, box, guardTarget, camo, random);
        boolean guarded = level.getEntitiesOfClass(Soldier.class, area.inflate(STRAY), Soldier::guard).size() >= guardTarget;
        int civilians = level.getEntitiesOfClass(Survivor.class, area, Survivor::isAlive).size();
        List<BlockPos> beds = civilians < civilianTarget ? beds(level, zone, inner) : List.of();
        int settled = civilians;
        for (int i = civilians; i < civilianTarget; i++) {
            BlockPos spot = beds.isEmpty() ? null : spot(level, beds.get(random.nextInt(beds.size())).atY(zone.center.getY()), 2, random,
                    zone.center.getY());
            if (spot == null) {
                spot = spot(level, zone.center, inner, random, zone.center.getY());
            }
            if (spot == null) {
                continue;
            }
            Survivor survivor = ModEntities.SURVIVOR.get().create(level);
            if (survivor == null) {
                continue;
            }
            survivor.moveTo(spot.getX() + 0.5, spot.getY(), spot.getZ() + 0.5, random.nextFloat() * 360.0F, 0.0F);
            EventHooks.finalizeMobSpawn(survivor, level, level.getCurrentDifficultyAt(spot), MobSpawnType.STRUCTURE, null);
            survivor.setMale(random.nextInt(5) < 2);
            if (zone.kind == 2) {
                survivor.setRole((i + 1) % Trades.ROLES.length);
            }
            survivor.settle(zone.center, inner);
            survivor.setPersistenceRequired();
            level.addFreshEntity(survivor);
            settled++;
        }
        return guarded && settled >= civilianTarget;
    }

    private static List<BlockPos> beds(ServerLevel level, SafeZones.Zone zone, int reach) {
        List<BlockPos> found = new ArrayList<>();
        for (BlockPos pos : BlockPos.betweenClosed(zone.center.offset(-reach, 0, -reach), zone.center.offset(reach, 0, reach))) {
            if (Sleepable.is(level.getBlockState(pos))) {
                found.add(pos.immutable());
            }
        }
        return found;
    }

    private static void posts(ServerLevel level, SafeZones.Zone zone, BoundingBox box, int target, int camo, RandomSource random) {
        int y = zone.center.getY();
        int midX = box.getCenter().getX();
        int midZ = box.getCenter().getZ();
        int[][] spots = {{midX, box.minZ() + GATE_INSET}, {midX, box.maxZ() - GATE_INSET}, {box.minX() + GATE_INSET, midZ},
                {box.maxX() - GATE_INSET, midZ}, {box.minX() + CORNER_INSET, box.minZ() + CORNER_INSET},
                {box.maxX() - CORNER_INSET, box.minZ() + CORNER_INSET}, {box.minX() + CORNER_INSET, box.maxZ() - CORNER_INSET},
                {box.maxX() - CORNER_INSET, box.maxZ() - CORNER_INSET}, {midX - 6, midZ + 6}, {midX + 6, midZ - 6}};
        List<Soldier> guards = level.getEntitiesOfClass(Soldier.class, AABB.of(box).inflate(STRAY), Soldier::guard);
        int spawned = 0;
        for (int i = 0; i < spots.length && guards.size() + spawned < target; i++) {
            BlockPos post = new BlockPos(spots[i][0], y, spots[i][1]);
            boolean manned = false;
            for (Soldier guard : guards) {
                if (guard.post() != null && guard.post().distManhattan(post) < 6) {
                    manned = true;
                    break;
                }
            }
            if (!manned && spawnSquad(level, post, 3, 1, camo, post, POST_RADIUS, random)) {
                spawned++;
            }
        }
    }

    private static boolean spawnSquad(ServerLevel level, BlockPos around, int spread, int size, int camo, BlockPos post, int postRadius,
            RandomSource random) {
        BlockPos spot = spot(level, around, spread, random, post != null ? post.getY() : Integer.MAX_VALUE);
        if (spot == null) {
            return false;
        }
        Soldier leader = ModEntities.SOLDIER.get().create(level);
        if (leader == null) {
            return false;
        }
        leader.setCamo(camo);
        leader.moveTo(spot.getX() + 0.5, spot.getY(), spot.getZ() + 0.5, random.nextFloat() * 360.0F, 0.0F);
        EventHooks.finalizeMobSpawn(leader, level, level.getCurrentDifficultyAt(spot), MobSpawnType.EVENT, null);
        if (post != null) {
            leader.station(post, postRadius);
        } else {
            leader.setRoute(route(level, spot, random));
        }
        level.addFreshEntity(leader);
        leader.recruit(level, random, size - 1, level.getCurrentDifficultyAt(spot));
        return true;
    }

    private static List<BlockPos> route(ServerLevel level, BlockPos center, RandomSource random) {
        List<BlockPos> points = new ArrayList<>();
        int count = 4 + random.nextInt(3);
        double offset = random.nextDouble() * Math.PI * 2.0;
        for (int i = 0; i < count; i++) {
            double angle = offset + i * Math.PI * 2.0 / count;
            int r = 22 + random.nextInt(20);
            int x = center.getX() + (int) (Math.cos(angle) * r);
            int z = center.getZ() + (int) (Math.sin(angle) * r);
            points.add(new BlockPos(x, level.getHeight(Heightmap.Types.MOTION_BLOCKING_NO_LEAVES, x, z), z));
        }
        return points;
    }

    private static BlockPos spot(ServerLevel level, BlockPos center, int spread, RandomSource random, int maxY) {
        for (int attempt = 0; attempt < 32; attempt++) {
            int x = center.getX() + random.nextInt(spread * 2 + 1) - spread;
            int z = center.getZ() + random.nextInt(spread * 2 + 1) - spread;
            if (!Chunks.ready(level, new BlockPos(x, 0, z))) {
                continue;
            }
            int y = maxY == Integer.MAX_VALUE ? level.getHeight(Heightmap.Types.MOTION_BLOCKING_NO_LEAVES, x, z) : ground(level, x, z, maxY);
            if (y == Integer.MIN_VALUE) {
                continue;
            }
            BlockPos pos = new BlockPos(x, y, z);
            if (maxY != Integer.MAX_VALUE && level.getHeight(Heightmap.Types.MOTION_BLOCKING_NO_LEAVES, x, z) > y + 8) {
                continue;
            }
            if (level.getFluidState(pos.below()).isEmpty() && level.getBlockState(pos.below()).isFaceSturdy(level, pos.below(), Direction.UP)
                    && level.getBlockState(pos).getCollisionShape(level, pos).isEmpty()
                    && level.getBlockState(pos.above()).getCollisionShape(level, pos.above()).isEmpty()) {
                return pos;
            }
        }
        return null;
    }

    private static int ground(ServerLevel level, int x, int z, int top) {
        for (int y = top; y >= top - 1; y--) {
            BlockPos pos = new BlockPos(x, y, z);
            if (level.getBlockState(pos.below()).isFaceSturdy(level, pos.below(), Direction.UP)
                    && level.getBlockState(pos).getCollisionShape(level, pos).isEmpty()
                    && level.getBlockState(pos.above()).getCollisionShape(level, pos.above()).isEmpty()) {
                return y;
            }
        }
        return Integer.MIN_VALUE;
    }

    private static void tryPatrol(ServerLevel level, ServerPlayer player) {
        if (SafeZones.get(level).inside(player.getX(), player.getZ(), 64)
                || !level.getEntitiesOfClass(Soldier.class, player.getBoundingBox().inflate(PATROL_CLEAR)).isEmpty()
                || level.getEntities(ModEntities.SOLDIER.get(), soldier -> !soldier.guard() && soldier.isAlive()).size() >= PATROL_CAP) {
            return;
        }
        RandomSource random = level.getRandom();
        double angle = random.nextDouble() * Math.PI * 2.0;
        int distance = 60 + random.nextInt(30);
        BlockPos center = BlockPos.containing(player.getX() + Math.cos(angle) * distance, 0, player.getZ() + Math.sin(angle) * distance);
        if (!Chunks.ready(level, center)) {
            return;
        }
        Holder<Biome> biome = level.getBiome(center.atY(level.getHeight(Heightmap.Types.MOTION_BLOCKING_NO_LEAVES, center.getX(), center.getZ())));
        int camo = level.isNight() ? Soldier.NIGHT : biome.is(Tags.Biomes.IS_DESERT) || biome.is(Tags.Biomes.IS_BADLANDS)
                || biome.is(Tags.Biomes.IS_SAVANNA) ? Soldier.DESERT : Soldier.FOREST;
        spawnSquad(level, center, 4, 2 + random.nextInt(2), camo, null, 0, random);
    }

    private static void cleanup(ServerLevel level) {
        boolean day = level.isDay();
        for (Soldier soldier : level.getEntities(ModEntities.SOLDIER.get(), s -> !s.guard() && s.isAlive())) {
            Player nearest = level.getNearestPlayer(soldier, DESPAWN_FAR);
            boolean far = nearest == null;
            boolean dawn = day && soldier.camo() == Soldier.NIGHT && (nearest == null || nearest.distanceToSqr(soldier) > 40.0 * 40.0);
            if (far || dawn) {
                soldier.discard();
            }
        }
    }
}
