package com.eygarxion.deadmeridian.world.structure.layout;

import java.util.List;


public record Profile(String family, Category category, String rarity, int extent, int surface, double cost, int familySpacing, String terrain,
                      List<Region> regions, String loot, int radiation, boolean story, String boss, int variants, List<String> exempt) {
    public static final List<String> TERRAINS = List.of("flat", "normal", "rolling", "any");
    public static final List<String> RULES = List.of("family", "proximity", "budget", "region");

    public int surfaceExtent() {
        return surface > 0 ? surface : extent;
    }

    public int ringTolerance() {
        return switch (terrain) {
            case "flat" -> 4;
            case "rolling" -> 8;
            case "any" -> 12;
            default -> 6;
        };
    }

    public boolean exempt(String rule) {
        return exempt.contains(rule);
    }

    public boolean allows(Region region) {
        return regions.isEmpty() || regions.contains(region);
    }
}
