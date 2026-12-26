package com.eygarxion.deadmeridian.registry;

import com.eygarxion.deadmeridian.DeadMeridian;
import com.eygarxion.deadmeridian.entity.projectile.Grenade;
import com.eygarxion.deadmeridian.entity.projectile.Molotov;
import com.eygarxion.deadmeridian.entity.projectile.PipeBomb;
import com.eygarxion.deadmeridian.entity.projectile.SmokeGrenade;
import com.eygarxion.deadmeridian.item.MeleeWeaponItem;
import com.eygarxion.deadmeridian.item.ThrowableItem;
import net.minecraft.core.component.DataComponents;
import net.minecraft.core.registries.Registries;
import net.minecraft.tags.BlockTags;
import net.minecraft.tags.ItemTags;
import net.minecraft.world.item.AxeItem;
import net.minecraft.world.item.Item;
import net.minecraft.world.item.Items;
import net.minecraft.world.item.SwordItem;
import net.minecraft.world.item.Tier;
import net.minecraft.world.item.crafting.Ingredient;
import net.neoforged.neoforge.common.SimpleTier;
import net.neoforged.neoforge.registries.DeferredHolder;
import net.neoforged.neoforge.registries.DeferredRegister;

import java.util.function.Supplier;

public final class ModWeapons {
    public static final DeferredRegister<Item> ITEMS = DeferredRegister.create(Registries.ITEM, DeadMeridian.MOD_ID);

    private static final Supplier<Ingredient> IRON = () -> Ingredient.of(Items.IRON_INGOT);
    private static final Supplier<Ingredient> PLANKS = () -> Ingredient.of(ItemTags.PLANKS);

    public static final DeferredHolder<Item, Item> POLICE_BATON = blunt("police_baton", 650, 5.0, 1.7, 3.0, 0.2, IRON);
    public static final DeferredHolder<Item, Item> HUNTING_KNIFE = blade("hunting_knife", 450, 4.5, 2.2, 2.4, IRON);
    public static final DeferredHolder<Item, Item> CLEAVER = blade("cleaver", 500, 6.0, 1.5, 2.6, IRON);
    public static final DeferredHolder<Item, Item> MACHETE = blade("machete", 550, 6.5, 1.6, 3.1, IRON);
    public static final DeferredHolder<Item, Item> KATANA = blade("katana", 900, 8.0, 1.5, 3.6, IRON);
    public static final DeferredHolder<Item, Item> HAMMER = blunt("hammer", 700, 6.0, 1.3, 2.6, 0.2, IRON);
    public static final DeferredHolder<Item, Item> CROWBAR = blunt("crowbar", 1400, 6.5, 1.2, 3.1, 0.3, IRON);
    public static final DeferredHolder<Item, Item> METAL_PIPE = blunt("metal_pipe", 500, 6.0, 1.2, 3.1, 0.3, IRON);
    public static final DeferredHolder<Item, Item> PIPE_WRENCH = blunt("pipe_wrench", 900, 7.0, 1.0, 2.8, 0.4, IRON);
    public static final DeferredHolder<Item, Item> BASEBALL_BAT = blunt("baseball_bat", 350, 7.0, 1.0, 3.4, 0.8, PLANKS);
    public static final DeferredHolder<Item, Item> SPIKED_BAT = blunt("spiked_bat", 300, 8.5, 0.95, 3.4, 0.6, PLANKS);
    public static final DeferredHolder<Item, Item> SLEDGEHAMMER = blunt("sledgehammer", 1100, 13.0, 0.6, 3.5, 1.2, IRON);
    public static final DeferredHolder<Item, Item> FIRE_AXE = ITEMS.register("fire_axe", () -> new AxeItem(tier(800, IRON),
            new Item.Properties().attributes(MeleeWeaponItem.stats(10.0, 0.85, 3.5, 0.4))));

    public static final DeferredHolder<Item, Item> MOLOTOV = ITEMS.register("molotov",
            () -> new ThrowableItem(Molotov::new, 1.0F, new Item.Properties().stacksTo(8)));
    public static final DeferredHolder<Item, Item> PIPE_BOMB = ITEMS.register("pipe_bomb",
            () -> new ThrowableItem(PipeBomb::new, 0.95F, new Item.Properties().stacksTo(8)));
    public static final DeferredHolder<Item, Item> GRENADE = ITEMS.register("grenade",
            () -> new ThrowableItem(Grenade::new, 1.05F, new Item.Properties().stacksTo(16)));
    public static final DeferredHolder<Item, Item> SMOKE_GRENADE = ITEMS.register("smoke_grenade",
            () -> new ThrowableItem(SmokeGrenade::new, 1.0F, new Item.Properties().stacksTo(16)));

    private ModWeapons() {
    }

    private static Tier tier(int uses, Supplier<Ingredient> repair) {
        return new SimpleTier(BlockTags.INCORRECT_FOR_IRON_TOOL, uses, 6.0F, 0.0F, 14, repair);
    }

    private static DeferredHolder<Item, Item> blunt(String name, int uses, double damage, double speed, double reach, double knockback,
            Supplier<Ingredient> repair) {
        return ITEMS.register(name, () -> new MeleeWeaponItem(tier(uses, repair),
                new Item.Properties().attributes(MeleeWeaponItem.stats(damage, speed, reach, knockback))));
    }

    private static DeferredHolder<Item, Item> blade(String name, int uses, double damage, double speed, double reach, Supplier<Ingredient> repair) {
        return ITEMS.register(name, () -> new MeleeWeaponItem(tier(uses, repair),
                new Item.Properties().attributes(MeleeWeaponItem.stats(damage, speed, reach, 0.0))
                        .component(DataComponents.TOOL, SwordItem.createToolProperties())));
    }
}
