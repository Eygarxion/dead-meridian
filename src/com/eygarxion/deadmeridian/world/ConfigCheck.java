package com.eygarxion.deadmeridian.world;

import com.eygarxion.deadmeridian.world.population.PopulationConfig;
import com.mojang.logging.LogUtils;
import net.neoforged.bus.api.SubscribeEvent;
import net.neoforged.fml.event.config.ModConfigEvent;
import org.slf4j.Logger;

public final class ConfigCheck {
    private static final Logger LOGGER = LogUtils.getLogger();

    private ConfigCheck() {
    }

    @SubscribeEvent
    public static void onLoad(ModConfigEvent.Loading event) {
        check(event);
    }

    @SubscribeEvent
    public static void onReload(ModConfigEvent.Reloading event) {
        check(event);
    }

    private static void check(ModConfigEvent event) {
        if (event.getConfig().getSpec() == StatusConfig.SPEC) {
            int min = StatusConfig.BLEED_MIN.get();
            int max = StatusConfig.BLEED_MAX.get();
            if (min > max) {
                LOGGER.warn("Dead Meridian: bleed_min_seconds ({}) is above bleed_max_seconds ({}) in {}, using {}-{}", min, max,
                        event.getConfig().getFileName(), max, min);
            }
        }
        if (event.getConfig().getSpec() == PopulationConfig.SPEC) {
            double start = PopulationConfig.START_DENSITY.get();
            double max = PopulationConfig.MAX_DENSITY.get();
            if (start > max) {
                LOGGER.warn("Dead Meridian: start_density ({}) is above max_density ({}) in {}; density will fall over time instead of rising",
                        start, max, event.getConfig().getFileName());
            }
        }
    }

    public static int bleedMin() {
        return Math.min(StatusConfig.BLEED_MIN.get(), StatusConfig.BLEED_MAX.get());
    }

    public static int bleedMax() {
        return Math.max(StatusConfig.BLEED_MIN.get(), StatusConfig.BLEED_MAX.get());
    }
}
