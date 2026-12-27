package com.eygarxion.deadmeridian.world.town;

import com.mojang.serialization.Codec;
import com.mojang.serialization.codecs.RecordCodecBuilder;
import net.minecraft.core.HolderSet;
import net.minecraft.core.RegistryCodecs;
import net.minecraft.core.registries.Registries;
import net.minecraft.world.level.biome.Biome;

import java.util.List;
import java.util.Map;
import java.util.Set;
import java.util.SplittableRandom;

public record TownTheme(String name, int weight, HolderSet<Biome> biomes, List<Building> hearts, List<Building> blocks, List<Building> halves,
                        List<Building> quarters, int blockShare, int halfShare) {
    public static final Codec<TownTheme> CODEC = RecordCodecBuilder.create(instance -> instance.group(
            Codec.STRING.fieldOf("name").forGetter(TownTheme::name),
            Codec.intRange(1, 1000).optionalFieldOf("weight", 1).forGetter(TownTheme::weight),
            RegistryCodecs.homogeneousList(Registries.BIOME).fieldOf("biomes").forGetter(TownTheme::biomes),
            Building.CODEC.listOf(1, 64).fieldOf("hearts").forGetter(TownTheme::hearts),
            Building.CODEC.listOf(1, 64).fieldOf("blocks").forGetter(TownTheme::blocks),
            Building.CODEC.listOf().optionalFieldOf("halves", List.of()).forGetter(TownTheme::halves),
            Building.CODEC.listOf().optionalFieldOf("quarters", List.of()).forGetter(TownTheme::quarters),
            Codec.intRange(0, 100).optionalFieldOf("block_share", 70).forGetter(TownTheme::blockShare),
            Codec.intRange(0, 100).optionalFieldOf("half_share", 25).forGetter(TownTheme::halfShare)
    ).apply(instance, TownTheme::new));

    public record Building(String id, int weight, int max, int depth) {
        public static final Codec<Building> CODEC = RecordCodecBuilder.create(instance -> instance.group(
                Codec.STRING.fieldOf("id").forGetter(Building::id),
                Codec.intRange(1, 1000).optionalFieldOf("weight", 1).forGetter(Building::weight),
                Codec.intRange(1, 64).optionalFieldOf("max", 1).forGetter(Building::max),
                Codec.intRange(0, 32).optionalFieldOf("depth", 0).forGetter(Building::depth)
        ).apply(instance, Building::new));
    }

    public static Building pick(List<Building> from, SplittableRandom rng, Map<String, Integer> used, Set<String> near) {
        for (int pass = 0; pass < 3; pass++) {
            int total = 0;
            for (Building building : from) {
                total += open(building, used, near, pass) ? building.weight() : 0;
            }
            if (total == 0) {
                continue;
            }
            int roll = rng.nextInt(total);
            for (Building building : from) {
                if (open(building, used, near, pass)) {
                    roll -= building.weight();
                    if (roll < 0) {
                        used.merge(building.id(), 1, Integer::sum);
                        return building;
                    }
                }
            }
        }
        return from.get(0);
    }

    private static boolean open(Building building, Map<String, Integer> used, Set<String> near, int pass) {
        return pass == 2 || (pass == 1 || !near.contains(building.id())) && used.getOrDefault(building.id(), 0) < building.max() + pass;
    }
}
