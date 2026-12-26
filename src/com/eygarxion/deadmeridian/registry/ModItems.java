package com.eygarxion.deadmeridian.registry;

import com.eygarxion.deadmeridian.DeadMeridian;
import com.eygarxion.deadmeridian.attach.AttachRegistry;
import com.eygarxion.deadmeridian.fuel.FuelCanItem;
import com.eygarxion.deadmeridian.item.AccessoryItem;
import com.eygarxion.deadmeridian.item.AircraftItem;
import com.eygarxion.deadmeridian.item.AntidoteItem;
import com.eygarxion.deadmeridian.item.BiteGuardItem;
import com.eygarxion.deadmeridian.item.CameraLinkerItem;
import com.eygarxion.deadmeridian.item.CanOpenerItem;
import com.eygarxion.deadmeridian.item.MotionSensorItem;
import com.eygarxion.deadmeridian.item.MotorcycleItem;
import com.eygarxion.deadmeridian.item.NightVisionGogglesItem;
import com.eygarxion.deadmeridian.item.SealedCanItem;
import com.eygarxion.deadmeridian.item.SecondChanceItem;
import com.eygarxion.deadmeridian.item.SupplyItem;
import com.eygarxion.deadmeridian.story.ClassifiedFileItem;
import com.eygarxion.deadmeridian.story.DnaSampleItem;
import com.eygarxion.deadmeridian.story.SerumItem;
import com.eygarxion.deadmeridian.story.Story;
import com.eygarxion.deadmeridian.world.RadiationEvents;
import com.eygarxion.deadmeridian.world.StatusConfig;
import net.minecraft.core.registries.Registries;
import net.minecraft.network.chat.Component;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.sounds.SoundEvents;
import net.minecraft.world.effect.MobEffectInstance;
import net.minecraft.world.effect.MobEffects;
import net.minecraft.world.entity.EntityType;
import net.minecraft.world.entity.Mob;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.food.FoodProperties;
import net.minecraft.world.item.CreativeModeTab;
import net.minecraft.world.item.Item;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.item.Rarity;
import net.minecraft.world.item.UseAnim;
import net.minecraft.world.level.block.Block;
import net.neoforged.neoforge.common.DeferredSpawnEggItem;
import net.neoforged.neoforge.registries.DeferredHolder;
import net.neoforged.neoforge.registries.DeferredRegister;

import java.util.ArrayList;
import java.util.LinkedHashMap;
import java.util.List;
import java.util.Map;
import java.util.function.Supplier;

public final class ModItems {
    public static final DeferredRegister<Item> ITEMS = DeferredRegister.create(Registries.ITEM, DeadMeridian.MOD_ID);
    public static final DeferredRegister<CreativeModeTab> TABS = DeferredRegister.create(Registries.CREATIVE_MODE_TAB, DeadMeridian.MOD_ID);

