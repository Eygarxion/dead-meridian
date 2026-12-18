package com.helcar.deadmeridian.arsenal.mixin;

import com.helcar.deadmeridian.arsenal.client.FinisherClient;
import com.helcar.deadmeridian.arsenal.client.LeanClient;
import net.minecraft.client.Camera;
import net.minecraft.world.entity.Entity;
import net.minecraft.world.level.BlockGetter;
import net.minecraft.world.phys.Vec3;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.Shadow;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Inject;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfo;


@Mixin(value = Camera.class, priority = 2000)
public abstract class CameraFinisherMixin {
    @Shadow
    private boolean detached;

    @Shadow
    protected abstract void setRotation(float yRot, float xRot);

    @Shadow
    protected abstract void setPosition(double x, double y, double z);

    @Shadow
    public abstract Vec3 getPosition();

    @Shadow
    public abstract float getYRot();

    @Shadow
    public abstract float getXRot();

    @Inject(method = "setup", at = @At("TAIL"))
    private void deadmeridian$finisher(BlockGetter level, Entity entity, boolean detachedView, boolean mirrored, float partial, CallbackInfo callback) {
        float[] view = FinisherClient.camera(getPosition(), getYRot(), getXRot(), partial);
        if (view != null) {
            detached = true;
            setRotation(view[3], view[4]);
            setPosition(view[0], view[1], view[2]);
            return;
        }
        if (!detached) {
            Vec3 lean = LeanClient.camera(getPosition(), getYRot(), partial);
            if (lean != null) {
                setPosition(lean.x, lean.y, lean.z);
            }
        }
    }
}
