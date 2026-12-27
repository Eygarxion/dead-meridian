package com.eygarxion.deadmeridian.world.structure.layout;

import java.util.Locale;

public enum Category {
    MICRO(0, 1.0, 0.25, 0),
    TOWN(1, 1.0, 0.0, 900),
    SMALL(2, 1.0, 1.0, 400),
    MEDIUM(3, 0.7, 2.0, 700),
    LARGE(4, 0.55, 4.0, 1400),
    SAFE_ZONE(5, 0.9, 3.0, 2400),
    SETTLEMENT(6, 1.0, 0.0, 0),
    BOSS(7, 0.85, 6.0, 2000),
    STORY(8, 1.0, 0.0, 0);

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