    public static final DeferredHolder<Item, Item> SWOLLEN_EGG = egg("swollen", ModEntities.SWOLLEN, 0x8E9A4C, 0xC9B458);
    public static final DeferredHolder<Item, Item> PROWLER_EGG = egg("prowler", ModEntities.PROWLER, 0x5B6660, 0x2B2F2C);
    public static final DeferredHolder<Item, Item> SCREAMER_EGG = egg("screamer", ModEntities.SCREAMER, 0x8A9786, 0xD58FA6);
    public static final DeferredHolder<Item, Item> ABOMINATION_EGG = egg("abomination", ModEntities.ABOMINATION, 0x7A3B36, 0xD9CDB0);
    public static final DeferredHolder<Item, Item> BULWARK_EGG = egg("bulwark", ModEntities.BULWARK, 0x1E2230, 0xE8E8E0);
    public static final DeferredHolder<Item, Item> RUNNER_EGG = egg("runner", ModEntities.RUNNER, 0x3F4A3A, 0x2F4B74);
    public static final DeferredHolder<Item, Item> BLIND_EGG = egg("blind", ModEntities.BLIND, 0xB9B3A4, 0xC97C80);
    public static final DeferredHolder<Item, Item> CRAWLER_EGG = egg("crawler", ModEntities.CRAWLER, 0x6B7A5C, 0x6E1F1F);
    public static final DeferredHolder<Item, Item> SPITTER_EGG = egg("spitter", ModEntities.SPITTER, 0x8F9A62, 0x9FE04A);
    public static final DeferredHolder<Item, Item> SNARE_EGG = egg("snare", ModEntities.SNARE, 0x8E8C98, 0xD8E6C4);
    public static final DeferredHolder<Item, Item> DRIFTER_EGG = egg("drifter", ModEntities.DRIFTER, 0x5C1C24, 0x141012);
    public static final DeferredHolder<Item, Item> RUNAWAY_EGG = egg("runaway", ModEntities.RUNAWAY, 0x6E7A5A, 0xC4672A);
    public static final DeferredHolder<Item, Item> BROOD_MOTHER_EGG = egg("brood_mother", ModEntities.BROOD_MOTHER, 0x8A4A5A, 0xE07FA0);
    public static final DeferredHolder<Item, Item> SUBJECT_ZERO_EGG = egg("subject_zero", ModEntities.SUBJECT_ZERO, 0xD8DCE0, 0x3AB8E8);
    public static final DeferredHolder<Item, Item> MELTDOWN_EGG = egg("meltdown", ModEntities.MELTDOWN, 0xC4A834, 0x8CFF5A);
    public static final DeferredHolder<Item, Item> BANDIT_EGG = egg("bandit", ModEntities.BANDIT, 0x2E2B28, 0xA8322C);
    public static final DeferredHolder<Item, Item> SURVIVOR_EGG = egg("survivor", ModEntities.SURVIVOR, 0x7A2A2C, 0xE0B48C);
    public static final DeferredHolder<Item, Item> SOLDIER_EGG = egg("soldier", ModEntities.SOLDIER, 0x4B5233, 0x1E2116);
    public static final DeferredHolder<Item, Item> SULFURIC_ACID = ITEMS.register("sulfuric_acid",
            () -> new Item(new Item.Properties().stacksTo(16)));
    public static final DeferredHolder<Item, Item> ARAMID_POLYMER = ITEMS.register("aramid_polymer", () -> new Item(new Item.Properties()));
    public static final DeferredHolder<Item, Item> KEVLAR_FIBER = ITEMS.register("kevlar_fiber", () -> new Item(new Item.Properties()));
    public static final DeferredHolder<Item, Item> KEVLAR_FABRIC = ITEMS.register("kevlar_fabric", () -> new Item(new Item.Properties()));
    public static final DeferredHolder<Item, Item> BALLISTIC_PLATE = ITEMS.register("ballistic_plate",
            () -> new Item(new Item.Properties().stacksTo(16)));
    public static final DeferredHolder<Item, Item> HMG_BELT = ITEMS.register("hmg_belt", () -> new Item(new Item.Properties().stacksTo(16)));
    public static final DeferredHolder<Item, Item> AA_SHELL = ITEMS.register("aa_shell", () -> new Item(new Item.Properties().stacksTo(32)));
    public static final DeferredHolder<Item, Item> SECOND_CHANCE = ITEMS.register("second_chance",
            () -> new SecondChanceItem(new Item.Properties().stacksTo(1).rarity(Rarity.EPIC)));
    public static final DeferredHolder<Item, Item> ENGAGEMENT_RING = ITEMS.register("engagement_ring",
            () -> new Item(new Item.Properties().stacksTo(1).rarity(Rarity.RARE)));
    public static final DeferredHolder<Item, Item> GEIGER_COUNTER = ITEMS.register("geiger_counter",
            () -> new Item(new Item.Properties().stacksTo(1)));
    public static final DeferredHolder<Item, Item> NIGHT_VISION_GOGGLES = ITEMS.register("night_vision_goggles",
            () -> new NightVisionGogglesItem(new Item.Properties().stacksTo(1)));
    public static final DeferredHolder<Item, Item> MOTION_SENSOR = ITEMS.register("motion_sensor",
            () -> new MotionSensorItem(new Item.Properties().stacksTo(1)));
    public static final DeferredHolder<Item, Item> MILITARY_RADIO = ITEMS.register("military_radio",
            () -> new AccessoryItem(new Item.Properties().stacksTo(1)));
    public static final DeferredHolder<Item, Item> BITE_GUARD = ITEMS.register("bite_guard",
            () -> new BiteGuardItem(new Item.Properties().durability(150)));
    public static final DeferredHolder<Item, Item> KEYCARD = ITEMS.register("keycard", () -> new Item(new Item.Properties().stacksTo(1)));
    public static final DeferredHolder<Item, Item> ANTIDOTE = ITEMS.register("antidote",
            () -> new AntidoteItem(new Item.Properties().stacksTo(8).rarity(Rarity.UNCOMMON)));
    public static final DeferredHolder<Item, Item> GASOLINE_CAN = ITEMS.register("gasoline_can",
            () -> new FuelCanItem(new Item.Properties().stacksTo(4), true));
    public static final DeferredHolder<Item, Item> EMPTY_GASOLINE_CAN = ITEMS.register("empty_gasoline_can",
            () -> new FuelCanItem(new Item.Properties().stacksTo(16), false));
    public static final DeferredHolder<Item, Item> SCRAP_ROTOR = ITEMS.register("scrap_rotor", () -> new Item(new Item.Properties().stacksTo(16)));
    public static final DeferredHolder<Item, Item> GYROCOPTER = ITEMS.register("gyrocopter",
            () -> new AircraftItem(ModEntities.GYROCOPTER, new Item.Properties().stacksTo(1)));
    public static final DeferredHolder<Item, Item> HUEY = ITEMS.register("huey",
            () -> new AircraftItem(ModEntities.HUEY, new Item.Properties().stacksTo(1).rarity(Rarity.RARE)));
    public static final DeferredHolder<Item, Item> MOTORCYCLE = ITEMS.register("motorcycle",
            () -> new MotorcycleItem(new Item.Properties().stacksTo(1)));
    public static final DeferredHolder<Item, Item> CAN_OPENER = ITEMS.register("can_opener",
            () -> new CanOpenerItem(new Item.Properties().durability(94)));
    public static final DeferredHolder<Item, Item> BANDAGE = ITEMS.register("bandage",
            () -> new SupplyItem(new Item.Properties().stacksTo(16), 32, UseAnim.NONE, SoundEvents.WOOL_PLACE, entity -> {
                entity.heal(3.0F);
                entity.removeEffect(ModEffects.BLEEDING);
                entity.addEffect(new MobEffectInstance(MobEffects.REGENERATION, 100, 0));
            }));
    public static final DeferredHolder<Item, Item> FIRST_AID_KIT = ITEMS.register("first_aid_kit",
            () -> new SupplyItem(new Item.Properties().stacksTo(4).rarity(Rarity.UNCOMMON), 60, UseAnim.NONE,
                    SoundEvents.ARMOR_EQUIP_LEATHER.value(), entity -> {
                entity.heal(StatusConfig.FIRST_AID_HEAL.get().floatValue());
                entity.removeEffect(ModEffects.BLEEDING);
                entity.removeEffect(MobEffects.POISON);
                entity.addEffect(new MobEffectInstance(MobEffects.REGENERATION, 120, 1));
            }));
    public static final DeferredHolder<Item, Item> PAINKILLERS = ITEMS.register("painkillers",
            () -> new SupplyItem(new Item.Properties().stacksTo(8), 24, UseAnim.EAT, SoundEvents.GENERIC_EAT, entity -> {
                int ticks = StatusConfig.PAINKILLER_SECONDS.get() * 20;
                entity.removeEffect(MobEffects.MOVEMENT_SLOWDOWN);
                entity.removeEffect(MobEffects.CONFUSION);
                entity.addEffect(new MobEffectInstance(ModEffects.PAINKILLER, ticks, 0));
                entity.addEffect(new MobEffectInstance(MobEffects.ABSORPTION, ticks, 0));
            }));
    public static final DeferredHolder<Item, Item> ENERGY_DRINK = ITEMS.register("energy_drink",
            () -> new SupplyItem(new Item.Properties().stacksTo(16), 32, UseAnim.DRINK, SoundEvents.GENERIC_DRINK, entity -> {
                entity.addEffect(new MobEffectInstance(MobEffects.MOVEMENT_SPEED, StatusConfig.ENERGY_SECONDS.get() * 20, 0));
                if (entity instanceof Player player) {
                    player.getFoodData().eat(1, 0.2F);
                }
            }));
    public static final DeferredHolder<Item, Item> IODINE_PILLS = ITEMS.register("iodine_pills",
            () -> new SupplyItem(new Item.Properties().stacksTo(8), 24, UseAnim.EAT, SoundEvents.GENERIC_EAT, entity -> {
                if (entity instanceof ServerPlayer player) {
                    RadiationEvents.treat(player);
                }
            }));
    public static final List<DeferredHolder<Item, Item>> SEALED_CANS = new ArrayList<>();
    public static final DeferredHolder<Item, Item> COIN = ITEMS.register("coin", () -> new Item(new Item.Properties().stacksTo(64)));
    public static final DeferredHolder<Item, Item> BANKNOTE = ITEMS.register("banknote", () -> new Item(new Item.Properties().stacksTo(64)));
    public static final DeferredHolder<Item, Item> CHIPS = snack("chips", 3, 0.3F);
    public static final DeferredHolder<Item, Item> CHOCOLATE_BAR = snack("chocolate_bar", 4, 0.4F);
    public static final DeferredHolder<Item, Item> CRACKERS = snack("crackers", 3, 0.5F);
    public static final DeferredHolder<Item, Item> GRANOLA_BAR = snack("granola_bar", 5, 0.6F);
    public static final List<DeferredHolder<Item, Item>> OPENED_CANS = new ArrayList<>();

