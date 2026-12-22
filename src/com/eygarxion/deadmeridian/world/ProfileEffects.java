package com.eygarxion.deadmeridian.world;

import com.eygarxion.deadmeridian.DeadMeridian;
import com.eygarxion.deadmeridian.registry.ModTags;
import net.minecraft.core.Holder;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.world.entity.Mob;
import net.minecraft.world.entity.ai.attributes.Attribute;
import net.minecraft.world.entity.ai.attributes.AttributeInstance;
import net.minecraft.world.entity.ai.attributes.AttributeModifier;
import net.minecraft.world.entity.ai.attributes.Attributes;
import net.neoforged.bus.api.SubscribeEvent;
import net.neoforged.neoforge.event.entity.EntityJoinLevelEvent;


public final class ProfileEffects {
    private static final ResourceLocation ID = DeadMeridian.id("profile");

    private ProfileEffects() {
    }

    @SubscribeEvent
    public static void onJoin(EntityJoinLevelEvent event) {
        if (event.getLevel().isClientSide() || !(event.getEntity() instanceof Mob mob) || !mob.getType().is(ModTags.ZOMBIES)) {
            return;
        }
        boolean full = mob.getHealth() >= mob.getMaxHealth();
        apply(mob, Attributes.MAX_HEALTH, GameProfile.zombieHealth());
        apply(mob, Attributes.ATTACK_DAMAGE, GameProfile.zombieDamage());
        if (!event.loadedFromDisk() || full) {
            mob.setHealth(mob.getMaxHealth());
        } else if (mob.getHealth() > mob.getMaxHealth()) {
            mob.setHealth(mob.getMaxHealth());
        }
    }

    private static void apply(Mob mob, Holder<Attribute> attribute, double multiplier) {
        AttributeInstance instance = mob.getAttribute(attribute);
        if (instance == null) {
            return;
        }
        if (Math.abs(multiplier - 1.0) < 1.0E-6) {
            instance.removeModifier(ID);
        } else {
            instance.addOrReplacePermanentModifier(new AttributeModifier(ID, multiplier - 1.0, AttributeModifier.Operation.ADD_MULTIPLIED_TOTAL));
        }
    }
}
