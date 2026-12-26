package com.eygarxion.deadmeridian.mixin;

import com.eygarxion.deadmeridian.client.FirstPersonArmor;
import com.mojang.blaze3d.vertex.PoseStack;
import net.minecraft.client.model.geom.ModelPart;
import net.minecraft.client.player.AbstractClientPlayer;
import net.minecraft.client.renderer.MultiBufferSource;
import net.minecraft.client.renderer.entity.player.PlayerRenderer;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Inject;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfo;

@Mixin(PlayerRenderer.class)
public abstract class PlayerRendererMixin {
    @Inject(method = "renderHand", at = @At("TAIL"))
    private void deadmeridian$outfitSleeve(PoseStack pose, MultiBufferSource buffers, int light, AbstractClientPlayer player, ModelPart arm,
            ModelPart sleeve, CallbackInfo ci) {
        FirstPersonArmor.render(pose, buffers, light, player, arm, arm == ((PlayerRenderer) (Object) this).getModel().rightArm);
    }
}
