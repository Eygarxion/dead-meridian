package com.eygarxion.deadmeridian.mixin.bag;

import com.eygarxion.deadmeridian.compat.SwingView;
import com.jaxson.bag.client.mc.Living;
import com.jaxson.bag.client.mc.LivingEntityRenderState;
import com.jaxson.bag.client.mc.SubmitNodeCollector;
import com.llamalad7.mixinextras.injector.wrapmethod.WrapMethod;
import com.llamalad7.mixinextras.injector.wrapoperation.Operation;
import com.mojang.blaze3d.vertex.PoseStack;
import net.minecraft.client.Minecraft;
import net.minecraft.client.renderer.MultiBufferSource;
import net.minecraft.client.renderer.entity.EntityRenderer;
import net.minecraft.client.renderer.entity.LivingEntityRenderer;
import net.minecraft.world.entity.Entity;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.Shadow;
import org.spongepowered.asm.mixin.Unique;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Inject;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfo;

@Mixin(value = Living.class, remap = false)
public abstract class BagSwingMixin {
    @Unique
    private static boolean deadmeridian$swing;

    @Shadow
    public static LivingEntityRenderState now;

    @Inject(method = "vanilla", at = @At("HEAD"))
    private static void deadmeridian$note(EntityRenderer<Entity> renderer, Entity entity, float yaw, float partial, PoseStack stack,
            MultiBufferSource buffers, int light, CallbackInfo callback) {
        if (entity == Minecraft.getInstance().player) {
            deadmeridian$swing = SwingView.drawing(entity);
        }
    }

    @WrapMethod(method = "run")
    private static void deadmeridian$keep(LivingEntityRenderer<?, ?> renderer, LivingEntityRenderState state, PoseStack stack,
            MultiBufferSource buffers, SubmitNodeCollector collector, Operation<Void> draw) {
        boolean late = deadmeridian$swing && state.living() == Minecraft.getInstance().player && !SwingView.drawing(state.living());
        if (late) {
            SwingView.mark(true);
        }
        try {
            draw.call(renderer, state, stack, buffers, collector);
        } finally {
            if (late) {
                SwingView.mark(false);
            }
        }
    }

    @Inject(method = "body", at = @At("HEAD"), cancellable = true)
    private static void deadmeridian$arms(PoseStack stack, CallbackInfo callback) {
        if (now != null && SwingView.drawing(now.living())) {
            callback.cancel();
        }
    }
}
