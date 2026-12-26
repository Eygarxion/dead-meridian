package com.eygarxion.deadmeridian.client;

import com.eygarxion.deadmeridian.entity.Motorcycle;
import com.eygarxion.deadmeridian.registry.ModSounds;
import net.minecraft.client.Minecraft;
import net.minecraft.client.resources.sounds.AbstractTickableSoundInstance;
import net.minecraft.client.resources.sounds.SoundInstance;
import net.minecraft.sounds.SoundSource;

import java.util.Map;
import java.util.WeakHashMap;

public final class MotorcycleSound extends AbstractTickableSoundInstance {
    private static final Map<Motorcycle, MotorcycleSound> PLAYING = new WeakHashMap<>();

    private final Motorcycle bike;

    private MotorcycleSound(Motorcycle bike) {
        super(ModSounds.MOTORCYCLE_ENGINE.get(), SoundSource.NEUTRAL, SoundInstance.createUnseededRandom());
        this.bike = bike;
        this.looping = true;
        this.delay = 0;
        this.volume = 0.01F;
        this.x = bike.getX();
        this.y = bike.getY();
        this.z = bike.getZ();
    }

    public static void track(Motorcycle bike) {
        MotorcycleSound playing = PLAYING.get(bike);
        if (bike.rev > 0.02F && (playing == null || playing.isStopped())) {
            MotorcycleSound sound = new MotorcycleSound(bike);
            PLAYING.put(bike, sound);
            Minecraft.getInstance().getSoundManager().play(sound);
        }
    }

    @Override
    public boolean canStartSilent() {
        return true;
    }

    @Override
    public void tick() {
        if (bike.isRemoved() || bike.rev < 0.01F) {
            stop();
            return;
        }
        x = bike.getX();
        y = bike.getY() + 0.6;
        z = bike.getZ();
        volume = 0.45F + 0.55F * bike.rev;
        pitch = 0.7F + 0.75F * bike.rev;
    }
}
