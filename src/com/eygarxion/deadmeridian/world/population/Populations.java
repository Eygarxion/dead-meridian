package com.eygarxion.deadmeridian.world.population;

import com.eygarxion.deadmeridian.DeadMeridian;
import com.eygarxion.deadmeridian.entity.Bandit;
import com.eygarxion.deadmeridian.entity.Boss;
import com.eygarxion.deadmeridian.entity.Soldier;
import com.eygarxion.deadmeridian.registry.ModEntities;
import com.eygarxion.deadmeridian.registry.ModTags;
import com.eygarxion.deadmeridian.world.Chunks;
import com.eygarxion.deadmeridian.world.city.CityCells;
import com.eygarxion.deadmeridian.world.structure.FlatJigsawStructure;
import com.eygarxion.deadmeridian.world.town.TownCells;
import com.eygarxion.deadmeridian.world.town.TownStructure;
import net.minecraft.core.BlockPos;
import net.minecraft.core.Direction;
import net.minecraft.core.Registry;
import net.minecraft.core.registries.BuiltInRegistries;
import net.minecraft.core.registries.Registries;
import net.minecraft.nbt.CompoundTag;
import net.minecraft.nbt.Tag;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.tags.TagKey;
import net.minecraft.util.RandomSource;
import net.minecraft.world.Difficulty;
import net.minecraft.world.DifficultyInstance;
import net.minecraft.world.entity.Entity;
import net.minecraft.world.entity.EntityType;
import net.minecraft.world.entity.Mob;
import net.minecraft.world.entity.MobSpawnType;
import net.minecraft.world.entity.ai.attributes.AttributeInstance;
import net.minecraft.world.entity.ai.attributes.Attributes;
import net.minecraft.world.level.ChunkPos;
import net.minecraft.world.level.ClipContext;
import net.minecraft.world.level.Level;
import net.minecraft.world.level.block.Blocks;
import net.minecraft.world.level.levelgen.structure.BoundingBox;
import net.minecraft.world.level.levelgen.structure.Structure;
import net.minecraft.world.level.levelgen.structure.StructurePiece;
import net.minecraft.world.level.levelgen.structure.StructureStart;
import net.minecraft.world.phys.AABB;
import net.minecraft.world.phys.HitResult;
import net.minecraft.world.phys.Vec3;
import net.neoforged.bus.api.SubscribeEvent;
import net.neoforged.neoforge.event.EventHooks;
import net.neoforged.neoforge.event.tick.LevelTickEvent;

import java.util.ArrayList;
import java.util.HashMap;
import java.util.HashSet;
import java.util.List;
import java.util.Map;
import java.util.Set;
import java.util.function.Supplier;

public final class Populations {
    public static final String CELL = "deadmeridian_cell";
    public static final String FIXED = "deadmeridian_fixed";
    private static final String FRESH = "deadmeridian_fresh";
    private static final TagKey<Structure> INFESTED = TagKey.create(Registries.STRUCTURE, DeadMeridian.id("infested"));
    private static final int INTERVAL = 20;
    private static final int BODY = 2;
    private static final int PLACE_PER_CELL = 6;
    private static final int REGION = 96;
    private static final int STRAY = 24;
    private static final int STEP = 32;
    private static final DifficultyInstance STEADY = new DifficultyInstance(Difficulty.NORMAL, 0L, 0L, 0.0F);

    private record Entry(int weight, boolean special, Supplier<? extends EntityType<? extends Mob>> type) {
    }

    private static final List<Entry> POOL = List.of(
            new Entry(140, false, () -> EntityType.ZOMBIE),
            new Entry(10, true, ModEntities.RUNNER),
            new Entry(7, true, ModEntities.CRAWLER),
            new Entry(6, true, ModEntities.SWOLLEN),
            new Entry(4, true, ModEntities.BLIND),
            new Entry(2, true, ModEntities.PROWLER),
            new Entry(2, true, ModEntities.SCREAMER),
            new Entry(2, true, ModEntities.SPITTER),
            new Entry(2, true, ModEntities.SNARE));

