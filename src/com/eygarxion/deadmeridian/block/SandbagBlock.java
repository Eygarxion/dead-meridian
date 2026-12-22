package com.eygarxion.deadmeridian.block;

import com.mojang.serialization.MapCodec;
import net.minecraft.world.level.block.HorizontalDirectionalBlock;


public class SandbagBlock extends CoverBlock {
    public static final MapCodec<SandbagBlock> CODEC = simpleCodec(SandbagBlock::new);

    public SandbagBlock(Properties properties) {
        super(properties, BlockShapes.horizontal(new double[]{0, 0, 2, 16, 14, 14}), BlockShapes.horizontal(new double[]{0, 0, 2, 16, 24, 14}));
    }

    @Override
    protected MapCodec<? extends HorizontalDirectionalBlock> codec() {
        return CODEC;
    }
}
