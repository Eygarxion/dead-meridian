package com.eygarxion.deadmeridian.registry;

import com.eygarxion.deadmeridian.DeadMeridian;
import net.minecraft.core.Holder;
import net.minecraft.core.registries.Registries;
import net.minecraft.world.entity.EntityType;
import net.minecraft.world.entity.ai.attributes.Attribute;
import net.minecraft.world.entity.ai.attributes.RangedAttribute;
import net.neoforged.neoforge.event.entity.EntityAttributeModificationEvent;
import net.neoforged.neoforge.registries.DeferredHolder;
import net.neoforged.neoforge.registries.DeferredRegister;
import java.util.List;


public final class ModAttributes {
    public static final DeferredRegister<Attribute> ATTRIBUTES = DeferredRegister.create(Registries.ATTRIBUTE, DeadMeridian.MOD_ID);

    public static final DeferredHolder<Attribute, Attribute> HUNGER_RATE = scale("hunger_rate", 0.1, 2.0);
    public static final DeferredHolder<Attribute, Attribute> LOOT_CHANCE = bonus("loot_chance", 1.0);
    public static final DeferredHolder<Attribute, Attribute> GUN_DAMAGE = scale("gun_damage", 0.1, 5.0);
    public static final DeferredHolder<Attribute, Attribute> HEADSHOT = scale("headshot", 0.1, 5.0);
    public static final DeferredHolder<Attribute, Attribute> RECOIL = scale("recoil", 0.1, 2.0);
    public static final DeferredHolder<Attribute, Attribute> AIM_TIME = scale("aim_time", 0.1, 2.0);
    public static final DeferredHolder<Attribute, Attribute> SPREAD = scale("spread", 0.1, 2.0);
    public static final DeferredHolder<Attribute, Attribute> GUN_MOBILITY = bonus("gun_mobility", 1.0);
    public static final DeferredHolder<Attribute, Attribute> INFECTION_CHANCE = scale("infection_chance", 0.25, 2.0);
    public static final DeferredHolder<Attribute, Attribute> ZOMBIE_DAMAGE = scale("zombie_damage", 0.1, 2.0);
    public static final DeferredHolder<Attribute, Attribute> REGENERATION = bonus("regeneration", 4.0);
    public static final DeferredHolder<Attribute, Attribute> BLEED_THRESHOLD = scale("bleed_threshold", 0.1, 2.0);
    public static final DeferredHolder<Attribute, Attribute> RADIATION_INTAKE = scale("radiation_intake", 0.25, 2.0);
    public static final DeferredHolder<Attribute, Attribute> STEP_NOISE = scale("step_noise", 0.3, 2.0);
    public static final DeferredHolder<Attribute, Attribute> SPRINT_HUNGER = scale("sprint_hunger", 0.3, 2.0);
    public static final DeferredHolder<Attribute, Attribute> REPAIR_COST = scale("repair_cost", 0.5, 2.0);
    public static final DeferredHolder<Attribute, Attribute> DURABILITY_SAVING = bonus("durability_saving", 0.6);
    public static final DeferredHolder<Attribute, Attribute> WEAPON_CARE = bonus("weapon_care", 0.6);
    public static final DeferredHolder<Attribute, Attribute> ARMOR_CARE = bonus("armor_care", 0.6);
    public static final DeferredHolder<Attribute, Attribute> MOVE_BONUS = bonus("move_bonus", 0.2);
    public static final DeferredHolder<Attribute, Attribute> CRAFT_SPEED = bonus("craft_speed", 0.5);
    public static final DeferredHolder<Attribute, Attribute> MEDICAL_SPEED = bonus("medical_speed", 0.5);
    public static final DeferredHolder<Attribute, Attribute> MEDICAL_POTENCY = bonus("medical_potency", 1.0);
    public static final DeferredHolder<Attribute, Attribute> MELEE_DAMAGE = bonus("melee_damage", 1.0);
    public static final DeferredHolder<Attribute, Attribute> ZOMBIE_SLAYER = bonus("zombie_slayer", 1.0);

    public static final DeferredHolder<Attribute, Attribute> FUEL_ECONOMY = scale("fuel_economy", 0.3, 2.0);
    public static final DeferredHolder<Attribute, Attribute> BLOODLUST = bonus("bloodlust", 1.0);
    public static final DeferredHolder<Attribute, Attribute> LAST_STAND = bonus("last_stand", 1.0);
    public static final DeferredHolder<Attribute, Attribute> STEADY_AIM = bonus("steady_aim", 1.0);
    public static final DeferredHolder<Attribute, Attribute> GHOST = bonus("ghost", 1.0);

    private ModAttributes() {
    }

    private static DeferredHolder<Attribute, Attribute> scale(String name, double min, double max) {
        return ATTRIBUTES.register(name, () -> new RangedAttribute("attribute.name.deadmeridian." + name, 1.0, min, max).setSyncable(true));
    }

    private static DeferredHolder<Attribute, Attribute> bonus(String name, double max) {
        return ATTRIBUTES.register(name, () -> new RangedAttribute("attribute.name.deadmeridian." + name, 0.0, 0.0, max).setSyncable(true));
    }

    public static void attach(EntityAttributeModificationEvent event) {
        for (Holder<Attribute> attribute : List.<Holder<Attribute>>of(HUNGER_RATE, LOOT_CHANCE, GUN_DAMAGE, HEADSHOT, RECOIL, AIM_TIME, SPREAD, GUN_MOBILITY,
                INFECTION_CHANCE, ZOMBIE_DAMAGE, REGENERATION, BLEED_THRESHOLD, RADIATION_INTAKE, STEP_NOISE, SPRINT_HUNGER, REPAIR_COST, DURABILITY_SAVING,
                WEAPON_CARE, ARMOR_CARE, MOVE_BONUS, CRAFT_SPEED, MEDICAL_SPEED, MEDICAL_POTENCY, MELEE_DAMAGE, ZOMBIE_SLAYER,
                FUEL_ECONOMY, BLOODLUST, LAST_STAND, STEADY_AIM, GHOST)) {
            event.add(EntityType.PLAYER, attribute);
        }
    }
}