    private static boolean restoring;
    private static volatile int zombiesLoaded;

    private Populations() {
    }

    public static boolean restoring() {
        return restoring;
    }

    public static int zombiesLoaded() {
        return zombiesLoaded;
    }

    @SubscribeEvent
    public static void onLevelTick(LevelTickEvent.Post event) {
        if (!(event.getLevel() instanceof ServerLevel level) || level.dimension() != Level.OVERWORLD || level.getGameTime() % INTERVAL != 3) {
            return;
        }
        List<ServerPlayer> players = level.players().stream().filter(p -> !p.isSpectator()).toList();
        Map<Long, Integer> members = new HashMap<>();
        int[] regional = new int[players.size()];
        int managed = 0;
        int zombies = 0;
        for (Entity entity : level.getAllEntities()) {
            if (!(entity instanceof Mob mob) || !mob.isAlive()) {
                continue;
            }
            zombies += mob.getType().is(ModTags.ZOMBIES) ? 1 : 0;
            long key = cellOf(mob);
            if (key == 0) {
                continue;
            }
            managed++;
            members.merge(key, 1, Integer::sum);
            for (int i = 0; i < players.size(); i++) {
                if (players.get(i).distanceToSqr(mob) < REGION * REGION) {
                    regional[i]++;
                }
            }
        }
        zombiesLoaded = zombies;
        PopulationData data = PopulationData.get(level);
        int wake = PopulationConfig.WAKE.get();
        Map<Long, Cell> near = new HashMap<>();
        Map<Long, Integer> owner = new HashMap<>();
        if (level.getDifficulty() != Difficulty.PEACEFUL) {
            for (int i = 0; i < players.size(); i++) {
                BlockPos pos = players.get(i).blockPosition();
                List<Cell> cells = new ArrayList<>(CityCells.near(level, pos, wake));
                cells.addAll(structureCells(level, pos, wake));
                for (Cell cell : cells) {
                    if (near.putIfAbsent(cell.key(), cell) == null) {
                        owner.put(cell.key(), i);
                    }
                }
            }
        }
        for (Cell cell : near.values()) {
            PopulationData.State state = data.states.get(cell.key());
            if (state == null) {
                state = create(level, cell);
                data.states.put(cell.key(), state);
                data.setDirty();
            }
            if (!state.awake) {
                wake(level, cell, state);
                data.setDirty();
            }
            int room = Math.min(cell.cap() - members.getOrDefault(cell.key(), 0), PopulationConfig.WORLD_CAP.get() - managed);
            room = Math.min(room, PopulationConfig.PLAYER_CAP.get() - regional[owner.get(cell.key())]);
            int placed = fill(level, cell, state, players, Math.min(room, PLACE_PER_CELL));
            if (placed > 0) {
                managed += placed;
                regional[owner.get(cell.key())] += placed;
                data.setDirty();
            }
        }
        int sleep = PopulationConfig.SLEEP.get();
        for (Map.Entry<Long, PopulationData.State> entry : data.states.entrySet()) {
            PopulationData.State state = entry.getValue();
            if (state.awake && !near.containsKey(entry.getKey()) && !playerNear(players, state.box, sleep) && entitiesLoaded(level, state.box)) {
                store(level, entry.getKey(), state);
                data.setDirty();
            }
        }
    }

    public static long cellOf(Mob mob) {
        return mob.getPersistentData().getLong(CELL);
    }