    static {
        can("tuna", 4, 1.0F);
        can("sardines", 3, 1.0F);
        can("beans", 4, 0.9F);
        can("corn", 3, 0.8F);
        can("peaches", 3, 0.75F);
        can("stew", 5, 1.1F);
        can("tomato_soup", 4, 0.85F);
        can("luncheon_meat", 4, 1.0F);
        can("peas", 3, 0.8F);
    }

    public static final DeferredHolder<Item, Item> TORN_CLOTH = ITEMS.register("torn_cloth", () -> new Item(new Item.Properties()));

    static {
        ITEMS.addAlias(ResourceLocation.fromNamespaceAndPath("deadmeridian_modpack", "torn_cloth"), TORN_CLOTH.getId());
    }

    public static final DeferredHolder<Item, Item> CLASSIFIED_FILE = ITEMS.register("classified_file",
            () -> new ClassifiedFileItem(new Item.Properties().stacksTo(1).rarity(Rarity.EPIC)));
    public static final DeferredHolder<Item, Item> MERIDIAN_SERUM = ITEMS.register("meridian_serum",
            () -> new SerumItem(new Item.Properties().stacksTo(1).rarity(Rarity.EPIC)));
    public static final Map<String, DeferredHolder<Item, Item>> DNA = new LinkedHashMap<>();

