package com.eygarxion.deadmeridian.mixin.bag;

import com.eygarxion.deadmeridian.client.FinisherStage;
import com.eygarxion.deadmeridian.client.rig.Walkers;
import com.jaxson.bag.client.mc.Living;
import com.llamalad7.mixinextras.injector.ModifyExpressionValue;
import com.mojang.blaze3d.vertex.PoseStack;
import net.minecraft.client.renderer.MultiBufferSource;
import net.minecraft.client.renderer.entity.EntityRenderer;
import net.minecraft.client.renderer.entity.LivingEntityRenderer;
import net.minecraft.world.entity.Entity;
import org.objectweb.asm.Opcodes;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Inject;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfo;

@Mixin(value = Living.class, remap = false)
public abstract class BagLivingMixin {
    @Inject(method = "vanilla", cancellable = true, at = @At(value = "FIELD", target = "Lcom/jaxson/bag/client/mc/Living;shadow:Z",
            opcode = Opcodes.PUTSTATIC, ordinal = 0, shift = At.Shift.AFTER))
    private static void deadmeridian$stage(EntityRenderer<Entity> renderer, Entity entity, float yaw, float partial, PoseStack stack,
            MultiBufferSource buffers, int light, CallbackInfo callback) {
        if (FinisherStage.casts(entity)) {
            renderer.render(entity, yaw, partial, stack, buffers, light);
            callback.cancel();
        }
    }

    @ModifyExpressionValue(method = "body", at = @At(value = "FIELD", opcode = Opcodes.GETSTATIC,
            target = "Lcom/jaxson/bag/client/mc/Living;renderer:Lnet/minecraft/client/renderer/entity/LivingEntityRenderer;"))
    private static LivingEntityRenderer<?, ?> deadmeridian$drawer(LivingEntityRenderer<?, ?> usual) {
        return Walkers.drawer(usual);
    }
}
