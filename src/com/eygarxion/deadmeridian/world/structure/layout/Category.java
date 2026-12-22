package com.eygarxion.deadmeridian.world.structure.layout;

import java.util.Locale;


public enum Category {
    MICRO(0, 1.0, 0.25, 0),
    SMALL(1, 1.0, 1.0, 400),
    MEDIUM(2, 0.7, 2.0, 700),
    LARGE(3, 0.55, 4.0, 1400),
    SAFE_ZONE(4, 0.9, 3.0, 2400),
    SETTLEMENT(5, 1.0, 0.0, 0),
    BOSS(6, 0.85, 6.0, 2000),
    STORY(7, 1.0, 0.0, 0);

    public final int priority;
    public final double density;
    public final double cost;
    public final int familySpacing;

    Category(int priority, double density, double cost, int familySpacing) {
        this.priority = priority;
        this.density = density;
        this.cost = cost;
        this.familySpacing = familySpacing;
    }

    public String key() {
        return name().toLowerCase(Locale.ROOT);
    }

    public static Category byKey(String key) {
        return valueOf(key.trim().toUpperCase(Locale.ROOT));
    }
}
