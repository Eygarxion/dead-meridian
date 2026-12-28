package com.eygarxion.deadmeridian.power;

import com.eygarxion.deadmeridian.world.Chunks;
import net.minecraft.core.BlockPos;
import net.minecraft.network.chat.Component;
import net.minecraft.resources.ResourceKey;
import net.minecraft.sounds.SoundEvents;
import net.minecraft.sounds.SoundSource;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.level.Level;
import net.minecraft.world.level.block.Block;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.level.block.state.properties.BlockStateProperties;

import java.util.ArrayList;
import java.util.HashMap;
import java.util.HashSet;
import java.util.Map;
import java.util.Set;

public final class Power {
    public static final int RANGE = 32;
    private static final Map<ResourceKey<Level>, Set<BlockPos>> RUNNING = new HashMap<>();

    private Power() {
    }

    static void track(Level level, BlockPos pos, boolean running) {
        Set<BlockPos> set = RUNNING.computeIfAbsent(level.dimension(), k -> new HashSet<>());
        if (running) {
            set.add(pos.immutable());
        } else {
            set.remove(pos);
        }
    }

    public static GeneratorBlockEntity source(Level level, BlockPos pos) {
        Set<BlockPos> set = RUNNING.get(level.dimension());
        if (set == null) {
            return null;
        }
        GeneratorBlockEntity best = null;
        double bestDist = Double.MAX_VALUE;
        for (BlockPos g : new ArrayList<>(set)) {
            double d = g.distSqr(pos);
            if (d > RANGE * RANGE || !Chunks.ready(level, g)) {
                continue;
            }
            if (level.getBlockEntity(g) instanceof GeneratorBlockEntity gen && gen.running()) {
                if (d < bestDist) {
                    best = gen;
                    bestDist = d;
                }
            } else {
                set.remove(g);
            }
        }
        return best;
    }

    public static boolean toggle(BlockState state, Level level, BlockPos pos, Player player) {
        boolean on = !state.getValue(BlockStateProperties.LIT);
        if (on) {
            GeneratorBlockEntity gen = source(level, pos);
            if (gen == null) {
                player.displayClientMessage(Component.translatable("message.deadmeridian.no_power"), true);
                level.playSound(null, pos, SoundEvents.DISPENSER_FAIL, SoundSource.BLOCKS, 0.5F, 1.4F);
                return false;
            }
            gen.link(pos);
        }
        level.setBlock(pos, state.setValue(BlockStateProperties.LIT, on), Block.UPDATE_ALL);
        level.playSound(null, pos, on ? SoundEvents.LEVER_CLICK : SoundEvents.STONE_BUTTON_CLICK_OFF, SoundSource.BLOCKS, 0.6F, on ? 0.9F : 0.6F);
        return true;
    }

    static void cut(Level level, Set<BlockPos> linked) {
        for (BlockPos p : linked) {
            if (!Chunks.ready(level, p)) {
                continue;
            }
            BlockState s = level.getBlockState(p);
            if (s.getBlock() instanceof Powered && s.hasProperty(BlockStateProperties.LIT) && s.getValue(BlockStateProperties.LIT)) {
                GeneratorBlockEntity other = source(level, p);
                if (other != null) {
                    other.link(p);
                } else {
                    level.setBlock(p, s.setValue(BlockStateProperties.LIT, false), Block.UPDATE_ALL);
                }
            }
        }
    }
}
