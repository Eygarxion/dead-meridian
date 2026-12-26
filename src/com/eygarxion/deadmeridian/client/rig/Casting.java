package com.eygarxion.deadmeridian.client.rig;

import com.eygarxion.deadmeridian.entity.Turned;
import com.google.gson.JsonObject;
import net.minecraft.client.Minecraft;
import net.minecraft.client.renderer.entity.EntityRenderer;
import net.minecraft.client.renderer.entity.LivingEntityRenderer;
import net.minecraft.server.packs.resources.ResourceManager;
import net.minecraft.world.entity.EntityType;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.entity.monster.Zombie;

public final class Casting {
    private static final float PLAYER = 0.9375F;
    private static final float CHILD = 1.5F;
    private static Skeleton puppet;

    private Casting() {
    }

    public static void load(ResourceManager manager) {
        puppet = RigLoader.bones(manager, "puppet", null, null);
    }

    public static Performance cast(JsonObject script, LivingEntity performer, LivingEntity victim, float gap, float rise, float yaw, float[] boxes) {
        Rig rig = rig(victim);
        Skeleton body = rig == null ? puppet : rig.bones;
        float scale = (rig == null ? victim.isBaby() ? 0.5F : 1.0F : rig.scale) * victim.getScale();
        if (victim.getType() == EntityType.HUSK) {
            scale *= WalkerRenderer.HUSK_SIZE;
        }
        float crown = rig == null && victim.isBaby() ? CHILD : 1.0F;
        return new Performance(script, puppet, body, PLAYER * performer.getScale(), scale, crown, gap, rise, yaw, boxes);
    }

    private static Rig rig(LivingEntity mob) {
        EntityRenderer<?> renderer = Minecraft.getInstance().getEntityRenderDispatcher().getRenderer(mob);
        if (mob instanceof Zombie zombie && renderer instanceof LivingEntityRenderer<?, ?> living && Walkers.takes(zombie, living)) {
            return Walkers.rig();
        }
        if (renderer instanceof TurnedRenderer turned && mob instanceof Turned person) {
            return turned.body(person).rig;
        }
        return renderer instanceof LivingEntityRenderer<?, ?> living && living.getModel() instanceof RigModel<?> model ? model.rig : null;
    }
}
