package com.eygarxion.deadmeridian.block;

import com.eygarxion.deadmeridian.registry.ModBlockEntities;
import net.minecraft.core.BlockPos;
import net.minecraft.core.HolderLookup;
import net.minecraft.nbt.CompoundTag;
import net.minecraft.network.protocol.Packet;
import net.minecraft.network.protocol.game.ClientGamePacketListener;
import net.minecraft.network.protocol.game.ClientboundBlockEntityDataPacket;
import net.minecraft.world.level.block.entity.BlockEntity;
import net.minecraft.world.level.block.state.BlockState;

import java.util.ArrayList;
import java.util.List;

public class MonitorBlockEntity extends BlockEntity {
    public static final int MAX_CAMERAS = 8;
    private final List<BlockPos> cameras = new ArrayList<>();

    public MonitorBlockEntity(BlockPos pos, BlockState state) {
        super(ModBlockEntities.MONITOR.get(), pos, state);
    }

    public List<BlockPos> cameras() {
        return List.copyOf(cameras);
    }

    public boolean isFull() {
        return cameras.size() >= MAX_CAMERAS;
    }

    public boolean isLinked(BlockPos pos) {
        return cameras.contains(pos);
    }

    public int link(BlockPos pos) {
        cameras.add(pos.immutable());
        sync();
        return cameras.size();
    }

    public void clear() {
        cameras.clear();
        sync();
    }

    private void sync() {
        setChanged();
        if (level != null) {
            level.sendBlockUpdated(worldPosition, getBlockState(), getBlockState(), 3);
        }
    }

    @Override
    protected void saveAdditional(CompoundTag tag, HolderLookup.Provider registries) {
        super.saveAdditional(tag, registries);
        tag.putLongArray("cameras", cameras.stream().mapToLong(BlockPos::asLong).toArray());
    }

    @Override
    protected void loadAdditional(CompoundTag tag, HolderLookup.Provider registries) {
        super.loadAdditional(tag, registries);
        cameras.clear();
        for (long packed : tag.getLongArray("cameras")) {
            if (cameras.size() < MAX_CAMERAS) {
                cameras.add(BlockPos.of(packed));
            }
        }
    }

    @Override
    public CompoundTag getUpdateTag(HolderLookup.Provider registries) {
        return saveWithoutMetadata(registries);
    }

    @Override
    public Packet<ClientGamePacketListener> getUpdatePacket() {
        return ClientboundBlockEntityDataPacket.create(this);
    }
}
