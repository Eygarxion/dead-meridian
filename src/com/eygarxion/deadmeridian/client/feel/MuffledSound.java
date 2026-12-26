package com.eygarxion.deadmeridian.client.feel;

import com.eygarxion.deadmeridian.client.HeardSound;
import net.minecraft.client.resources.sounds.SoundInstance;

final class MuffledSound extends HeardSound {
    private final float volume;
    private final float pitch;

    MuffledSound(SoundInstance inner, float volume, float pitch) {
        super(inner);
        this.volume = volume;
        this.pitch = pitch;
    }

    @Override
    public float getVolume() {
        return inner.getVolume() * volume;
    }

    @Override
    public float getPitch() {
        return inner.getPitch() * pitch;
    }
}
