package com.eygarxion.deadmeridian.skill;

import com.eygarxion.deadmeridian.DeadMeridian;
import com.eygarxion.deadmeridian.registry.ModAttributes;
import com.eygarxion.deadmeridian.registry.ModTags;
import net.minecraft.core.Holder;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.world.entity.Entity;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.entity.ai.attributes.Attribute;
import net.minecraft.world.entity.ai.attributes.AttributeInstance;
import net.minecraft.world.entity.ai.attributes.AttributeModifier;
import net.minecraft.world.entity.ai.attributes.Attributes;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.food.FoodData;
import net.minecraft.world.level.GameRules;
import net.neoforged.bus.api.SubscribeEvent;
import net.neoforged.neoforge.event.entity.living.LivingIncomingDamageEvent;
import net.neoforged.neoforge.event.entity.player.PlayerEvent;
import net.neoforged.neoforge.event.tick.PlayerTickEvent;

import java.util.Map;
import java.util.UUID;
import java.util.concurrent.ConcurrentHashMap;

public final class SkillEffects {
    private static final Map<UUID, Float> EXHAUSTION = new ConcurrentHashMap<>();
    private static final ResourceLocation MOVE = DeadMeridian.id("skill_move");

    private SkillEffects() {
    }

    public static double value(LivingEntity entity, Holder<Attribute> attribute) {
        AttributeInstance instance = entity.getAttribute(attribute);
        return instance == null ? attribute.value().getDefaultValue() : instance.getValue();
    }

    @SubscribeEvent
    public static void onPlayerTick(PlayerTickEvent.Post event) {
        if (!(event.getEntity() instanceof ServerPlayer player)) {
            return;
        }
        if (player.tickCount % 10 == 0) {
            movement(player);
        }
        if (player.isCreative() || player.isSpectator()) {
            return;
        }
        FoodData food = player.getFoodData();
        float now = food.getExhaustionLevel();
        Float before = EXHAUSTION.get(player.getUUID());
        double rate = value(player, ModAttributes.HUNGER_RATE) * (player.isSprinting() ? value(player, ModAttributes.SPRINT_HUNGER) : 1.0);
        if (before != null && now > before && rate != 1.0) {
            now = (float) (before + (now - before) * rate);
            food.setExhaustion(now);
        }
        EXHAUSTION.put(player.getUUID(), now);
        if (player.tickCount % 80 == 0 && player.isAlive() && player.isHurt() && food.getFoodLevel() >= 18
                && player.serverLevel().getGameRules().getBoolean(GameRules.RULE_NATURAL_REGENERATION)) {
            double bonus = value(player, ModAttributes.REGENERATION);
            if (bonus > 0.0) {
                player.heal((float) bonus);
            }
        }
    }

    private static void movement(ServerPlayer player) {
        AttributeInstance speed = player.getAttribute(Attributes.MOVEMENT_SPEED);
        if (speed == null) {
            return;
        }
        double bonus = value(player, ModAttributes.MOVE_BONUS);
        AttributeModifier current = speed.getModifier(MOVE);
        if (bonus <= 0.0) {
            if (current != null) {
                speed.removeModifier(MOVE);
            }
        } else if (current == null || current.amount() != bonus) {
            speed.addOrUpdateTransientModifier(new AttributeModifier(MOVE, bonus, AttributeModifier.Operation.ADD_MULTIPLIED_BASE));
        }
    }

    @SubscribeEvent
    public static void onLogout(PlayerEvent.PlayerLoggedOutEvent event) {
        EXHAUSTION.remove(event.getEntity().getUUID());
    }

    @SubscribeEvent
    public static void onDamage(LivingIncomingDamageEvent event) {
        Entity source = event.getSource().getEntity();
        if (source instanceof Player attacker && source != event.getEntity()) {
            float amount = event.getAmount();
            if (event.getSource().getDirectEntity() == attacker) {
                amount *= (float) (1.0 + value(attacker, ModAttributes.MELEE_DAMAGE));
            }
            if (event.getEntity().getType().is(ModTags.ZOMBIES)) {
                amount *= (float) (1.0 + value(attacker, ModAttributes.ZOMBIE_SLAYER));
            }
            event.setAmount(amount);
        }
        if (!(event.getEntity() instanceof Player player)) {
            return;
        }
        Entity attacker = event.getSource().getEntity();
        if (attacker != null && attacker.getType().is(ModTags.ZOMBIES)) {
            event.setAmount((float) (event.getAmount() * value(player, ModAttributes.ZOMBIE_DAMAGE)));
        }
    }
}
