package com.eygarxion.deadmeridian.world;

import net.neoforged.neoforge.common.ModConfigSpec;

import java.util.EnumMap;
import java.util.Map;

public final class NoiseConfig {
    public static final ModConfigSpec SPEC;
    public static final ModConfigSpec.DoubleValue GUNSHOT;
    public static final ModConfigSpec.DoubleValue SUPPRESSED;
    public static final ModConfigSpec.DoubleValue VOICE;
    public static final ModConfigSpec.DoubleValue WHISPER;
    public static final ModConfigSpec.DoubleValue EXPLOSION;
    public static final ModConfigSpec.DoubleValue SCREAMER;
    public static final ModConfigSpec.DoubleValue SPRINT;
    public static final ModConfigSpec.DoubleValue BLOCK_BREAK;
    public static final ModConfigSpec.DoubleValue BLOCK_PLACE;
    public static final ModConfigSpec.DoubleValue MELEE;
    public static final ModConfigSpec.IntValue PLAYER_COOLDOWN;
    public static final Map<NoiseKind, ModConfigSpec.IntValue> LEVELS = new EnumMap<>(NoiseKind.class);
    public static final ModConfigSpec.IntValue GIVES_AWAY;
    public static final ModConfigSpec.IntValue EXPOSED_SECONDS;
    public static final ModConfigSpec.DoubleValue CAMOUFLAGE_SIGHT;
    public static final ModConfigSpec.IntValue BLOOD_LIFETIME;
    public static final ModConfigSpec.IntValue BLOOD_DROPS;

    static {
        ModConfigSpec.Builder b = new ModConfigSpec.Builder();
        b.comment("Noise radii in blocks. Zombies within the radius investigate; very close ones target the player.",
                "Weather multipliers (rain_noise, storm_noise) live in deadmeridian-progression.toml. 0 turns a source off.").push("noise");
        GUNSHOT = b.comment("TaCZ gunshot without a suppressor (high).").defineInRange("gunshot", 72.0, 0.0, 256.0);
        SUPPRESSED = b.comment("TaCZ gunshot with a suppressor (reduced, never fully silent).").defineInRange("suppressed", 6.0, 0.0, 256.0);
        VOICE = b.comment("Simple Voice Chat talking.").defineInRange("voice", 18.0, 0.0, 256.0);
        WHISPER = b.comment("Simple Voice Chat whispering.").defineInRange("whisper", 7.0, 0.0, 256.0);
        EXPLOSION = b.comment("Explosions (very high).").defineInRange("explosion", 48.0, 0.0, 256.0);
        SCREAMER = b.comment("Screamer scream (very high). Its horde call is separate and has its own cooldown.")
                .defineInRange("screamer", 40.0, 0.0, 256.0);
        SPRINT = b.comment("Player sprinting on the ground (medium). Sneaking and walking make no noise for ordinary zombies; the Blind zombie "
                + "hears steps itself.").defineInRange("sprint", 6.0, 0.0, 256.0);
        BLOCK_BREAK = b.comment("Player breaking a block (medium).").defineInRange("block_break", 8.0, 0.0, 256.0);
        BLOCK_PLACE = b.comment("Player placing a block (low).").defineInRange("block_place", 4.0, 0.0, 256.0);
        MELEE = b.comment("Player melee hit (medium).").defineInRange("melee", 8.0, 0.0, 256.0);
        PLAYER_COOLDOWN = b.comment("Ticks between two noises of the same kind from one player (stops one action counting twice).")
                .defineInRange("player_cooldown_ticks", 10, 1, 200);
        b.pop();
        b.comment("How loud every noise is, from 1 (quiet) to 5 (deafening). Only the zombie camouflage reads these numbers.").push("levels");
        for (NoiseKind kind : NoiseKind.values()) {
            LEVELS.put(kind, b.comment(kind.about()).defineInRange(kind.key(), kind.base(), 1, 5));
        }
        b.pop().push("hiding");
        GIVES_AWAY = b.comment("Noises of this level and above break the zombie camouflage.").defineInRange("gives_away_level", 3, 1, 6);
        EXPOSED_SECONDS = b.comment("Seconds the zombie camouflage stays broken after a loud noise or an attack on a zombie.")
                .defineInRange("exposed_seconds", 30, 1, 600);
        CAMOUFLAGE_SIGHT = b.comment("Share of their normal range from which zombies see somebody in the full camouflage set. Hearing is not touched.")
                .defineInRange("camouflage_sight", 0.55, 0.05, 1.0);
        b.pop().push("blood");
        BLOOD_LIFETIME = b.comment("Ticks a blood drop stays followable.").defineInRange("lifetime_ticks", 2400, 20, 72000);
        BLOOD_DROPS = b.comment("Most blood drops kept per player.").defineInRange("max_drops", 48, 1, 1000);
        b.pop();
        SPEC = b.build();
    }

    private NoiseConfig() {
    }
}
