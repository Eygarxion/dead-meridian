package com.eygarxion.deadmeridian.block;

import com.eygarxion.deadmeridian.DeadMeridian;
import net.minecraft.core.BlockPos;
import net.minecraft.core.registries.Registries;
import net.minecraft.network.chat.Component;
import net.minecraft.resources.ResourceKey;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.tags.TagKey;
import net.minecraft.world.InteractionResult;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.level.Level;
import net.minecraft.world.level.block.Block;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.phys.AABB;


public final class Sleepable {
    public static final TagKey<Block> TAG = TagKey.create(Registries.BLOCK, DeadMeridian.id("sleepable"));

    private Sleepable() {
    }

    public static boolean is(BlockState state) {
        return state.is(TAG);
    }

    public static InteractionResult use(Level level, BlockPos pos, Player player) {
        if (!(player instanceof ServerPlayer server)) {
            return InteractionResult.SUCCESS;
        }
        if (occupied(level, pos, player)) {
            server.displayClientMessage(Component.translatable("block.minecraft.bed.occupied"), true);
            return InteractionResult.CONSUME;
        }
        ResourceKey<Level> dimension = server.getRespawnDimension();
        BlockPos spawn = server.getRespawnPosition();
        float angle = server.getRespawnAngle();
        boolean forced = server.isRespawnForced();
        server.startSleepInBed(pos).ifLeft(problem -> {
            if (problem.getMessage() != null) {
                server.displayClientMessage(problem.getMessage(), true);
            }
        });
        server.setRespawnPosition(dimension, spawn, angle, forced, false);
        return InteractionResult.CONSUME;
    }

    public static boolean occupied(Level level, BlockPos pos, LivingEntity self) {
        return !level.getEntitiesOfClass(LivingEntity.class, new AABB(pos).inflate(2.0),
                other -> other != self && other.isSleeping() && other.getSleepingPos().map(at -> at.distSqr(pos) <= 2.0).orElse(false)).isEmpty();
    }
}