    static {
        for (String boss : Story.BOSSES) {
            DNA.put(boss, ITEMS.register("dna_" + boss, () -> new DnaSampleItem(boss, new Item.Properties().stacksTo(16).rarity(Rarity.EPIC))));
        }
    }

    public static final DeferredHolder<Item, Item> PROFESSOR_SPAWN_EGG = egg("professor", ModEntities.PROFESSOR, 0xE8E6DE, 0x6A6E74);

    public static final DeferredHolder<Item, Item> CAMERA_LINKER = ITEMS.register("camera_linker",
            () -> new CameraLinkerItem(new Item.Properties().stacksTo(1)));

    private static final List<Supplier<? extends Block>> FUNCTIONAL = List.of(
            ModBlocks.HMG_TURRET, ModBlocks.AA_GUN, ModBlocks.MILITARY_WORKBENCH);

    public static final DeferredHolder<CreativeModeTab, CreativeModeTab> TAB = TABS.register("main", () -> CreativeModeTab.builder()
            .title(Component.translatable("itemGroup.deadmeridian"))
            .icon(() -> new ItemStack(ModWeapons.FIRE_AXE.get()))
            .displayItems((parameters, output) -> {
                ModWeapons.ITEMS.getEntries().forEach(item -> output.accept(item.get()));
                ModArmor.ITEMS.getEntries().forEach(item -> output.accept(item.get()));
                ITEMS.getEntries().forEach(item -> output.accept(item.get()));
                AttachRegistry.ITEM_MAP.values().forEach(item -> output.accept(item.get()));
                FUNCTIONAL.forEach(block -> output.accept(block.get()));
            })
            .build());

