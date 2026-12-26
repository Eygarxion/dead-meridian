package com.eygarxion.deadmeridian.mixin.tacz;

import com.eygarxion.deadmeridian.parkour.Lean;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.entity.projectile.Projectile;
import net.minecraft.world.phys.Vec3;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.Shadow;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Inject;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfo;

@Mixin(targets = "com.tacz.guns.entity.EntityKineticBullet", remap = false)
public abstract class TaczBulletLeanMixin {
    @Shadow
    private Vec3 startPos;

    @Inject(method = "<init>(Lnet/minecraft/world/entity/EntityType;Lnet/minecraft/world/level/Level;Lnet/minecraft/world/entity/LivingEntity;Lnet/minecraft/world/item/ItemStack;Lnet/minecraft/resources/ResourceLocation;Lnet/minecraft/resources/ResourceLocation;Lnet/minecraft/resources/ResourceLocation;ZLcom/tacz/guns/resource/pojo/data/gun/GunData;Lcom/tacz/guns/resource/pojo/data/gun/BulletData;)V",
            at = @At("RETURN"))
    private void deadmeridian$lean(CallbackInfo callback) {
        Projectile bullet = (Projectile) (Object) this;
        if (bullet.level().isClientSide || !(bullet.getOwner() instanceof Player player)) {
            return;
        }
        byte side = Lean.side(player);
        if (side == 0) {
            return;
        }
        Vec3 from = bullet.position();
        Vec3 to = Lean.offset(player, from, player.getYRot(), side);
        bullet.setPos(to.x, to.y, to.z);
        startPos = bullet.position();
    }
}
