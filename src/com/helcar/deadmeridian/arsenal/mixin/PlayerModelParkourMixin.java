package com.helcar.deadmeridian.arsenal.mixin;

import com.helcar.deadmeridian.arsenal.client.LeanClient;
import com.helcar.deadmeridian.arsenal.client.ParkourPoses;
import net.minecraft.client.model.PlayerModel;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.entity.player.Player;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Inject;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfo;


@Mixin(PlayerModel.class)
public abstract class PlayerModelParkourMixin {
    @Inject(method = "setupAnim(Lnet/minecraft/world/entity/LivingEntity;FFFFF)V", at = @At("HEAD"))
    private void deadmeridian$settle(LivingEntity entity, float swing, float amount, float age, float yaw, float pitch, CallbackInfo callback) {
        LeanClient.settle((PlayerModel<?>) (Object) this);
    }

    @Inject(method = "setupAnim(Lnet/minecraft/world/entity/LivingEntity;FFFFF)V", at = @At("TAIL"))
    private void deadmeridian$pose(LivingEntity entity, float swing, float amount, float age, float yaw, float pitch, CallbackInfo callback) {
        if (entity instanceof Player player) {
            ParkourPoses.apply((PlayerModel<?>) (Object) this, player, age);
            LeanClient.pose((PlayerModel<?>) (Object) this, player, age);
        }
    }
}
