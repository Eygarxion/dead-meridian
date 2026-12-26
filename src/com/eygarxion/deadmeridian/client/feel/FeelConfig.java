package com.eygarxion.deadmeridian.client.feel;

import net.neoforged.neoforge.common.ModConfigSpec;

public final class FeelConfig {
    public static final ModConfigSpec SPEC;
    public static final ModConfigSpec.DoubleValue INTENSITY;
    public static final ModConfigSpec.BooleanValue CAMERA;
    public static final ModConfigSpec.BooleanValue BLOOD;
    public static final ModConfigSpec.BooleanValue DIRECTION;
    public static final ModConfigSpec.BooleanValue NEAR_MISS;
    public static final ModConfigSpec.BooleanValue EXPLOSIONS;
    public static final ModConfigSpec.BooleanValue LOW_HEALTH;
    public static final ModConfigSpec.DoubleValue LOW_HEALTH_AT;
    public static final ModConfigSpec.BooleanValue BREATHING;
    public static final ModConfigSpec.BooleanValue BLEEDING;
    public static final ModConfigSpec.BooleanValue ZOMBIES;

    static {
        ModConfigSpec.Builder builder = new ModConfigSpec.Builder();
        builder.push("hurt_feel");
        INTENSITY = builder.comment("Overall strength of every damage and tension effect. 0 turns them all off.")
                .defineInRange("intensity", 1.0, 0.0, 2.0);
        CAMERA = builder.comment("Camera kick when hit, shake from explosions and near misses, sway at low health.")
                .define("camera_shake", true);
        BLOOD = builder.comment("Blood splatter and claw marks on the screen when hit.")
                .define("screen_blood", true);
        DIRECTION = builder.comment("Red marker around the crosshair pointing at whatever hit you.")
                .define("damage_direction", true);
        NEAR_MISS = builder.comment("Bullet whiz, darkened edges and shake when bullets pass close by.")
                .define("near_miss", true);
        EXPLOSIONS = builder.comment("Ear ringing, muffled sound, flash and shake from nearby explosions.")
                .define("explosions", true);
        LOW_HEALTH = builder.comment("Heartbeat, red pulsing edges and tunnel vision when health is low.")
                .define("low_health", true);
        LOW_HEALTH_AT = builder.comment("Health share (of max health) where the low health effects start.")
                .defineInRange("low_health_threshold", 0.35, 0.1, 0.6);
        BREATHING = builder.comment("Heavy breathing when badly hurt.")
                .define("breathing", true);
        BLEEDING = builder.comment("Red pulse at the screen edges while bleeding.")
                .define("bleeding_pulse", true);
        builder.pop();
        builder.push("zombies");
        ZOMBIES = builder.comment("Plain zombies and husks bend at the knees and elbows and move like the special ones. A resource pack that "
                + "brings its own zombie always goes first.").define("moving_bodies", true);
        builder.pop();
        SPEC = builder.build();
    }

    private FeelConfig() {
    }

    public static float intensity() {
        return SPEC.isLoaded() ? INTENSITY.get().floatValue() : 1.0F;
    }

    public static boolean on(ModConfigSpec.BooleanValue value) {
        return !SPEC.isLoaded() || value.get();
    }

    public static float lowHealthAt() {
        return SPEC.isLoaded() ? LOW_HEALTH_AT.get().floatValue() : 0.35F;
    }
}
