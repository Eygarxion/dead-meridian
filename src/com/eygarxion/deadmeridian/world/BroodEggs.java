package com.eygarxion.deadmeridian.world;

import com.eygarxion.deadmeridian.block.BroodEggBlock;
import com.eygarxion.deadmeridian.entity.Crawler;
import com.eygarxion.deadmeridian.registry.ModBlocks;
import com.eygarxion.deadmeridian.registry.ModEntities;
import com.eygarxion.deadmeridian.registry.ModSounds;
import net.minecraft.core.BlockPos;
import net.minecraft.core.particles.BlockParticleOption;
import net.minecraft.core.particles.ParticleTypes;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.sounds.SoundSource;
import net.minecraft.world.Difficulty;
import net.minecraft.world.entity.MobSpawnType;
import net.minecraft.world.level.block.HorizontalDirectionalBlock;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.phys.AABB;
import net.neoforged.bus.api.SubscribeEvent;
import net.neoforged.neoforge.event.EventHooks;
import net.neoforged.neoforge.event.tick.PlayerTickEvent;

public final class BroodEggs {
    public static final int REACH = 5;
    public static final int HEIGHT = 2;
    public static final int NEARBY_CAP = 10;
    public static final int NEARBY_RANGE = 24;

    private BroodEggs() {
    }

    @SubscribeEvent
    public static void onPlayerTick(PlayerTickEvent.Post event) {
        if (!(event.getEntity() instanceof ServerPlayer player) || player.tickCount % 10 != 3 || player.isCreative() || player.isSpectator()) {
            return;
        }
        ServerLevel level = player.serverLevel();
        if (level.getDifficulty() == Difficulty.PEACEFUL) {
            return;
        }
        BlockPos origin = player.blockPosition();
        if (!Chunks.ready(level, origin, REACH)) {
            return;
        }
        BlockPos.MutableBlockPos at = new BlockPos.MutableBlockPos();
        for (int dy = -HEIGHT; dy <= HEIGHT; dy++) {
            for (int dx = -REACH; dx <= REACH; dx++) {
                for (int dz = -REACH; dz <= REACH; dz++) {
                    at.set(origin.getX() + dx, origin.getY() + dy, origin.getZ() + dz);
                    if (level.getBlockState(at).getBlock() instanceof BroodEggBlock && hatch(level, at.immutable(), player)) {
                        return;
                    }
                }
            }
        }
    }

    public static boolean hatch(ServerLevel level, BlockPos pos, ServerPlayer target) {
        AABB area = new AABB(pos).inflate(NEARBY_RANGE);
        if (level.getEntitiesOfClass(Crawler.class, area, Crawler::isAlive).size() >= NEARBY_CAP) {
            return false;
        }
        BlockState egg = level.getBlockState(pos);
        level.setBlockAndUpdate(pos, ModBlocks.HATCHED_BROOD_EGG.get().defaultBlockState()
                .setValue(HorizontalDirectionalBlock.FACING, egg.getValue(HorizontalDirectionalBlock.FACING)));
        level.sendParticles(new BlockParticleOption(ParticleTypes.BLOCK, egg), pos.getX() + 0.5, pos.getY() + 0.8, pos.getZ() + 0.5, 30, 0.3, 0.4,
                0.3, 0.1);
        level.playSound(null, pos, ModSounds.BROOD_MOTHER_BIRTH.get(), SoundSource.HOSTILE, 0.9F, 1.3F + level.getRandom().nextFloat() * 0.3F);
        int count = 1 + (level.getRandom().nextFloat() < 0.35F ? 1 : 0);
        for (int i = 0; i < count; i++) {
            Crawler crawler = ModEntities.CRAWLER.get().create(level);
            if (crawler == null) {
                continue;
            }
            double angle = level.getRandom().nextDouble() * Math.PI * 2.0;
            crawler.moveTo(pos.getX() + 0.5, pos.getY() + 0.6, pos.getZ() + 0.5, level.getRandom().nextFloat() * 360.0F, 0.0F);
            EventHooks.finalizeMobSpawn(crawler, level, level.getCurrentDifficultyAt(pos), MobSpawnType.REINFORCEMENT, null);
            crawler.setDeltaMovement(Math.cos(angle) * 0.3, 0.35, Math.sin(angle) * 0.3);
            crawler.setTarget(target);
            level.addFreshEntity(crawler);
        }
        return true;
    }
}
