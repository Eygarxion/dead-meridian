package com.helcar.kiyamet.registry;

import com.helcar.kiyamet.Kiyamet;
import com.helcar.kiyamet.accessory.AccessoryMenu;
import com.helcar.kiyamet.crafting.WorkbenchMenu;
import com.helcar.kiyamet.power.GeneratorMenu;
import net.minecraft.core.registries.Registries;
import net.minecraft.world.flag.FeatureFlags;
import net.minecraft.world.inventory.MenuType;
import net.neoforged.neoforge.registries.DeferredHolder;
import net.neoforged.neoforge.registries.DeferredRegister;


public final class ModMenus {
    public static final DeferredRegister<MenuType<?>> MENUS = DeferredRegister.create(Registries.MENU, Kiyamet.MOD_ID);

    public static final DeferredHolder<MenuType<?>, MenuType<AccessoryMenu>> ACCESSORIES = MENUS.register("accessories",
            () -> new MenuType<>(AccessoryMenu::new, FeatureFlags.VANILLA_SET));

    public static final DeferredHolder<MenuType<?>, MenuType<WorkbenchMenu>> WORKBENCH = MENUS.register("workbench",
            () -> new MenuType<>(WorkbenchMenu::new, FeatureFlags.VANILLA_SET));

    public static final DeferredHolder<MenuType<?>, MenuType<GeneratorMenu>> GENERATOR = MENUS.register("generator",
            () -> new MenuType<>(GeneratorMenu::new, FeatureFlags.VANILLA_SET));

    private ModMenus() {
    }
}
