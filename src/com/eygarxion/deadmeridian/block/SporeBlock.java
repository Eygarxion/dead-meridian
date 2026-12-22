package com.eygarxion.deadmeridian.block;

import net.minecraft.core.BlockPos;
import net.minecraft.core.particles.ParticleTypes;
import net.minecraft.util.RandomSource;
import net.minecraft.world.level.Level;
import net.minecraft.world.level.block.state.BlockState;


public class SporeBlock extends DecorBlock {
    public SporeBlock(Properties properties, double[]... boxes) {
        super(properties, false, boxes);
    }

    @Override
    public void animateTick(BlockState state, Level level, BlockPos pos, RandomSource random) {
        if (random.nextInt(9) == 0) {
            level.addParticle(ParticleTypes.CRIMSON_SPORE, pos.getX() + random.nextDouble(), pos.getY() + 0.6 + random.nextDouble() * 0.6, pos.getZ() + random.nextDouble(),
                    0.0, 0.01, 0.0);
        }
    }
}
