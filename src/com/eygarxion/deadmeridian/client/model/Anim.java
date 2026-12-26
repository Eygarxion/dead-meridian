package com.eygarxion.deadmeridian.client.model;

import net.minecraft.client.model.geom.ModelPart;
import net.minecraft.util.Mth;
import net.minecraft.world.entity.Entity;

public final class Anim {
    private Anim() {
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
}