    private static PopulationData.State create(ServerLevel level, Cell cell) {
        PopulationData.State state = new PopulationData.State();
        state.box = cell.box();
        List<Mob> legacy = level.getEntitiesOfClass(Mob.class, AABB.of(cell.box()).inflate(2),
                m -> m.isAlive() && cellOf(m) == 0 && m.isPersistenceRequired()
                        && (m.getType().is(ModTags.ZOMBIES) || m instanceof Bandit && !(m instanceof Soldier)) && !(m instanceof Boss));
        if (!legacy.isEmpty() && legacy.size() >= Math.max(1, (cell.zombies() + cell.bandits()) / 3)) {
            for (Mob mob : legacy) {
                mob.getPersistentData().putLong(CELL, cell.key());
                state.bandits += mob instanceof Bandit ? 1 : 0;
            }
            state.base = legacy.size() - state.bandits;
            state.awake = true;
            return state;
        }
        RandomSource random = level.getRandom();
        state.base = cell.zombies();
        state.bandits = cell.bandits();
        if (cell.fixed()) {
            for (EntityType<?> type : roster(cell.zombies(), cell.specials())) {
                state.pending.add(fresh(type));
            }
        } else {
            for (int i = 0; i < cell.zombies(); i++) {
                state.pending.add(fresh(pick(random, cell.specials())));
            }
        }
        for (int i = 0; i < cell.bandits(); i++) {
            state.pending.add(fresh(ModEntities.BANDIT.get()));
        }
        return state;
    }

    private static void wake(ServerLevel level, Cell cell, PopulationData.State state) {
        long now = level.getGameTime();
        boolean home = level.players().stream().anyMatch(p -> p.getRespawnPosition() != null
                && state.box.inflatedBy(8).isInside(p.getRespawnPosition()));
        if (state.cleared >= 0 && now - state.cleared >= cell.respawnDays() * 24000 && !home) {
            int count = (int) Math.round(state.base * cell.respawnShare());
            if (cell.fixed()) {
                for (EntityType<?> type : roster(count, cell.specials())) {
                    state.pending.add(fresh(type));
                }
            } else {
                for (int i = 0; i < count; i++) {
                    state.pending.add(fresh(pick(level.getRandom(), cell.specials())));
                }
            }
            state.cleared = -1;
        }
        if (state.banditsGone >= 0 && cell.bandits() > 0 && now - state.banditsGone >= PopulationConfig.BANDIT_RESPAWN_DAYS.get() * 24000 && !home) {
            for (int i = 0; i < cell.bandits(); i++) {
                state.pending.add(fresh(ModEntities.BANDIT.get()));
            }
            state.banditsGone = -1;
        }
        state.awake = true;
    }

    private static int fill(ServerLevel level, Cell cell, PopulationData.State state, List<ServerPlayer> players, int room) {
        int placed = 0;
        while (placed < room && !state.pending.isEmpty()) {
            CompoundTag tag = state.pending.getCompound(0);
            Mob mob = tag.getBoolean(FRESH) ? spawnFresh(level, cell, tag, players) : restore(level, tag, players);
            if (mob == null) {
                if (!tag.getBoolean(FRESH) && EntityType.by(tag).isEmpty()) {
                    state.pending.remove(0);
                    continue;
                }
                break;
            }
            state.pending.remove(0);
            placed++;
        }
        return placed;
    }

    private static Mob restore(ServerLevel level, CompoundTag tag, List<ServerPlayer> players) {
        Entity entity = EntityType.loadEntityRecursive(tag, level, e -> e);
        if (!(entity instanceof Mob mob) || !Chunks.ready(level, mob.blockPosition(), BODY) || !hidden(level, mob.blockPosition(), players)) {
            return null;
        }
        restoring = true;
        try {
            level.addFreshEntityWithPassengers(mob);
        } finally {
            restoring = false;
        }
        return mob;
    }

