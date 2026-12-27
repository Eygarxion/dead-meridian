package com.eygarxion.deadmeridian.world.city;

import com.eygarxion.deadmeridian.DeadMeridian;
import com.eygarxion.deadmeridian.network.TowerTremor;
import com.eygarxion.deadmeridian.registry.ModSounds;
import net.minecraft.core.BlockPos;
import net.minecraft.core.Direction;
import net.minecraft.core.particles.BlockParticleOption;
import net.minecraft.core.particles.ParticleTypes;
import net.minecraft.core.registries.Registries;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.sounds.SoundSource;
import net.minecraft.util.RandomSource;
import net.minecraft.world.level.block.Rotation;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.level.levelgen.structure.BoundingBox;
import net.minecraft.world.level.levelgen.structure.Structure;
import net.minecraft.world.level.levelgen.structure.StructurePiece;
import net.minecraft.world.level.levelgen.structure.StructureStart;
import net.neoforged.bus.api.SubscribeEvent;
import net.neoforged.fml.common.EventBusSubscriber;
import net.neoforged.neoforge.event.entity.player.PlayerEvent;
import net.neoforged.neoforge.event.server.ServerStoppedEvent;
import net.neoforged.neoforge.event.tick.PlayerTickEvent;
import net.neoforged.neoforge.network.PacketDistributor;

import java.util.HashMap;
import java.util.Map;
import java.util.UUID;

@EventBusSubscriber(modid = DeadMeridian.MOD_ID)
public final class LeaningTower {
    private static final int STEP = 10;
    private static final int LOW_SIDE = 58;
    private static final int HIGH_SIDE = 82;
    private static final int TOP = 56;
    private static final int FRONT = 5;
    private static final int BACK = 30;
    private static final int SHAKEN_FLOOR = 42;
    private static final int DUST = 14;
    private static final Map<UUID, Visit> VISITS = new HashMap<>();

    private record Visit(long next, int count) {
    }

    private LeaningTower() {
    }

    @SubscribeEvent
    public static void onTick(PlayerTickEvent.Post event) {
        if (!(event.getEntity() instanceof ServerPlayer player) || player.tickCount % STEP != 0) {
            return;
        }
        ServerLevel level = player.serverLevel();
        float height = height(level, player.blockPosition());
        if (height < 0.0F || player.isSpectator()) {
            VISITS.computeIfPresent(player.getUUID(), (id, visit) -> level.getGameTime() - visit.next() > 1200 ? null : visit);
            return;
        }
        RandomSource random = level.getRandom();
        long now = level.getGameTime();
        Visit visit = VISITS.computeIfAbsent(player.getUUID(), id -> new Visit(now + 50 + random.nextInt(60), 0));
        if (now < visit.next()) {
            return;
        }
        boolean first = visit.count() == 0;
        boolean heavy = first || random.nextInt(4) == 0;
        float strength = (heavy ? 0.85F : 0.4F + random.nextFloat() * 0.25F) * (0.7F + 0.3F * height);
        int ticks = heavy ? 130 + random.nextInt(50) : 70 + random.nextInt(40);
        VISITS.put(player.getUUID(), new Visit(now + ticks + 200 + random.nextInt(480), visit.count() + 1));
        tremble(level, player, strength, ticks, heavy, random);
    }

    private static void tremble(ServerLevel level, ServerPlayer player, float strength, int ticks, boolean heavy, RandomSource random) {
        PacketDistributor.sendToPlayer(player, new TowerTremor(strength, ticks));
        double x = player.getX() + random.nextInt(9) - 4;
        double y = player.getY() + 3.0;
        double z = player.getZ() + random.nextInt(9) - 4;
        level.playSound(null, x, y, z, ModSounds.TOWER_GROAN.get(), SoundSource.BLOCKS, heavy ? 1.6F : 0.9F, 0.9F + random.nextFloat() * 0.2F);
        if (heavy) {
            level.playSound(null, x, y, z, ModSounds.TOWER_RUMBLE.get(), SoundSource.BLOCKS, 1.3F, 0.95F + random.nextFloat() * 0.1F);
        }
        BlockPos center = player.blockPosition();
        BlockPos.MutableBlockPos cursor = new BlockPos.MutableBlockPos();
        for (int i = 0; i < (heavy ? DUST * 2 : DUST); i++) {
            int px = center.getX() + random.nextInt(15) - 7;
            int pz = center.getZ() + random.nextInt(15) - 7;
            for (int up = 1; up <= 8; up++) {
                BlockState above = level.getBlockState(cursor.set(px, center.getY() + up, pz));
                if (above.isFaceSturdy(level, cursor, Direction.DOWN)) {
                    level.sendParticles(new BlockParticleOption(ParticleTypes.FALLING_DUST, above), px + random.nextDouble(), center.getY() + up - 0.05,
                            pz + random.nextDouble(), 2, 0.2, 0.0, 0.2, 0.0);
                    if (heavy && random.nextInt(3) == 0) {
                        level.sendParticles(new BlockParticleOption(ParticleTypes.BLOCK, above), px + 0.5, center.getY() + up - 0.1, pz + 0.5, 6, 0.3,
                                0.05, 0.3, 0.02);
                    }
                    break;
                }
            }
        }
    }

    private static float height(ServerLevel level, BlockPos pos) {
        Structure city = level.registryAccess().registryOrThrow(Registries.STRUCTURE).get(CityPlans.CITY);
        if (city == null) {
            return -1.0F;
        }
        StructureStart start = level.structureManager().getStructureWithPieceAt(pos, holder -> holder.value() == city);
        if (!start.isValid()) {
            return -1.0F;
        }
        for (StructurePiece piece : start.getPieces()) {
            if (piece instanceof CityPieces.Lot lot && lot.getBoundingBox().isInside(pos)) {
                int offset = switch (lot.plot()) {
                    case CityCatalog.LEANING_REST -> 0;
                    case CityCatalog.LEANING_SPAN -> CityPlan.LOT;
                    case CityCatalog.LEANING_ROOT -> CityPlan.PITCH;
                    default -> -1;
                };
                if (offset >= 0) {
                    return within(lot, offset, pos);
                }
            }
        }
        return -1.0F;
    }

    private static float within(CityPieces.Lot lot, int offset, BlockPos pos) {
        BoundingBox box = lot.getBoundingBox();
        boolean turned = lot.turn() == Rotation.CLOCKWISE_180;
        int x = offset + (turned ? box.maxX() - pos.getX() : pos.getX() - box.minX());
        int z = turned ? box.maxZ() - pos.getZ() : pos.getZ() - box.minZ();
        int y = pos.getY() - lot.ground();
        if (y < 2) {
            return -1.0F;
        }
        int across = x + y / 2;
        boolean fallen = across >= LOW_SIDE && across <= HIGH_SIDE && y - x / 2 <= TOP && z >= FRONT && z <= BACK;
        boolean struck = offset == 0 && y >= SHAKEN_FLOOR && y < 72 && x >= 4 && x < 32 && z >= 4 && z < 32;
        return fallen || struck ? Math.min(1.0F, y / 60.0F) : -1.0F;
    }

    @SubscribeEvent
    public static void onLogout(PlayerEvent.PlayerLoggedOutEvent event) {
        VISITS.remove(event.getEntity().getUUID());
    }

    @SubscribeEvent
    public static void onStop(ServerStoppedEvent event) {
        VISITS.clear();
    }
}
