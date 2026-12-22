package com.eygarxion.deadmeridian.block;

import com.mojang.serialization.MapCodec;
import net.minecraft.world.level.block.HorizontalDirectionalBlock;


public class TrafficConeBlock extends CoverBlock {
    public static final MapCodec<TrafficConeBlock> CODEC = simpleCodec(TrafficConeBlock::new);

    public TrafficConeBlock(Properties properties) {
        super(properties,
                BlockShapes.horizontal(new double[]{1.5, 0, 1.5, 14.5, 1, 14.5}, new double[]{4, 1, 4, 12, 7, 12}, new double[]{5.5, 7, 5.5, 10.5, 14, 10.5}),
                BlockShapes.horizontal(new double[]{3, 0, 3, 13, 14, 13}));
    }

    @Override
    protected MapCodec<? extends HorizontalDirectionalBlock> codec() {
        return CODEC;
    }
}
