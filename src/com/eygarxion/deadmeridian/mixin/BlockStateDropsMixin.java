package com.eygarxion.deadmeridian.mixin;

import com.eygarxion.deadmeridian.world.Fixtures;
import net.minecraft.core.BlockPos;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.level.block.state.BlockBehaviour;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.level.storage.loot.LootParams;
import net.minecraft.world.level.storage.loot.parameters.LootContextParams;
import net.minecraft.world.phys.Vec3;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Inject;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfoReturnable;
import java.util.List;


@Mixin(BlockBehaviour.BlockStateBase.class)
public abstract class BlockStateDropsMixin {
    @Inject(method = "getDrops", at = @At("HEAD"), cancellable = true)
    private void deadmeridian$keepFixtures(LootParams.Builder builder, CallbackInfoReturnable<List<ItemStack>> callback) {
        Vec3 origin = builder.getOptionalParameter(LootContextParams.ORIGIN);
        if (origin != null && Fixtures.barren((BlockState) (Object) this, builder.getLevel(), BlockPos.containing(origin))) {
            callback.setReturnValue(List.of());
        }
    }
}
