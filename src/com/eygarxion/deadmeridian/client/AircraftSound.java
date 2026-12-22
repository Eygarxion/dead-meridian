package com.eygarxion.deadmeridian.client;

import com.eygarxion.deadmeridian.entity.Aircraft;
import com.eygarxion.deadmeridian.registry.ModSounds;
import net.minecraft.client.Minecraft;
import net.minecraft.client.resources.sounds.AbstractTickableSoundInstance;
import net.minecraft.client.resources.sounds.SoundInstance;
import net.minecraft.sounds.SoundSource;
import java.util.Map;
import java.util.WeakHashMap;


public final class AircraftSound extends AbstractTickableSoundInstance {
    private static final Map<Aircraft, AircraftSound> PLAYING = new WeakHashMap<>();

    private final Aircraft aircraft;
    private float level;

    private AircraftSound(Aircraft aircraft) {
        super(aircraft.kind == Aircraft.Kind.HUEY ? ModSounds.HUEY_ROTOR.get() : ModSounds.GYROCOPTER_ROTOR.get(), SoundSource.NEUTRAL,
                SoundInstance.createUnseededRandom());
        this.aircraft = aircraft;
        this.looping = true;
        this.delay = 0;
        this.volume = 0.01F;
        this.x = aircraft.getX();
        this.y = aircraft.getY();
        this.z = aircraft.getZ();
    }

    public static void track(Aircraft aircraft) {
        float spin = aircraft.rotor - aircraft.rotorO;
        AircraftSound playing = PLAYING.get(aircraft);
        if (spin > 0.05F && (playing == null || playing.isStopped())) {
            AircraftSound sound = new AircraftSound(aircraft);
            PLAYING.put(aircraft, sound);
            Minecraft.getInstance().getSoundManager().play(sound);
        }
    }

    @Override
    public boolean canStartSilent() {
        return true;
    }

    @Override
    public void tick() {
        if (aircraft.isRemoved()) {
            stop();
            return;
        }
        float target = Math.min(1.0F, (aircraft.rotor - aircraft.rotorO) / 1.1F);
        level += (target - level) * 0.1F;
        if (level < 0.03F && target < 0.03F) {
            stop();
            return;
        }
        x = aircraft.getX();
        y = aircraft.getY() + 1.5;
        z = aircraft.getZ();
        volume = level * (aircraft.kind == Aircraft.Kind.HUEY ? 1.4F : 1.1F);
        pitch = 0.6F + level * 0.45F;
    }
}
