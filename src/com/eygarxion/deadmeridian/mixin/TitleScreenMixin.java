package com.eygarxion.deadmeridian.mixin;

import com.eygarxion.deadmeridian.client.menu.MenuFilm;
import net.minecraft.client.gui.GuiGraphics;
import net.minecraft.client.gui.components.SplashRenderer;
import net.minecraft.client.gui.screens.Screen;
import net.minecraft.client.gui.screens.TitleScreen;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.Shadow;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Inject;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfo;


@Mixin(TitleScreen.class)
public abstract class TitleScreenMixin {
    @Shadow
    private SplashRenderer splash;

    @Inject(method = "init", at = @At("TAIL"))
    private void deadmeridian$noSplash(CallbackInfo ci) {
        this.splash = null;
    }

    @Inject(method = "renderPanorama", at = @At("HEAD"), cancellable = true)
    private void deadmeridian$film(GuiGraphics graphics, float partialTick, CallbackInfo ci) {
        Screen screen = (Screen) (Object) this;
        if (MenuFilm.render(graphics, screen.width, screen.height)) {
            ci.cancel();
        }
    }
}
