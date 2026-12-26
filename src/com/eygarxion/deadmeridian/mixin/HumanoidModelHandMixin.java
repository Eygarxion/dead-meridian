package com.eygarxion.deadmeridian.mixin;

import com.eygarxion.deadmeridian.client.render.Bend;
import com.mojang.blaze3d.vertex.PoseStack;
import net.minecraft.client.model.HumanoidModel;
import net.minecraft.client.model.PlayerModel;
import net.minecraft.world.entity.HumanoidArm;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Inject;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfo;

@Mixin({HumanoidModel.class, PlayerModel.class})
public abstract class HumanoidModelHandMixin {
    @Inject(method = "translateToHand", at = @At("TAIL"))
    private void deadmeridian$hand(HumanoidArm side, PoseStack stack, CallbackInfo callback) {
        HumanoidModel<?> model = (HumanoidModel<?>) (Object) this;
        Bend.hold(side == HumanoidArm.LEFT ? model.leftArm : model.rightArm, stack);
    }
}