    public static final DeferredHolder<CreativeModeTab, CreativeModeTab> DECOR_TAB = TABS.register("decor", () -> CreativeModeTab.builder()
            .title(Component.translatable("itemGroup.deadmeridian.decor"))
            .icon(() -> new ItemStack(ModBlocks.LCD_TV.get()))
            .withTabsBefore(TAB.getId())
            .displayItems((parameters, output) -> {
                ModBlocks.ITEMS.getEntries().stream().map(DeferredHolder::get)
                        .filter(item -> ModBlocks.CORPSES.stream().noneMatch(corpse -> corpse.get().asItem() == item))
                        .filter(item -> FUNCTIONAL.stream().noneMatch(block -> block.get().asItem() == item))
                        .forEach(output::accept);
                SiteBlocks.ITEMS.getEntries().stream().map(DeferredHolder::get)
                        .filter(item -> SiteBlocks.CORPSES.stream().noneMatch(corpse -> corpse.get().asItem() == item))
                        .forEach(output::accept);
            })
            .build());
    public static final DeferredHolder<CreativeModeTab, CreativeModeTab> CORPSE_TAB = TABS.register("corpses", () -> CreativeModeTab.builder()
            .title(Component.translatable("itemGroup.deadmeridian.corpses"))
            .icon(() -> new ItemStack(ModBlocks.CORPSE_PATIENT.get()))
            .withTabsBefore(DECOR_TAB.getId())
            .displayItems((parameters, output) -> {
                ModBlocks.CORPSES.forEach(corpse -> output.accept(corpse.get()));
                SiteBlocks.CORPSES.forEach(corpse -> output.accept(corpse.get()));
            })
            .build());

    private ModItems() {
    }

    private static DeferredHolder<Item, Item> snack(String name, int nutrition, float saturation) {
        return ITEMS.register(name, () -> new Item(new Item.Properties().stacksTo(32)
                .food(new FoodProperties.Builder().nutrition(nutrition).saturationModifier(saturation).fast().build())));
    }

    private static void can(String name, int nutrition, float saturation) {
        SEALED_CANS.add(ITEMS.register("canned_" + name, () -> new SealedCanItem(new Item.Properties().stacksTo(32))));
        OPENED_CANS.add(ITEMS.register("opened_" + name, () -> new Item(new Item.Properties().stacksTo(32)
                .food(new FoodProperties.Builder().nutrition(nutrition).saturationModifier(saturation).build()))));
    }

    private static DeferredHolder<Item, Item> egg(String name, Supplier<? extends EntityType<? extends Mob>> type, int base, int spots) {
        return ITEMS.register(name + "_spawn_egg", () -> new DeferredSpawnEggItem(type, base, spots, new Item.Properties()));
    }
}
