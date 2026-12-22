package com.eygarxion.deadmeridian.client.menu;

import net.neoforged.neoforge.common.ModConfigSpec;


public final class MenuConfig {
    public static final ModConfigSpec SPEC;
    public static final ModConfigSpec.BooleanValue ANIMATED;
    public static final ModConfigSpec.BooleanValue AMBIENCE;

    static {
        ModConfigSpec.Builder builder = new ModConfigSpec.Builder();
        builder.push("main_menu");
        ANIMATED = builder.comment("Plays the animated main menu scene. Turn off on low-end machines to show a single still image instead.")
                .define("animated", true);
        AMBIENCE = builder.comment("Drifting fog, ash and the flickering street lamp on top of the animated scene.")
                .define("ambience", true);
        builder.pop();
        SPEC = builder.build();
    }

    private MenuConfig() {
    }

    public static boolean animated() {
        return !SPEC.isLoaded() || ANIMATED.get();
    }

    public static boolean ambience() {
        return !SPEC.isLoaded() || AMBIENCE.get();
    }
}
