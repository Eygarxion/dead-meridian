package com.eygarxion.deadmeridian.world;

import com.eygarxion.deadmeridian.DeadMeridian;
import com.eygarxion.deadmeridian.compat.ZombieGuns;
import com.eygarxion.deadmeridian.registry.ModWeapons;
import com.eygarxion.deadmeridian.world.population.Populations;
import com.eygarxion.deadmeridian.world.structure.Relocated;
import net.minecraft.core.Registry;
import net.minecraft.core.registries.BuiltInRegistries;
import net.minecraft.core.registries.Registries;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.util.RandomSource;
import net.minecraft.world.entity.EntityType;
import net.minecraft.world.entity.EquipmentSlot;
import net.minecraft.world.entity.monster.Zombie;
import net.minecraft.world.item.ArmorItem;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.level.levelgen.structure.Structure;
import net.neoforged.bus.api.SubscribeEvent;
import net.neoforged.fml.ModList;
import net.neoforged.neoforge.event.entity.EntityJoinLevelEvent;

import java.util.List;
import java.util.Map;

public final class ZombieOutfits {
    private record Outfit(String name, float chance) {
    }

    private static final List<Outfit> OUTFITS = List.of(
            new Outfit("police", 0.014F),
            new Outfit("firefighter", 0.012F),
            new Outfit("hazmat", 0.01F),
            new Outfit("desert", 0.005F),
            new Outfit("forest", 0.005F),
            new Outfit("night", 0.004F));
    private static final float ARMOR_DROP = 0.015F;
    private static final Map<String, List<Outfit>> THEMES = Map.of(
            "school", List.of(new Outfit("police", 0.1F)),
            "military_base", List.of(new Outfit("forest", 0.4F), new Outfit("desert", 0.18F), new Outfit("night", 0.14F)),
            "research_facility", List.of(new Outfit("hazmat", 0.3F), new Outfit("night", 0.06F)),
            "radio_tower", List.of(new Outfit("firefighter", 0.08F), new Outfit("forest", 0.06F)),
            "nuclear_facility", List.of(new Outfit("hazmat", 0.4F), new Outfit("night", 0.08F)),
            "waste_depot", List.of(new Outfit("hazmat", 0.35F), new Outfit("night", 0.05F)),
            "scrapyard", List.of(new Outfit("firefighter", 0.05F), new Outfit("hazmat", 0.06F)));

    private ZombieOutfits() {
    }

    @SubscribeEvent
    public static void onJoin(EntityJoinLevelEvent event) {
        if (event.getLevel().isClientSide() || event.loadedFromDisk() || Populations.restoring() || !(event.getEntity() instanceof Zombie zombie)
                || zombie.getType() != EntityType.ZOMBIE || zombie.isBaby()) {
            return;
        }
        RandomSource random = zombie.getRandom();
        List<Outfit> theme = theme(zombie);
        float roll = random.nextFloat();
        for (Outfit outfit : theme == null ? OUTFITS : theme) {
            roll -= outfit.chance();
            if (roll < 0.0F) {
                dress(zombie, outfit.name());
                return;
            }
        }
    }

    private static List<Outfit> theme(Zombie zombie) {
        if (!(zombie.level() instanceof ServerLevel level)) {
            return null;
        }
        Registry<Structure> structures = level.registryAccess().registryOrThrow(Registries.STRUCTURE);
        for (Map.Entry<String, List<Outfit>> entry : THEMES.entrySet()) {
            Structure structure = structures.get(ResourceLocation.parse(Relocated.id(DeadMeridian.MOD_ID + ":" + entry.getKey())));
            if (structure != null && level.structureManager().getStructureAt(zombie.blockPosition(), structure).isValid()) {
                return entry.getValue();
            }
        }
        return null;
    }

    public static void dress(Zombie zombie, String outfit) {
        for (ArmorItem.Type type : List.of(ArmorItem.Type.HELMET, ArmorItem.Type.CHESTPLATE, ArmorItem.Type.LEGGINGS, ArmorItem.Type.BOOTS)) {
            ItemStack piece = new ItemStack(BuiltInRegistries.ITEM.get(DeadMeridian.id(outfit + "_" + type.getName())));
            zombie.setItemSlot(type.getSlot(), piece);
            zombie.setDropChance(type.getSlot(), ARMOR_DROP);
        }
        switch (outfit) {
            case "police" -> hold(zombie, new ItemStack(ModWeapons.POLICE_BATON.get()), 0.08F);
            case "firefighter" -> hold(zombie, new ItemStack(ModWeapons.FIRE_AXE.get()), 0.08F);
            case "hazmat" -> hold(zombie, new ItemStack(ModWeapons.MOLOTOV.get()), 0.0F);
            default -> {
                if (ModList.get().isLoaded("tacz") && GameProfile.on(GameProfile.TACZ_NPC_GUNS)) {
                    hold(zombie, ZombieGuns.rifle(zombie.level()), 0.005F);
                } else {
                    hold(zombie, ItemStack.EMPTY, 0.0F);
                }
            }
        }
    }

    private static void hold(Zombie zombie, ItemStack stack, float dropChance) {
        zombie.setItemSlot(EquipmentSlot.MAINHAND, stack);
        zombie.setLeftHanded(false);
        zombie.setDropChance(EquipmentSlot.MAINHAND, dropChance);
        zombie.setCanPickUpLoot(false);
    }
}
