package com.eygarxion.deadmeridian.world.structure.layout;

import java.util.Locale;


public enum Region {
    WILDERNESS, RURAL, NORMAL, DENSE;

    public String key() {
        return name().toLowerCase(Locale.ROOT);
    }

    public static Region byKey(String key) {
        return valueOf(key.trim().toUpperCase(Locale.ROOT));
    }
}
