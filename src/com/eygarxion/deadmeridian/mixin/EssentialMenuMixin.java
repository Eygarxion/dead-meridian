package com.eygarxion.deadmeridian.mixin;

import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.Pseudo;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Inject;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfo;

import java.lang.reflect.Method;

@Pseudo
@Mixin(targets = "gg.essential.gui.menu.LeftSideBar", remap = false)
public abstract class EssentialMenuMixin {
    @Inject(method = "<init>", at = @At("RETURN"), require = 0, remap = false)
    private void deadmeridian$hideAvatar(CallbackInfo ci) {
        try {
            Method getter = this.getClass().getDeclaredMethod("getPlayerWardrobeContainer");
            getter.setAccessible(true);
            Object container = getter.invoke(this);
            container.getClass().getMethod("hide", boolean.class).invoke(container, true);
        } catch (ReflectiveOperationException | RuntimeException ignored) {
        }
    }
}
