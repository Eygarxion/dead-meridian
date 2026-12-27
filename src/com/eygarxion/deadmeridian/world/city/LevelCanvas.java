package com.eygarxion.deadmeridian.world.city;

import com.eygarxion.deadmeridian.DeadMeridian;
import com.eygarxion.deadmeridian.block.Footprint;
import com.eygarxion.deadmeridian.block.MultiDecorBlock;
import com.eygarxion.deadmeridian.block.TallDecorBlock;
import com.eygarxion.deadmeridian.block.VehicleBlock;
import com.eygarxion.deadmeridian.block.VehicleType;
import net.minecraft.core.BlockPos;
import net.minecraft.core.Direction;
import net.minecraft.core.registries.BuiltInRegistries;
import net.minecraft.world.level.WorldGenLevel;
import net.minecraft.world.level.block.Block;
import net.minecraft.world.level.block.Blocks;
import net.minecraft.world.level.block.HorizontalDirectionalBlock;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.level.block.state.properties.DoubleBlockHalf;
import net.minecraft.world.level.levelgen.Heightmap;
import net.minecraft.world.level.levelgen.structure.BoundingBox;

public final class LevelCanvas implements CityCanvas {
    private final WorldGenLevel level;
    private final BoundingBox box;
    private final BlockPos.MutableBlockPos cursor = new BlockPos.MutableBlockPos();

    public LevelCanvas(WorldGenLevel level, BoundingBox box) {
        this.level = level;
        this.box = box;
    }

    @Override
    public boolean writable(int x, int z) {
        return x >= box.minX() && x <= box.maxX() && z >= box.minZ() && z <= box.maxZ();
    }

    @Override
    public int surface(int x, int z) {
        return level.getHeight(Heightmap.Types.WORLD_SURFACE_WG, x, z) - 1;
    }

    @Override
    public boolean wet(int x, int z) {
        return !level.getFluidState(cursor.set(x, surface(x, z), z)).isEmpty();
    }

    @Override
    public BlockState get(int x, int y, int z) {
        return level.getBlockState(cursor.set(x, y, z));
    }

    @Override
    public void set(int x, int y, int z, BlockState state) {
        if (writable(x, z) && !level.isOutsideBuildHeight(y)) {
            level.setBlock(cursor.set(x, y, z), state, Block.UPDATE_CLIENTS);
        }
    }

    @Override
    public void decor(int x, int y, int z, String id, Direction facing) {
        Block block = BuiltInRegistries.BLOCK.get(DeadMeridian.id(id));
        if (block == Blocks.AIR) {
            return;
        }
        BlockPos origin = new BlockPos(x, y, z);
        BlockState base = block.defaultBlockState();
        if (base.hasProperty(HorizontalDirectionalBlock.FACING)) {
            base = base.setValue(HorizontalDirectionalBlock.FACING, facing);
        }
        if (block instanceof VehicleBlock vehicle) {
            VehicleType type = vehicle.type();
            for (int i = 0; i < type.cells(); i++) {
                put(type.cell(origin, facing, i), base.setValue(type.part, i));
            }
        } else if (block instanceof MultiDecorBlock multi) {
            Footprint footprint = multi.footprint();
            for (int i = 0; i < footprint.size(); i++) {
                put(footprint.cell(origin, facing, i), base.setValue(footprint.part, i));
            }
        } else if (block instanceof TallDecorBlock) {
            put(origin, base.setValue(TallDecorBlock.HALF, DoubleBlockHalf.LOWER));
            put(origin.above(), base.setValue(TallDecorBlock.HALF, DoubleBlockHalf.UPPER));
        } else {
            put(origin, base);
        }
    }

    private void put(BlockPos pos, BlockState state) {
        set(pos.getX(), pos.getY(), pos.getZ(), state);
    }
}
