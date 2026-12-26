package com.eygarxion.deadmeridian.mixin.tacz;

import com.eygarxion.deadmeridian.block.Usable;
import net.minecraft.world.level.block.state.BlockState;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Inject;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfoReturnable;

@Mixin(targets = "com.tacz.guns.config.util.InteractKeyConfigRead", remap = false)
public abstract class TaczInteractMixin {
    /** The tag can only name whole blocks, but a car opens at the boot and a bear trap can only be set once. */
    @Inject(method = "canInteractBlock", at = @At("RETURN"), cancellable = true)
    private static void deadmeridian$usableParts(BlockState state, CallbackInfoReturnable<Boolean> callback) {
        if (callback.getReturnValueZ() && state.getBlock() instanceof Usable block && !block.usable(state)) {
            callback.setReturnValue(false);
        }
    }
}
