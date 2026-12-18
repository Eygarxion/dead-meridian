package com.helcar.kiyamet.mixin;

import com.helcar.kiyamet.client.MedicalAnimation;
import com.helcar.kiyamet.client.MotorcycleRider;
import com.helcar.kiyamet.client.WheelchairGrip;
import net.minecraft.client.model.PlayerModel;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.entity.player.Player;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Inject;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfo;


@Mixin(PlayerModel.class)
public abstract class PlayerModelRideMixin {
    @Inject(method = "setupAnim(Lnet/minecraft/world/entity/LivingEntity;FFFFF)V", at = @At("TAIL"))
    private void kiyamet$ride(LivingEntity entity, float limbSwing, float limbSwingAmount, float ageInTicks, float netHeadYaw, float headPitch, CallbackInfo ci) {
        if (entity instanceof Player player) {
            MotorcycleRider.pose((PlayerModel<?>) (Object) this, player);
            WheelchairGrip.pose((PlayerModel<?>) (Object) this, player);
            MedicalAnimation.pose((PlayerModel<?>) (Object) this, player, ageInTicks);
        }
    }
}
