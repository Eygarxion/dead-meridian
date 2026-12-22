package com.eygarxion.deadmeridian.fuel;

import it.unimi.dsi.fastutil.longs.Long2IntMap;
import it.unimi.dsi.fastutil.longs.Long2IntOpenHashMap;
import net.minecraft.core.BlockPos;
import net.minecraft.core.HolderLookup;
import net.minecraft.nbt.CompoundTag;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.level.block.state.properties.BlockStateProperties;
import net.minecraft.world.level.block.state.properties.DoubleBlockHalf;
import net.minecraft.world.level.saveddata.SavedData;


public final class FuelReserves extends SavedData {
    private static final String NAME = "deadmeridian_fuel_reserves";
    private static final int MOST = 20;
    private final Long2IntMap left = new Long2IntOpenHashMap();

    private FuelReserves() {
    }

    private static FuelReserves of(ServerLevel level) {
        return level.getDataStorage().computeIfAbsent(new SavedData.Factory<>(FuelReserves::new, FuelReserves::load), NAME);
    }

    public static BlockPos base(BlockPos pos, BlockState state) {
        return state.hasProperty(BlockStateProperties.DOUBLE_BLOCK_HALF) && state.getValue(BlockStateProperties.DOUBLE_BLOCK_HALF) == DoubleBlockHalf.UPPER
                ? pos.below() : pos;
    }

    public static int left(ServerLevel level, BlockPos pos) {
        FuelReserves reserves = of(level);
        long key = pos.asLong();
        if (!reserves.left.containsKey(key)) {
            reserves.left.put(key, 1 + level.random.nextInt(MOST));
            reserves.setDirty();
        }
        return reserves.left.get(key);
    }

    public static void set(ServerLevel level, BlockPos pos, int amount) {
        FuelReserves reserves = of(level);
        reserves.left.put(pos.asLong(), Math.max(0, amount));
        reserves.setDirty();
    }

    private static FuelReserves load(CompoundTag tag, HolderLookup.Provider registries) {
        FuelReserves reserves = new FuelReserves();
        long[] keys = tag.getLongArray("pos");
        int[] values = tag.getIntArray("left");
        for (int i = 0; i < Math.min(keys.length, values.length); i++) {
            reserves.left.put(keys[i], values[i]);
        }
        return reserves;
    }

    @Override
    public CompoundTag save(CompoundTag tag, HolderLookup.Provider registries) {
        tag.putLongArray("pos", left.keySet().toLongArray());
        tag.putIntArray("left", left.values().toIntArray());
        return tag;
    }
}
