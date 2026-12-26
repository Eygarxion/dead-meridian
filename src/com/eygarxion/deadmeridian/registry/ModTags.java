package com.eygarxion.deadmeridian.registry;

import com.eygarxion.deadmeridian.DeadMeridian;
import net.minecraft.core.registries.Registries;
import net.minecraft.resources.ResourceKey;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.tags.TagKey;
import net.minecraft.world.damagesource.DamageSource;
import net.minecraft.world.damagesource.DamageType;
import net.minecraft.world.entity.EntityType;
import net.minecraft.world.item.Item;
import net.minecraft.world.level.Level;
import net.minecraft.world.level.block.Block;
import net.minecraft.world.level.levelgen.structure.Structure;

public final class ModTags {
    public static final TagKey<EntityType<?>> ZOMBIES = TagKey.create(Registries.ENTITY_TYPE, DeadMeridian.id("zombies"));
    public static final TagKey<Structure> DISABLED_STRUCTURES = TagKey.create(Registries.STRUCTURE, DeadMeridian.id("disabled"));
    public static final TagKey<EntityType<?>> BOSSES = TagKey.create(Registries.ENTITY_TYPE, DeadMeridian.id("bosses"));
    public static final TagKey<DamageType> GUN_BULLETS = TagKey.create(Registries.DAMAGE_TYPE,
            ResourceLocation.fromNamespaceAndPath("tacz", "bullets"));
    public static final TagKey<DamageType> CAUSES_BLEEDING = TagKey.create(Registries.DAMAGE_TYPE, DeadMeridian.id("causes_bleeding"));
    public static final TagKey<EntityType<?>> CLIMBERS = TagKey.create(Registries.ENTITY_TYPE, DeadMeridian.id("climbers"));
    public static final TagKey<EntityType<?>> HORDE = TagKey.create(Registries.ENTITY_TYPE, DeadMeridian.id("horde"));
    public static final TagKey<Item> AIRCRAFT_FUEL = TagKey.create(Registries.ITEM, DeadMeridian.id("aircraft_fuel"));
    public static final TagKey<Item> ACCESSORY_EYES = TagKey.create(Registries.ITEM, DeadMeridian.id("accessories/eyes"));
    public static final TagKey<Item> ACCESSORY_BACK = TagKey.create(Registries.ITEM, DeadMeridian.id("accessories/back"));
    public static final TagKey<Item> ACCESSORY_ARM = TagKey.create(Registries.ITEM, DeadMeridian.id("accessories/arm"));
    public static final TagKey<Item> ACCESSORY_DEVICE = TagKey.create(Registries.ITEM, DeadMeridian.id("accessories/device"));
    public static final TagKey<Block> INFECTION_SOURCE = TagKey.create(Registries.BLOCK, DeadMeridian.id("infection_source"));
    public static final TagKey<Block> FUEL_PUMPS = TagKey.create(Registries.BLOCK, DeadMeridian.id("fuel_pumps"));
    public static final TagKey<Block> ZOMBIE_BREAKABLE = TagKey.create(Registries.BLOCK, DeadMeridian.id("zombie_breakable"));
    public static final ResourceKey<DamageType> INFECTION = ResourceKey.create(Registries.DAMAGE_TYPE, DeadMeridian.id("infection"));
    public static final ResourceKey<DamageType> BARBED_WIRE = ResourceKey.create(Registries.DAMAGE_TYPE, DeadMeridian.id("barbed_wire"));
    public static final ResourceKey<DamageType> BEAR_TRAP = ResourceKey.create(Registries.DAMAGE_TYPE, DeadMeridian.id("bear_trap"));
    public static final ResourceKey<DamageType> SPIKED_BARREL = ResourceKey.create(Registries.DAMAGE_TYPE, DeadMeridian.id("spiked_barrel"));
    public static final ResourceKey<DamageType> RADIATION = ResourceKey.create(Registries.DAMAGE_TYPE, DeadMeridian.id("radiation"));
    public static final ResourceKey<DamageType> BLEEDING = ResourceKey.create(Registries.DAMAGE_TYPE, DeadMeridian.id("bleeding"));

    private ModTags() {
    }

    public static DamageSource damage(Level level, ResourceKey<DamageType> type) {
        return new DamageSource(level.registryAccess().registryOrThrow(Registries.DAMAGE_TYPE).getHolderOrThrow(type));
    }
}
