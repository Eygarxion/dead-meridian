package com.eygarxion.deadmeridian.world;

import net.minecraft.network.chat.Component;
import net.minecraft.network.chat.MutableComponent;

import java.util.Locale;

public enum NoiseKind {
    STEP(1, "Walking. Only the Blind zombie hears it."),
    WHISPER(1, "Simple Voice Chat whispering."),
    BLOCK_PLACE(1, "Placing a block."),
    SPRINT(2, "Sprinting."),
    JUMP(2, "Jumping. Only the Blind zombie hears it."),
    BLOCK_BREAK(2, "Breaking a block."),
    MELEE(2, "Swinging a melee weapon at something."),
    SUPPRESSED(2, "TaCZ gunshot with a suppressor."),
    VOICE(3, "Simple Voice Chat talking."),
    GENERATOR(3, "A running generator."),
    PIPE_BOMB(3, "The beeping of a pipe bomb."),
    MOTORCYCLE(4, "Riding the motorcycle."),
    SCREAM(4, "The scream of a Screamer."),
    GUNSHOT(5, "TaCZ gunshot without a suppressor."),
    TURRET(5, "Heavy machine gun or anti-aircraft gun."),
    EXPLOSION(5, "Explosions.");

    private final int base;
    private final String about;

    NoiseKind(int base, String about) {
        this.base = base;
        this.about = about;
    }

    public int base() {
        return base;
    }

    public String about() {
        return about;
    }

    public String key() {
        return name().toLowerCase(Locale.ROOT);
    }

    public int level() {
        return NoiseConfig.LEVELS.get(this).get();
    }

    public boolean loud() {
        return level() >= NoiseConfig.GIVES_AWAY.get();
    }

    public MutableComponent label() {
        return Component.translatable("noise.deadmeridian." + key());
    }
}
