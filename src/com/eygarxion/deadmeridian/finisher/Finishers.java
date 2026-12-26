package com.eygarxion.deadmeridian.finisher;

import com.eygarxion.deadmeridian.item.MeleeWeaponItem;
import com.eygarxion.deadmeridian.registry.ModAttributes;
import com.eygarxion.deadmeridian.registry.ModTags;
import net.minecraft.core.Holder;
import net.minecraft.core.registries.BuiltInRegistries;
import net.minecraft.tags.ItemTags;
import net.minecraft.world.damagesource.CombatRules;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.entity.ai.attributes.Attribute;
import net.minecraft.world.entity.ai.attributes.AttributeInstance;
import net.minecraft.world.entity.ai.attributes.Attributes;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.item.AxeItem;
import net.minecraft.world.item.Item;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.item.MaceItem;
import net.minecraft.world.item.SwordItem;
import net.minecraft.world.item.TridentItem;

import java.util.Set;

public final class Finishers {
    public static final int KILLS = 5;
    public static final String NEED = "deadmeridian_finisher_need";
    public static final String FREE = "deadmeridian_finisher_free";

    private static final Set<String> BOSSES = Set.of("abomination", "bulwark", "drifter", "meltdown", "runaway", "brood_mother", "subject_zero");

    private Finishers() {
    }

    private static String path(LivingEntity target) {
        var key = BuiltInRegistries.ENTITY_TYPE.getKey(target.getType());
        return "deadmeridian".equals(key.getNamespace()) ? key.getPath() : "";
    }

    public static boolean eligible(LivingEntity target) {
        return target.isAlive() && target.getType().is(ModTags.ZOMBIES) && !boss(target);
    }

    public static boolean boss(LivingEntity target) {
        return BOSSES.contains(path(target));
    }

    public static boolean armed(Player player) {
        return melee(player.getMainHandItem());
    }

    public static boolean melee(ItemStack stack) {
        Item item = stack.getItem();
        return item instanceof MeleeWeaponItem || item instanceof SwordItem || item instanceof AxeItem || item instanceof MaceItem
                || item instanceof TridentItem || stack.is(ItemTags.SWORDS) || stack.is(ItemTags.AXES);
    }

    private static double bonus(Player player, Holder<Attribute> attribute) {
        AttributeInstance instance = player.getAttribute(attribute);
        return instance == null ? 0.0 : instance.getValue();
    }

    public static float damage(Player player) {
        double damage = player.getAttributeValue(Attributes.ATTACK_DAMAGE);
        damage *= 1.0 + bonus(player, ModAttributes.MELEE_DAMAGE);
        damage *= 1.0 + bonus(player, ModAttributes.ZOMBIE_SLAYER);
        return (float) damage;
    }

    public static byte[] options(LivingEntity target) {
        return FinisherClips.forType(path(target));
    }

    public static boolean lethal(Player player, LivingEntity target) {
        if (!armed(player)) {
            return false;
        }
        float after = CombatRules.getDamageAfterAbsorb(target, damage(player), player.damageSources().playerAttack(player),
                (float) target.getArmorValue(), (float) target.getAttributeValue(Attributes.ARMOR_TOUGHNESS));
        return after >= target.getHealth() + target.getAbsorptionAmount();
    }

    public static boolean reachable(Player player, LivingEntity target) {
        double reach = player.entityInteractionRange() + 1.0;
        return target.getBoundingBox().distanceToSqr(player.getEyePosition()) <= reach * reach;
    }

    public static boolean free(Player player) {
        return !player.isPassenger() && !player.isSleeping() && !player.isSwimming() && !player.isVisuallyCrawling() && !player.isFallFlying()
                && !player.isInWater();
    }

    public static boolean level(Player player, LivingEntity target) {
        return Math.abs(player.getY() - target.getY()) < 1.3;
    }

    public static boolean usable(Player player, LivingEntity target) {
        return free(player) && eligible(target) && reachable(player, target) && level(player, target) && lethal(player, target);
    }
}
