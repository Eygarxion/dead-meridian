package com.eygarxion.deadmeridian.block;

import com.mojang.serialization.MapCodec;
import net.minecraft.world.level.block.HorizontalDirectionalBlock;


public class ConcreteBarrierBlock extends CoverBlock {
    public static final MapCodec<ConcreteBarrierBlock> CODEC = simpleCodec(ConcreteBarrierBlock::new);

    public ConcreteBarrierBlock(Properties properties) {
        super(properties,
                BlockShapes.horizontal(new double[]{0, 0, 2, 16, 4, 14}, new double[]{0, 4, 3.5, 16, 8, 12.5}, new double[]{0, 8, 5, 16, 15, 11}),
                BlockShapes.horizontal(new double[]{0, 0, 2, 16, 24, 14}));
    }

    @Override
    protected MapCodec<? extends HorizontalDirectionalBlock> codec() {
        return CODEC;
    }
}