    private static Mob spawnFresh(ServerLevel level, Cell cell, CompoundTag tag, List<ServerPlayer> players) {
        EntityType<?> type = EntityType.byString(tag.getString("id")).orElse(EntityType.ZOMBIE);
        boolean bandit = type == ModEntities.BANDIT.get();
        BlockPos fire = bandit && cell.camp() != null && Chunks.ready(level, cell.camp(), 4 + BODY) && level.getBlockState(cell.camp()).is(Blocks.CAMPFIRE)
                ? cell.camp() : null;
        RandomSource random = level.getRandom();
        BlockPos spot = fire != null ? around(level, fire, players, random) : spot(level, cell, players, random);
        if (spot == null || !(type.create(level) instanceof Mob mob)) {
            return null;
        }
        mob.moveTo(spot.getX() + 0.5, spot.getY(), spot.getZ() + 0.5, random.nextFloat() * 360.0F, 0.0F);
        if (!level.noCollision(mob)) {
            return null;
        }
        EventHooks.finalizeMobSpawn(mob, level, cell.fixed() ? STEADY : level.getCurrentDifficultyAt(spot), MobSpawnType.STRUCTURE, null);
        if (cell.fixed()) {
            AttributeInstance reinforcements = mob.getAttribute(Attributes.SPAWN_REINFORCEMENTS_CHANCE);
            if (reinforcements != null) {
                reinforcements.removeModifiers();
                reinforcements.setBaseValue(0.0);
            }
        }
        mob.setPersistenceRequired();
        mob.getPersistentData().putLong(CELL, cell.key());
        if (cell.fixed()) {
            mob.getPersistentData().putBoolean(FIXED, true);
        }
        if (mob instanceof Bandit recruit) {
            List<Bandit> camp = level.getEntitiesOfClass(Bandit.class, AABB.of(cell.box()).inflate(STRAY),
                    b -> b.isAlive() && cellOf(b) == cell.key());
            if (camp.isEmpty()) {
                if (fire != null) {
                    recruit.pitchCamp(fire, 4800);
                }
            } else {
                recruit.join(camp.get(0));
            }
        }
        level.addFreshEntityWithPassengers(mob);
        return mob;
    }

    private static void store(ServerLevel level, long key, PopulationData.State state) {
        List<Mob> mobs = level.getEntitiesOfClass(Mob.class, AABB.of(state.box).inflate(STRAY, 8, STRAY),
                m -> m.isAlive() && !m.isPassenger() && cellOf(m) == key);
        for (Mob mob : mobs) {
            CompoundTag tag = new CompoundTag();
            if (mob.saveAsPassenger(tag)) {
                state.pending.add(tag);
            }
            mob.getIndirectPassengers().forEach(Entity::discard);
            mob.discard();
        }
        int bandits = 0;
        for (Tag entry : state.pending) {
            bandits += ((CompoundTag) entry).getString("id").equals(BuiltInRegistries.ENTITY_TYPE.getKey(ModEntities.BANDIT.get()).toString()) ? 1
                    : 0;
        }
        int zombies = state.pending.size() - bandits;
        long now = level.getGameTime();
        if (state.cleared < 0 && zombies < state.base * PopulationConfig.CLEARED.get()) {
            state.cleared = now;
        }
        if (state.bandits > 0 && bandits == 0 && state.banditsGone < 0) {
            state.banditsGone = now;
        }
        state.awake = false;
    }

    private static CompoundTag fresh(EntityType<?> type) {
        CompoundTag tag = new CompoundTag();
        tag.putString("id", BuiltInRegistries.ENTITY_TYPE.getKey(type).toString());
        tag.putBoolean(FRESH, true);
        return tag;
    }

    private static List<EntityType<?>> roster(int total, float specials) {
        double special = 0.0;
        double all = 0.0;
        for (Entry entry : POOL) {
            double weight = entry.weight() * (entry.special() ? specials : 1.0F);
            all += weight;
            special += entry.special() ? weight : 0.0;
        }
        int count = all <= 0.0 ? 0 : (int) Math.round(total * special / all);
        List<EntityType<?>> chosen = new ArrayList<>();
        int[] taken = new int[POOL.size()];
        for (int i = 0; i < count; i++) {
            int best = -1;
            double top = 0.0;
            for (int j = 0; j < POOL.size(); j++) {
                double quotient = POOL.get(j).special() ? POOL.get(j).weight() / (2.0 * taken[j] + 1.0) : 0.0;
                if (quotient > top) {
                    top = quotient;
                    best = j;
                }
            }
            if (best < 0) {
                break;
            }
            taken[best]++;
            chosen.add(POOL.get(best).type().get());
        }
        List<EntityType<?>> out = new ArrayList<>();
        int used = 0;
        for (int i = 0; i < total; i++) {
            if (used < chosen.size() && (long) (i + 1) * chosen.size() / total > (long) i * chosen.size() / total) {
                out.add(chosen.get(used++));
            } else {
                out.add(EntityType.ZOMBIE);
            }
        }
        return out;
    }

