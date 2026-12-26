package com.eygarxion.deadmeridian.mixin;

import com.eygarxion.deadmeridian.DeadMeridian;
import net.minecraft.core.BlockPos;
import net.minecraft.nbt.CompoundTag;
import net.minecraft.world.level.block.EntityBlock;
import net.minecraft.world.level.block.entity.BlockEntity;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.level.chunk.ChunkAccess;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Inject;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfo;

@Mixin(ChunkAccess.class)
public abstract class ChunkAccessMixin {
    @Inject(method = "setBlockEntityNbt", at = @At("HEAD"), cancellable = true)
    private void deadmeridian$skipEmptyParts(CompoundTag tag, CallbackInfo callback) {
        if (!"DUMMY".equals(tag.getString("id"))) {
            return;
        }
        BlockPos pos = BlockEntity.getPosFromTag(tag);
        BlockState state = ((ChunkAccess) (Object) this).getBlockState(pos);
        if (state.getBlock() instanceof EntityBlock block && state.getBlock().getClass().getName().startsWith(DeadMeridian.class.getPackageName())
                && block.newBlockEntity(pos, state) == null) {
            callback.cancel();
        }
    }
}
