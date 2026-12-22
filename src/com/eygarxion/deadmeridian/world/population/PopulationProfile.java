package com.eygarxion.deadmeridian.world.population;

import com.mojang.serialization.Codec;
import com.mojang.serialization.codecs.RecordCodecBuilder;


public record PopulationProfile(int min, int max, float specials, int banditsMin, int banditsMax, int cap, double respawnDays, double respawnShare,
                                double verticalBias) {
    public static final Codec<PopulationProfile> CODEC = RecordCodecBuilder.create(instance -> instance.group(
            Codec.intRange(0, 500).fieldOf("min").forGetter(PopulationProfile::min),
            Codec.intRange(0, 500).fieldOf("max").forGetter(PopulationProfile::max),
            Codec.floatRange(0, 10).optionalFieldOf("specials", 1.0F).forGetter(PopulationProfile::specials),
            Codec.intRange(0, 100).optionalFieldOf("bandits_min", 0).forGetter(PopulationProfile::banditsMin),
            Codec.intRange(0, 100).optionalFieldOf("bandits_max", 0).forGetter(PopulationProfile::banditsMax),
            Codec.intRange(0, 500).optionalFieldOf("active_cap", 0).forGetter(PopulationProfile::cap),
            Codec.doubleRange(-1, 365).optionalFieldOf("respawn_days", -1.0).forGetter(PopulationProfile::respawnDays),
            Codec.doubleRange(-1, 1).optionalFieldOf("respawn_share", -1.0).forGetter(PopulationProfile::respawnShare),
            Codec.doubleRange(-1, 8).optionalFieldOf("vertical_bias", -1.0).forGetter(PopulationProfile::verticalBias)
    ).apply(instance, PopulationProfile::new));
}