    private static EntityType<?> pick(RandomSource random, float specials) {
        double total = 0;
        for (Entry entry : POOL) {
            total += entry.weight() * (entry.special() ? specials : 1.0F);
        }
        double roll = random.nextDouble() * total;
        for (Entry entry : POOL) {
            roll -= entry.weight() * (entry.special() ? specials : 1.0F);
            if (roll < 0) {
                return entry.type().get();
            }
        }
        return EntityType.ZOMBIE;
    }

    private static BlockPos spot(ServerLevel level, Cell cell, List<ServerPlayer> players, RandomSource random) {
        for (int attempt = 0; attempt < 10; attempt++) {
            BoundingBox part = cell.parts().get(random.nextInt(cell.parts().size()));
            int x = part.minX() + random.nextInt(part.getXSpan());
            int z = part.minZ() + random.nextInt(part.getZSpan());
            int span = Math.max(1, part.maxY() - part.minY() - 1);
            int y = part.minY() + 1 + (int) (span * Math.pow(random.nextDouble(), cell.bias()));
            if (!Chunks.ready(level, new BlockPos(x, y, z), BODY)) {
                continue;
            }
            for (int at = y; at > part.minY(); at--) {
                BlockPos pos = new BlockPos(x, at, z);
                if (standable(level, pos)) {
                    if (hidden(level, pos, players)) {
                        return pos;
                    }
                    break;
                }
            }
        }
        return null;
    }

    private static BlockPos around(ServerLevel level, BlockPos fire, List<ServerPlayer> players, RandomSource random) {
        for (int attempt = 0; attempt < 10; attempt++) {
            BlockPos base = fire.offset(random.nextInt(9) - 4, 0, random.nextInt(9) - 4);
            for (int dy = 3; dy >= -3; dy--) {
                BlockPos pos = base.above(dy);
                if (standable(level, pos) && hidden(level, pos, players)) {
                    return pos;
                }
            }
        }
        return null;
    }

    private static boolean standable(ServerLevel level, BlockPos pos) {
        return level.getBlockState(pos).getCollisionShape(level, pos).isEmpty()
                && level.getBlockState(pos.above()).getCollisionShape(level, pos.above()).isEmpty() && level.getFluidState(pos).isEmpty()
                && level.getBlockState(pos.below()).isFaceSturdy(level, pos.below(), Direction.UP);
    }

    private static boolean hidden(ServerLevel level, BlockPos pos, List<ServerPlayer> players) {
        int min = PopulationConfig.MIN_DISTANCE.get();
        int sight = PopulationConfig.WAKE.get() + 48;
        Vec3 head = Vec3.atBottomCenterOf(pos).add(0, 1.6, 0);
        for (ServerPlayer player : players) {
            double d = player.distanceToSqr(head);
            if (d < min * min) {
                return false;
            }
            if (d < sight * sight && Chunks.ready(level, player.getEyePosition(), head) && level.clip(new ClipContext(player.getEyePosition(), head,
                    ClipContext.Block.VISUAL, ClipContext.Fluid.NONE, player)).getType() == HitResult.Type.MISS) {
                return false;
            }
        }
        return true;
    }

    private static boolean playerNear(List<ServerPlayer> players, BoundingBox box, int radius) {
        for (ServerPlayer player : players) {
            double dx = Math.max(0, Math.max(box.minX() - player.getX(), player.getX() - box.maxX()));
            double dz = Math.max(0, Math.max(box.minZ() - player.getZ(), player.getZ() - box.maxZ()));
            if (dx * dx + dz * dz <= (double) radius * radius) {
                return true;
            }
        }
        return false;
    }

