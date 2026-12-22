package com.eygarxion.deadmeridian.client.model;

import net.minecraft.client.model.geom.ModelPart;
import net.minecraft.util.Mth;
import net.minecraft.world.entity.AnimationState;
import net.minecraft.world.entity.Entity;


public final class Anim {
    private Anim() {
    }

    public static float elapsed(AnimationState state, float ageInTicks) {
        if (!state.isStarted()) {
            return -1.0F;
        }
        state.updateTime(ageInTicks, 1.0F);
        return state.getAccumulatedTime() / 1000.0F;
    }

    public static float rise(AnimationState state, float ageInTicks, float seconds) {
        float time = elapsed(state, ageInTicks);
        if (time < 0.0F) {
            return 0.0F;
        }
        return smooth(Mth.clamp(time / seconds, 0.0F, 1.0F));
    }

    public static float window(float time, float start, float end) {
        if (time < start) {
            return 0.0F;
        }
        if (time > end) {
            return 1.0F;
        }
        return smooth((time - start) / (end - start));
    }

    public static float smooth(float t) {
        return t * t * (3.0F - 2.0F * t);
    }

    public static void blendRotation(ModelPart part, float x, float y, float z, float weight) {
        if (weight <= 0.0F) {
            return;
        }
        part.xRot = Mth.lerp(weight, part.xRot, x);
        part.yRot = Mth.lerp(weight, part.yRot, y);
        part.zRot = Mth.lerp(weight, part.zRot, z);
    }

    public static float seed(Entity entity) {
        return (entity.getId() * 0.618034F % 1.0F) * Mth.TWO_PI * 2.0F;
    }

    public record Gait(float step, float speed, float breath) {
        public static Gait of(Entity entity, float limbSwing, float limbSwingAmount, float ageInTicks, float cadence) {
            float seed = seed(entity);
            return new Gait(seed + limbSwing / 1.4F * cadence, Math.min(limbSwingAmount, 1.0F), seed + ageInTicks / 80.0F * Mth.TWO_PI);
        }

        public float bob() {
            return Mth.sin(breath) * 0.25F - Mth.sin(step * 2.0F - Mth.PI / 4.0F) * 1.2F * speed;
        }

        public float sway() {
            return -Mth.sin(step) * speed;
        }

        public void head(ModelPart head, float yawRad) {
            head.xRot += Mth.sin(Mth.HALF_PI + step * 2.0F) / 8.0F * speed + Mth.sin(breath) / 40.0F;
            head.zRot += Mth.sin(Mth.PI / 4.0F + step) / 15.0F * speed + yawRad / 4.0F;
        }

        public void torso(ModelPart body) {
            body.xRot += Mth.sin(breath) / 40.0F + 0.087F * speed;
            body.yRot += Mth.sin(Mth.PI / 4.0F + step) / 10.0F * speed;
            body.zRot -= Mth.sin(Mth.PI / 4.0F + step) / 14.0F * speed;
            body.x += sway();
            body.y += bob();
        }

        public void arms(ModelPart right, ModelPart left, float reach) {
            float swing = Mth.sin(step) / 6.0F * speed + Mth.sin(Mth.PI / 4.0F + step * 2.0F) / 6.0F * speed;
            float idle = Mth.sin(breath - Mth.PI / 3.0F) / 20.0F;
            right.xRot += swing - reach * speed + idle;
            left.xRot += -Mth.sin(step) / 6.0F * speed + Mth.sin(Mth.PI / 4.0F + step * 2.0F) / 6.0F * speed - reach * speed + idle;
            right.yRot += (-0.087F + 0.44F * speed) + Mth.sin(Mth.HALF_PI + breath) / 20.0F;
            left.yRot -= (-0.087F + 0.44F * speed) + Mth.sin(Mth.HALF_PI + breath) / 20.0F;
            right.zRot += 0.035F;
            left.zRot -= 0.035F;
        }

        public void legs(ModelPart right, ModelPart left) {
            float lift = Math.min(speed * 1.5F, 1.0F);
            right.xRot += Mth.sin(step) * (1.0F / 6.0F + speed / 1.5F) + Mth.clamp(-Mth.cos(Mth.PI / 6.0F + step) / 3.0F * lift, 0.0F, Mth.PI / 6.0F) + 0.12F * speed;
            left.xRot += -Mth.sin(step) * (1.0F / 6.0F + speed / 1.5F) + Mth.clamp(Mth.cos(Mth.PI / 6.0F + step) / 3.0F * lift, 0.0F, Mth.PI / 6.0F) + 0.12F * speed;
            right.yRot += 0.087F;
            left.yRot -= 0.087F;
            right.y += Mth.clamp(Mth.sin(Mth.HALF_PI + step) * 4.0F * speed, -4.0F, 0.0F) * 0.5F;
            left.y += Mth.clamp(-Mth.sin(Mth.HALF_PI + step) * 4.0F * speed, -4.0F, 0.0F) * 0.5F;
            right.z += Mth.clamp(Mth.sin(Mth.HALF_PI + step) * 6.0F * lift + 3.0F * speed, -6.0F, 1.0F) * 0.4F;
            left.z += Mth.clamp(Mth.sin(-Mth.HALF_PI + step) * 6.0F * lift + 3.0F * speed, -6.0F, 1.0F) * 0.4F;
        }
    }

    public static void blendX(ModelPart part, float x, float weight) {
        if (weight > 0.0F) {
            part.xRot = Mth.lerp(weight, part.xRot, x);
        }
    }
}
