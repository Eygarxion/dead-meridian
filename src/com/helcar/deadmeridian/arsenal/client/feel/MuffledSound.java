package com.helcar.deadmeridian.arsenal.client.feel;

import net.minecraft.client.resources.sounds.Sound;
import net.minecraft.client.resources.sounds.SoundInstance;
import net.minecraft.client.sounds.AudioStream;
import net.minecraft.client.sounds.SoundBufferLibrary;
import net.minecraft.client.sounds.SoundManager;
import net.minecraft.client.sounds.WeighedSoundEvents;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.sounds.SoundSource;
import java.util.concurrent.CompletableFuture;


final class MuffledSound implements SoundInstance {
    private final SoundInstance inner;
    private final float volume;
    private final float pitch;

    MuffledSound(SoundInstance inner, float volume, float pitch) {
        this.inner = inner;
        this.volume = volume;
        this.pitch = pitch;
    }

    @Override
    public ResourceLocation getLocation() {
        return inner.getLocation();
    }

    @Override
    public WeighedSoundEvents resolve(SoundManager manager) {
        return inner.resolve(manager);
    }

    @Override
    public Sound getSound() {
        return inner.getSound();
    }

    @Override
    public SoundSource getSource() {
        return inner.getSource();
    }

    @Override
    public boolean isLooping() {
        return inner.isLooping();
    }

    @Override
    public boolean isRelative() {
        return inner.isRelative();
    }

    @Override
    public int getDelay() {
        return inner.getDelay();
    }

    @Override
    public float getVolume() {
        return inner.getVolume() * volume;
    }

    @Override
    public float getPitch() {
        return inner.getPitch() * pitch;
    }

    @Override
    public double getX() {
        return inner.getX();
    }

    @Override
    public double getY() {
        return inner.getY();
    }

    @Override
    public double getZ() {
        return inner.getZ();
    }

    @Override
    public Attenuation getAttenuation() {
        return inner.getAttenuation();
    }

    @Override
    public boolean canStartSilent() {
        return inner.canStartSilent();
    }

    @Override
    public boolean canPlaySound() {
        return inner.canPlaySound();
    }

    @Override
    public CompletableFuture<AudioStream> getStream(SoundBufferLibrary library, Sound sound, boolean looping) {
        return inner.getStream(library, sound, looping);
    }
}