    private static boolean entitiesLoaded(ServerLevel level, BoundingBox box) {
        for (int cx = (box.minX() - STRAY) >> 4; cx <= (box.maxX() + STRAY) >> 4; cx++) {
            for (int cz = (box.minZ() - STRAY) >> 4; cz <= (box.maxZ() + STRAY) >> 4; cz++) {
                if (!level.areEntitiesLoaded(ChunkPos.asLong(cx, cz))) {
                    return false;
                }
            }
        }
        return true;
    }

    private static List<Cell> structureCells(ServerLevel level, BlockPos pos, int radius) {
        Registry<Structure> registry = level.registryAccess().registryOrThrow(Registries.STRUCTURE);
        Set<Structure> infested = new HashSet<>();
        registry.getTag(INFESTED).ifPresent(set -> set.forEach(holder -> infested.add(holder.value())));
        Map<Long, Cell> out = new HashMap<>();
        for (int dx = -radius; dx <= radius; dx += STEP) {
            for (int dz = -radius; dz <= radius; dz += STEP) {
                ChunkPos chunk = new ChunkPos(pos.offset(dx, 0, dz));
                if (!Chunks.ready(level, chunk.x, chunk.z)) {
                    continue;
                }
                for (StructureStart start : level.structureManager().startsForStructure(chunk, infested::contains)) {
                    if (start.getStructure() instanceof TownStructure) {
                        for (Cell cell : TownCells.of(start)) {
                            if (near(cell.box(), pos, radius)) {
                                out.putIfAbsent(cell.key(), cell);
                            }
                        }
                        continue;
                    }
                    long key = start.getChunkPos().toLong() * 31 + registry.getKey(start.getStructure()).hashCode();
                    if (!out.containsKey(key) && near(start.getBoundingBox(), pos, radius)) {
                        out.put(key, cell(start, key));
                    }
                }
            }
        }
        return new ArrayList<>(out.values());
    }

    private static boolean near(BoundingBox box, BlockPos pos, int radius) {
        int dx = Math.max(0, Math.max(box.minX() - pos.getX(), pos.getX() - box.maxX()));
        int dz = Math.max(0, Math.max(box.minZ() - pos.getZ(), pos.getZ() - box.maxZ()));
        return dx * dx + dz * dz <= radius * radius;
    }

    private static Cell cell(StructureStart start, long key) {
        BoundingBox box = start.getBoundingBox();
        PopulationProfile profile = start.getStructure() instanceof FlatJigsawStructure flat && flat.population().isPresent()
                ? flat.population().get() : fallback(box);
        int zombies = (profile.min() + profile.max() + 1) / 2;
        int bandits = profile.banditsMax() <= 0 ? 0 : (profile.banditsMin() + profile.banditsMax() + 1) / 2;
        List<BoundingBox> parts = new ArrayList<>();
        for (StructurePiece piece : start.getPieces()) {
            parts.add(piece.getBoundingBox());
        }
        return new Cell(key, box, parts, zombies, bandits, profile.specials(), profile.cap() > 0 ? profile.cap() : zombies + bandits,
                profile.respawnDays() >= 0 ? profile.respawnDays() : PopulationConfig.STRUCTURE_RESPAWN_DAYS.get(),
                profile.respawnShare() >= 0 ? profile.respawnShare() : PopulationConfig.RESPAWN_SHARE.get(),
                profile.verticalBias() >= 1 ? profile.verticalBias() : PopulationConfig.STRUCTURE_BIAS.get(), null, true);
    }

    private static PopulationProfile fallback(BoundingBox box) {
        int size = Math.max(5, Math.min(16, box.getXSpan() * box.getZSpan() / 220));
        return new PopulationProfile(size, size, 1.0F, 0, 0, 0, -1, -1, -1);
    }
}
