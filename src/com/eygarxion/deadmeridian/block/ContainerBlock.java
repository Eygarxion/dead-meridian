package com.eygarxion.deadmeridian.block;

import net.minecraft.util.StringRepresentable;
import net.minecraft.world.level.block.Block;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.level.block.state.StateDefinition;
import net.minecraft.world.level.block.state.properties.BooleanProperty;
import net.minecraft.world.level.block.state.properties.EnumProperty;


public class ContainerBlock extends Block {
    public enum Rail implements StringRepresentable {
        NONE("none"), TOP("top"), BOTTOM("bottom"), BOTH("both");

        private final String name;

        Rail(String name) {
            this.name = name;
        }

        @Override
        public String getSerializedName() {
            return name;
        }
    }

    public static final EnumProperty<Rail> RAIL = EnumProperty.create("rail", Rail.class);
    public static final BooleanProperty POST = BooleanProperty.create("post");

    public ContainerBlock(Properties properties) {
        super(properties);
        registerDefaultState(defaultBlockState().setValue(RAIL, Rail.NONE).setValue(POST, false));
    }

    @Override
    protected void createBlockStateDefinition(StateDefinition.Builder<Block, BlockState> builder) {
        builder.add(RAIL, POST);
    }
}
