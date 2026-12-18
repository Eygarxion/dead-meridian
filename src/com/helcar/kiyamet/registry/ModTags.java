package com.helcar.kiyamet.registry;

import com.helcar.kiyamet.Kiyamet;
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
    public static final TagKey<EntityType<?>> ZOMBIES = TagKey.create(Registries.ENTITY_TYPE, Kiyamet.id("zombies"));
    public static final TagKey<Structure> DISABLED_STRUCTURES = TagKey.create(Registries.STRUCTURE, Kiyamet.id("disabled"));
    public static final TagKey<EntityType<?>> BOSSES = TagKey.create(Registries.ENTITY_TYPE, Kiyamet.id("bosses"));
    public static final TagKey<DamageType> GUN_BULLETS = TagKey.create(Registries.DAMAGE_TYPE, ResourceLocation.fromNamespaceAndPath("tacz", "bullets"));
    public static final TagKey<DamageType> CAUSES_BLEEDING = TagKey.create(Registries.DAMAGE_TYPE, Kiyamet.id("causes_bleeding"));
    public static final TagKey<EntityType<?>> CLIMBERS = TagKey.create(Registries.ENTITY_TYPE, Kiyamet.id("climbers"));
    public static final TagKey<EntityType<?>> HORDE = TagKey.create(Registries.ENTITY_TYPE, Kiyamet.id("horde"));
    public static final TagKey<Item> AIRCRAFT_FUEL = TagKey.create(Registries.ITEM, Kiyamet.id("aircraft_fuel"));
    public static final TagKey<Item> ACCESSORY_EYES = TagKey.create(Registries.ITEM, Kiyamet.id("accessories/eyes"));
    public static final TagKey<Item> ACCESSORY_BACK = TagKey.create(Registries.ITEM, Kiyamet.id("accessories/back"));
    public static final TagKey<Item> ACCESSORY_ARM = TagKey.create(Registries.ITEM, Kiyamet.id("accessories/arm"));
    public static final TagKey<Item> ACCESSORY_DEVICE = TagKey.create(Registries.ITEM, Kiyamet.id("accessories/device"));
    public static final TagKey<Block> INFECTION_SOURCE = TagKey.create(Registries.BLOCK, Kiyamet.id("infection_source"));
    public static final TagKey<Block> FUEL_PUMPS = TagKey.create(Registries.BLOCK, Kiyamet.id("fuel_pumps"));
    public static final TagKey<Block> ZOMBIE_BREAKABLE = TagKey.create(Registries.BLOCK, Kiyamet.id("zombie_breakable"));
    public static final ResourceKey<DamageType> INFECTION = ResourceKey.create(Registries.DAMAGE_TYPE, Kiyamet.id("infection"));
    public static final ResourceKey<DamageType> BARBED_WIRE = ResourceKey.create(Registries.DAMAGE_TYPE, Kiyamet.id("barbed_wire"));
    public static final ResourceKey<DamageType> BEAR_TRAP = ResourceKey.create(Registries.DAMAGE_TYPE, Kiyamet.id("bear_trap"));
    public static final ResourceKey<DamageType> SPIKED_BARREL = ResourceKey.create(Registries.DAMAGE_TYPE, Kiyamet.id("spiked_barrel"));
    public static final ResourceKey<DamageType> RADIATION = ResourceKey.create(Registries.DAMAGE_TYPE, Kiyamet.id("radiation"));
    public static final ResourceKey<DamageType> BLEEDING = ResourceKey.create(Registries.DAMAGE_TYPE, Kiyamet.id("bleeding"));

    private ModTags() {
    }

    public static DamageSource damage(Level level, ResourceKey<DamageType> type) {
        return new DamageSource(level.registryAccess().registryOrThrow(Registries.DAMAGE_TYPE).getHolderOrThrow(type));
    }
}
