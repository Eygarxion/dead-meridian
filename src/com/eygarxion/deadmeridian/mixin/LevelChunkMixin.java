package com.eygarxion.deadmeridian.mixin;

import net.minecraft.core.BlockPos;
import net.minecraft.nbt.CompoundTag;
import net.minecraft.world.level.block.entity.BlockEntity;
import net.minecraft.world.level.chunk.LevelChunk;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Inject;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfoReturnable;

@Mixin(LevelChunk.class)
public abstract class LevelChunkMixin {
    @Inject(method = "promotePendingBlockEntity", at = @At("HEAD"), cancellable = true)
    private void deadmeridian$dropStaleDummy(BlockPos pos, CompoundTag tag, CallbackInfoReturnable<BlockEntity> callback) {
        if ("DUMMY".equals(tag.getString("id")) && !((LevelChunk) (Object) this).getBlockState(pos).hasBlockEntity()) {
            callback.setReturnValue(null);
        }
    }
}
