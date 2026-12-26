package com.eygarxion.deadmeridian.world;

import com.mojang.logging.LogUtils;
import net.neoforged.neoforge.common.ModConfigSpec;
import org.slf4j.Logger;

import java.util.Locale;

public final class GameProfile {
    public static final ModConfigSpec SPEC;
    public static final ModConfigSpec.ConfigValue<String> PROFILE;
    public static final ModConfigSpec.DoubleValue ZOMBIE_HEALTH;
    public static final ModConfigSpec.DoubleValue ZOMBIE_DAMAGE;
    public static final ModConfigSpec.DoubleValue DENSITY;
    public static final ModConfigSpec.DoubleValue LOOT;
    public static final ModConfigSpec.DoubleValue INFECTION;
    public static final ModConfigSpec.DoubleValue RAIDS;
    public static final ModConfigSpec.BooleanValue TACZ_NOISE;
    public static final ModConfigSpec.BooleanValue TACZ_SKILLS;
    public static final ModConfigSpec.BooleanValue TACZ_NPC_GUNS;
    public static final ModConfigSpec.BooleanValue VOICE_CHAT;
    public static final ModConfigSpec.BooleanValue FTB_TEAMS;
    private static final Logger LOGGER = LogUtils.getLogger();
    private static String warned = "";

    private enum Preset {
        EASY(0.75, 0.75, 0.75, 1.25, 0.67, 0.75),
        NORMAL(1.0, 1.0, 1.0, 1.0, 1.0, 1.0),
        HARD(1.25, 1.25, 1.25, 0.8, 1.33, 1.25);

        final double health;
        final double damage;
        final double density;
        final double loot;
        final double infection;
        final double raids;

        Preset(double health, double damage, double density, double loot, double infection, double raids) {
            this.health = health;
            this.damage = damage;
            this.density = density;
            this.loot = loot;
            this.infection = infection;
            this.raids = raids;
        }
    }

    static {
        ModConfigSpec.Builder b = new ModConfigSpec.Builder();
        b.comment("Difficulty profile: easy, normal, hard or custom. Normal is the designed experience and the default.",
                "A profile never rewrites your other config files: it multiplies on top of them. Your own values in deadmeridian-*.toml stay as "
                        + "they are.",
                "Precedence: value from the topic file x profile multiplier. With 'custom' the multipliers below are used instead of a preset.",
                "Takes effect on the next check (new mobs, next loot roll, next raid); mobs already alive keep the multiplier they got on spawn "
                        + "until reloaded.").push("profile");
        PROFILE = b.define("profile", "normal", o -> o instanceof String s && parse(s) != null);
        b.push("custom");
        ZOMBIE_HEALTH = b.comment("Zombie and boss health multiplier (custom profile only).").defineInRange("zombie_health", 1.0, 0.1, 10.0);
        ZOMBIE_DAMAGE = b.comment("Zombie and boss damage multiplier (custom profile only).").defineInRange("zombie_damage", 1.0, 0.1, 10.0);
        DENSITY = b.comment("Zombie population density multiplier (custom profile only).").defineInRange("density", 1.0, 0.1, 5.0);
        LOOT = b.comment("Structure loot keep chance multiplier (custom profile only).").defineInRange("loot", 1.0, 0.1, 5.0);
        INFECTION = b.comment("Infection chance multiplier (custom profile only).").defineInRange("infection", 1.0, 0.0, 5.0);
        RAIDS = b.comment("Raid size multiplier (custom profile only).").defineInRange("raids", 1.0, 0.1, 5.0);
        b.pop(2).comment("Optional integrations. Each one only runs when the other mod is installed; set false to switch it off even when "
                + "installed.").push("integrations");
        TACZ_NOISE = b.comment("TaCZ gunshots attract zombies (suppressors reduce it).").define("tacz_noise", true);
        TACZ_SKILLS = b.comment("Skill tree bonuses for TaCZ guns (damage, recoil, aim, mobility).").define("tacz_skills", true);
        TACZ_NPC_GUNS = b.comment("Soldiers, bandits, zombies and starter kits carry TaCZ guns.").define("tacz_npc_guns", true);
        VOICE_CHAT = b.comment("Simple Voice Chat talking attracts zombies (only the fact that you speak is used, never the audio).")
                .define("voice_chat", true);
        FTB_TEAMS = b.comment("Story progress is shared inside an FTB team. Off or not installed: nearby players form the group.")
                .define("ftb_teams", true);
        b.pop();
        SPEC = b.build();
    }

    private GameProfile() {
    }

    private static Preset parse(String name) {
        String key = name.trim().toLowerCase(Locale.ROOT);
        if (key.equals("custom")) {
            return Preset.NORMAL;
        }
        for (Preset preset : Preset.values()) {
            if (preset.name().toLowerCase(Locale.ROOT).equals(key)) {
                return preset;
            }
        }
        return null;
    }

    private static boolean custom() {
        return safe(PROFILE, "normal").trim().equalsIgnoreCase("custom");
    }

    private static Preset preset() {
        String name = safe(PROFILE, "normal");
        Preset preset = parse(name);
        if (preset == null) {
            if (!warned.equals(name)) {
                warned = name;
                LOGGER.warn("Dead Meridian: unknown profile '{}' in deadmeridian-profile.toml, using normal", name);
            }
            return Preset.NORMAL;
        }
        return preset;
    }

    private static <T> T safe(ModConfigSpec.ConfigValue<T> value, T fallback) {
        try {
            return value.get();
        } catch (IllegalStateException e) {
            return fallback;
        }
    }

    public static boolean on(ModConfigSpec.BooleanValue value) {
        return safe(value, true);
    }

    public static double zombieHealth() {
        return custom() ? safe(ZOMBIE_HEALTH, 1.0) : preset().health;
    }

    public static double zombieDamage() {
        return custom() ? safe(ZOMBIE_DAMAGE, 1.0) : preset().damage;
    }

    public static double density() {
        return custom() ? safe(DENSITY, 1.0) : preset().density;
    }

    public static double loot() {
        return custom() ? safe(LOOT, 1.0) : preset().loot;
    }

    public static double infection() {
        return custom() ? safe(INFECTION, 1.0) : preset().infection;
    }

    public static double raids() {
        return custom() ? safe(RAIDS, 1.0) : preset().raids;
    }
}
