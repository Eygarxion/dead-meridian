package com.eygarxion.deadmeridian.world.town;

import com.mojang.serialization.Codec;
import net.minecraft.util.StringRepresentable;
import net.minecraft.world.level.biome.Biome;

import java.util.Locale;

public enum Climate implements StringRepresentable {
    COLD,
    ARID,
    TEMPERATE;

    public static final Codec<Climate> CODEC = StringRepresentable.fromEnum(Climate::values);
    private static final float SNOW = 0.15F;
    private static final float HEAT = 0.9F;

    public static Climate of(Biome biome) {
        if (biome.getBaseTemperature() < SNOW) {
            return COLD;
        }
        return !biome.hasPrecipitation() && biome.getBaseTemperature() >= HEAT ? ARID : TEMPERATE;
    }

    @Override
    public String getSerializedName() {
        return name().toLowerCase(Locale.ROOT);
    }
}
