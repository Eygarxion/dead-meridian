package com.eygarxion.deadmeridian.skill;

import com.eygarxion.deadmeridian.DeadMeridian;
import com.eygarxion.deadmeridian.registry.ModAttributes;
import com.eygarxion.deadmeridian.world.GameProfile;
import com.eygarxion.deadmeridian.world.Stealth;
import com.tacz.guns.api.GunProperties;
import com.tacz.guns.api.event.common.AttachmentPropertyEvent;
import com.tacz.guns.api.event.common.EntityHurtByGunEvent;
import com.tacz.guns.api.item.IGun;
import com.tacz.guns.api.modifier.ParameterizedCache;
import com.tacz.guns.api.modifier.ParameterizedCachePair;
import com.tacz.guns.resource.modifier.AttachmentCacheProperty;
import com.tacz.guns.resource.pojo.data.gun.InaccuracyType;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.entity.ai.attributes.AttributeInstance;
import net.minecraft.world.entity.ai.attributes.AttributeModifier;
import net.minecraft.world.entity.ai.attributes.Attributes;
import net.minecraft.world.entity.player.Player;
import net.neoforged.neoforge.common.NeoForge;
import net.neoforged.neoforge.event.tick.PlayerTickEvent;

import java.lang.reflect.Field;
import java.util.EnumMap;
import java.util.Map;

public final class SkillGuns {
    private static final ResourceLocation MOBILITY = DeadMeridian.id("gun_mobility");
    private static Field multiplier;

    private SkillGuns() {
    }

    public static void register() {
        NeoForge.EVENT_BUS.addListener(SkillGuns::onProperties);
        NeoForge.EVENT_BUS.addListener(SkillGuns::onHurt);
        NeoForge.EVENT_BUS.addListener(SkillGuns::onTick);
    }

    private static void onHurt(EntityHurtByGunEvent.Pre event) {
        if (!GameProfile.on(GameProfile.TACZ_SKILLS)) {
            return;
        }
        if (event.getAttacker() instanceof Player player) {
            double steady = Stealth.low(player) ? 1.0 + SkillEffects.value(player, ModAttributes.STEADY_AIM) : 1.0;
            event.setBaseAmount((float) (event.getBaseAmount() * SkillEffects.value(player, ModAttributes.GUN_DAMAGE) * steady));
            event.setHeadshotMultiplier((float) (event.getHeadshotMultiplier() * SkillEffects.value(player, ModAttributes.HEADSHOT)));
        }
    }

    private static void onProperties(AttachmentPropertyEvent event) {
        if (!GameProfile.on(GameProfile.TACZ_SKILLS)) {
            return;
        }
        LivingEntity shooter = event.getShooter();
        if (!(shooter instanceof Player player)) {
            return;
        }
        AttachmentCacheProperty cache = event.getCacheProperty();
        double aim = SkillEffects.value(player, ModAttributes.AIM_TIME);
        Float ads = cache.getCache(GunProperties.ADS_TIME);
        if (ads != null && aim != 1.0) {
            cache.setCache(GunProperties.ADS_TIME, (float) (ads * aim));
        }
        double spread = SkillEffects.value(player, ModAttributes.SPREAD);
        Map<InaccuracyType, Float> inaccuracy = cache.getCache(GunProperties.INACCURACY);
        if (inaccuracy != null && spread != 1.0) {
            Map<InaccuracyType, Float> scaled = new EnumMap<>(InaccuracyType.class);
            inaccuracy.forEach((type, value) -> scaled.put(type, type == InaccuracyType.AIM ? value : (float) (value * spread)));
            cache.setCache(GunProperties.INACCURACY, scaled);
        }
        double recoil = SkillEffects.value(player, ModAttributes.RECOIL);
        ParameterizedCachePair<Float, Float> pair = cache.getCache(GunProperties.RECOIL);
        if (pair != null && recoil != 1.0) {
            scale(pair.left(), recoil);
            scale(pair.right(), recoil);
        }
    }

    private static void scale(ParameterizedCache<?> cache, double factor) {
        try {
            if (multiplier == null) {
                Field field = ParameterizedCache.class.getDeclaredField("multiplier");
                field.setAccessible(true);
                multiplier = field;
            }
            multiplier.setDouble(cache, multiplier.getDouble(cache) * factor);
        } catch (ReflectiveOperationException | RuntimeException ignored) {
        }
    }

    private static void onTick(PlayerTickEvent.Post event) {
        if (!GameProfile.on(GameProfile.TACZ_SKILLS)) {
            return;
        }
        if (!(event.getEntity() instanceof ServerPlayer player) || player.tickCount % 10 != 0) {
            return;
        }
        AttributeInstance speed = player.getAttribute(Attributes.MOVEMENT_SPEED);
        if (speed == null) {
            return;
        }
        double bonus = SkillEffects.value(player, ModAttributes.GUN_MOBILITY);
        boolean armed = bonus > 0.0 && IGun.getIGunOrNull(player.getMainHandItem()) != null;
        AttributeModifier current = speed.getModifier(MOBILITY);
        if (!armed) {
            if (current != null) {
                speed.removeModifier(MOBILITY);
            }
        } else if (current == null || current.amount() != bonus) {
            speed.addOrUpdateTransientModifier(new AttributeModifier(MOBILITY, bonus, AttributeModifier.Operation.ADD_MULTIPLIED_BASE));
        }
    }
}
