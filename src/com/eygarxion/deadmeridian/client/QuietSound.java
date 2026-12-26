package com.eygarxion.deadmeridian.client;

import net.minecraft.client.resources.sounds.SoundInstance;

final class QuietSound extends HeardSound {
    private final float factor;

    QuietSound(SoundInstance inner, float factor) {
        super(inner);
        this.factor = factor;
    }

    @Override
    public float getVolume() {
        return Math.min(inner.getVolume(), 1.0F) * factor;
    }
}
