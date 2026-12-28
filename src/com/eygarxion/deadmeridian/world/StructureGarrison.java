package com.eygarxion.deadmeridian.world;

import com.eygarxion.deadmeridian.DeadMeridian;
import com.eygarxion.deadmeridian.entity.goal.Footing;
import com.eygarxion.deadmeridian.registry.ModEntities;
import net.minecraft.core.BlockPos;
import net.minecraft.core.Direction;
import net.minecraft.core.registries.Registries;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.tags.TagKey;
import net.minecraft.world.Difficulty;
import net.minecraft.world.DifficultyInstance;
import net.minecraft.world.entity.EntityType;
import net.minecraft.world.entity.Mob;
import net.minecraft.world.entity.MobSpawnType;
import net.minecraft.world.level.Level;
import net.minecraft.world.level.levelgen.structure.BoundingBox;
import net.minecraft.world.level.levelgen.structure.PoolElementStructurePiece;
import net.minecraft.world.level.levelgen.structure.Structure;
import net.minecraft.world.level.levelgen.structure.StructurePiece;
import net.minecraft.world.level.levelgen.structure.StructureStart;
import net.minecraft.world.phys.Vec3;
import net.neoforged.bus.api.SubscribeEvent;
import net.neoforged.neoforge.event.EventHooks;
import net.neoforged.neoforge.event.tick.LevelTickEvent;

import java.util.List;
import java.util.Map;
import java.util.function.Supplier;

public final class StructureGarrison {
    private static final TagKey<Structure> INFESTED = TagKey.create(Registries.STRUCTURE,
            ResourceLocation.fromNamespaceAndPath(DeadMeridian.MOD_ID, "infested"));
    private static final int TRIGGER_REACH = 20;

    private static final Map<String, Supplier<? extends EntityType<? extends Mob>>> BOSSES = Map.of("deadmeridian:nuclear/boss_hall",
            ModEntities.MELTDOWN, "deadmeridian:burn_pit/main", ModEntities.ABOMINATION, "deadmeridian:fairground/bigtop", ModEntities.DRIFTER,
            "deadmeridian:quarantine/arena", ModEntities.RUNAWAY, "deadmeridian:hatchery/arena", ModEntities.BROOD_MOTHER,
            "deadmeridian:blacksite/arena", ModEntities.SUBJECT_ZERO);

    private static final int ARENA_REACH = 12;

    private StructureGarrison() {
    }

    @SubscribeEvent
    public static void onLevelTick(LevelTickEvent.Post event) {
        if (!(event.getLevel() instanceof ServerLevel level) || level.dimension() != Level.OVERWORLD || level.getGameTime() % 40 != 7) {
            return;
        }
        if (level.getDifficulty() == Difficulty.PEACEFUL) {
            return;
        }
        GarrisonData data = GarrisonData.get(level);
        for (ServerPlayer player : level.players()) {
            if (player.isSpectator()) {
                continue;
            }
            StructureStart start = nearbyStart(level, player.blockPosition());
            if (start == null) {
                continue;
            }
            long key = start.getChunkPos().toLong();
            if (!data.bossPlaced(key) && placeBoss(level, start)) {
                data.markBoss(key);
            }
        }
    }

    private static boolean placeBoss(ServerLevel level, StructureStart start) {
        for (StructurePiece piece : start.getPieces()) {
            if (!(piece instanceof PoolElementStructurePiece pool)) {
                continue;
            }
            String element = pool.getElement().toString();
            Supplier<? extends EntityType<? extends Mob>> boss = null;
            for (Map.Entry<String, Supplier<? extends EntityType<? extends Mob>>> entry : BOSSES.entrySet()) {
                if (element.contains(entry.getKey())) {
                    boss = entry.getValue();
                }
            }
            if (boss == null) {
                continue;
            }
            BoundingBox box = piece.getBoundingBox();
            BlockPos center = new BlockPos(box.getCenter().getX(), box.minY() + 1, box.getCenter().getZ());
            if (!Chunks.ready(level, center, ARENA_REACH)) {
                return false;
            }
            BlockPos spot = null;
            for (int dy = 0; dy < box.getYSpan() - 1 && spot == null; dy++) {
                BlockPos at = center.above(dy);
                if (level.getBlockState(at).getCollisionShape(level, at).isEmpty()
                        && level.getBlockState(at.above()).getCollisionShape(level, at.above()).isEmpty()
                        && level.getBlockState(at.below()).isFaceSturdy(level, at.below(), Direction.UP)) {
                    spot = at;
                }
            }
            Mob mob = boss.get().create(level);
            Vec3 stand = spot != null ? Vec3.atBottomCenterOf(spot)
                    : Footing.find(level, boss.get(), center.getX() + 0.5, center.getY(), center.getZ() + 0.5, 4);
            if (mob == null || stand == null) {
                return true;
            }
            mob.moveTo(stand.x, stand.y, stand.z, level.getRandom().nextFloat() * 360.0F, 0.0F);
            EventHooks.finalizeMobSpawn(mob, level, new DifficultyInstance(Difficulty.NORMAL, 0L, 0L, 0.0F), MobSpawnType.STRUCTURE, null);
            mob.setPersistenceRequired();
            level.addFreshEntity(mob);
            return true;
        }
        return true;
    }

    private static StructureStart nearbyStart(ServerLevel level, BlockPos origin) {
        for (BlockPos pos : List.of(origin, origin.east(TRIGGER_REACH), origin.west(TRIGGER_REACH), origin.north(TRIGGER_REACH),
                origin.south(TRIGGER_REACH))) {
            if (!Chunks.ready(level, pos)) {
                continue;
            }
            StructureStart start = level.structureManager().getStructureWithPieceAt(pos, INFESTED);
            if (start.isValid()) {
                return start;
            }
        }
        return null;
    }
}
