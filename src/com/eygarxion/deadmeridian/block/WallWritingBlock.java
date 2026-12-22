package com.eygarxion.deadmeridian.block;

import net.minecraft.core.BlockPos;
import net.minecraft.world.level.block.EntityBlock;
import net.minecraft.world.level.block.entity.BlockEntity;
import net.minecraft.world.level.block.state.BlockState;


public class WallWritingBlock extends WallPanelBlock implements EntityBlock {
    public static final Footprint FOOTPRINT = new Footprint(new double[][]{{-16, 4, 15, 32, 28, 16}},
            new int[]{0, 0, 0}, new int[]{-1, 0, 0}, new int[]{1, 0, 0}, new int[]{0, 1, 0}, new int[]{-1, 1, 0}, new int[]{1, 1, 0});
    private final String text;

    public WallWritingBlock(Properties properties, String text) {
        super(properties, FOOTPRINT);
        this.text = text;
    }

    public String text() {
        return text;
    }

    @Override
    public BlockEntity newBlockEntity(BlockPos pos, BlockState state) {
        return isOrigin(state) ? new WallWritingBlockEntity(pos, state) : null;
    }
}
