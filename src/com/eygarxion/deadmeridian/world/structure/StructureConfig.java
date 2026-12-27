package com.eygarxion.deadmeridian.world.structure;

import com.eygarxion.deadmeridian.world.city.CityPlans;
import com.eygarxion.deadmeridian.world.structure.layout.Category;
import com.eygarxion.deadmeridian.world.structure.layout.LayoutSettings;
import com.mojang.logging.LogUtils;
import net.neoforged.fml.event.config.ModConfigEvent;
import net.neoforged.neoforge.common.ModConfigSpec;
import org.slf4j.Logger;

import java.util.ArrayList;
import java.util.EnumMap;
import java.util.List;
import java.util.Map;

public final class StructureConfig {
    public static final ModConfigSpec SPEC;
    private static final Logger LOGGER = LogUtils.getLogger();
    private static final ModConfigSpec.DoubleValue DENSITY;
    private static final ModConfigSpec.IntValue PADDING;
    private static final Map<Category, ModConfigSpec.DoubleValue> CATEGORY_DENSITY = new EnumMap<>(Category.class);
    private static final Map<Category, ModConfigSpec.DoubleValue> CATEGORY_COST = new EnumMap<>(Category.class);
    private static final Map<Category, ModConfigSpec.IntValue> CATEGORY_SPACING = new EnumMap<>(Category.class);
    private static final ModConfigSpec.ConfigValue<List<? extends String>> FAMILY_WEIGHTS;
    private static final ModConfigSpec.ConfigValue<List<? extends String>> FAMILY_SPACING;
    private static final ModConfigSpec.DoubleValue FAMILY_SPACING_SCALE;
    private static final ModConfigSpec.IntValue REGION_SCALE;
    private static final ModConfigSpec.DoubleValue[] REGION_MULTIPLIERS = new ModConfigSpec.DoubleValue[4];
    private static final ModConfigSpec.IntValue BUDGET_RADIUS;
    private static final ModConfigSpec.DoubleValue BUDGET_LIMIT;
    private static final ModConfigSpec.DoubleValue MICRO_BUDGET;
    private static final ModConfigSpec.ConfigValue<List<? extends String>> PROXIMITY;
    private static final ModConfigSpec.DoubleValue CITY_DENSITY;

    private static volatile LayoutSettings current = LayoutSettings.defaults();

    static {
        LayoutSettings d = LayoutSettings.defaults();
        ModConfigSpec.Builder b = new ModConfigSpec.Builder();
        b.comment("Structure distribution for Dead Meridian.",
                "Changes only affect chunks generated afterwards;",
                "changing them in an existing world can leave visible seams between old and new terrain.").push("structures");
        DENSITY = b.comment("Global multiplier for how many structure candidates are accepted.").defineInRange("density", d.density(), 0.0, 4.0);
        PADDING = b.comment("Extra blocks kept free around every structure footprint (terrain blending, decorations).")
                .defineInRange("padding", d.padding(), 0, 64);
        b.push("categories");
        for (Category category : Category.values()) {
            if (category == Category.STORY || category == Category.SETTLEMENT) {
                continue;
            }
            b.push(category.key());
            CATEGORY_DENSITY.put(category,
                    b.comment("Chance multiplier for this category.").defineInRange("density", d.densityOf(category), 0.0, 4.0));
            CATEGORY_COST.put(category,
                    b.comment("Default density budget cost of one structure of this category.").defineInRange("cost", category.cost, 0.0, 100.0));
            CATEGORY_SPACING.put(category, b.comment("Default minimum distance in blocks between two structures of the same family.")
                    .defineInRange("family_spacing", category.familySpacing, 0, 20000));
            b.pop();
        }
        b.pop();
        b.push("families");
        FAMILY_WEIGHTS = b.comment("Weight multipliers per family, e.g. \"house=0.5\".")
                .defineListAllowEmpty("weights", List.of(), () -> "", o -> o instanceof String);
        FAMILY_SPACING = b.comment("Minimum same-family distance overrides in blocks, e.g. \"gas_station=900\".")
                .defineListAllowEmpty("spacing", List.of(), () -> "", o -> o instanceof String);
        FAMILY_SPACING_SCALE = b.comment("Multiplier applied to every same-family distance.")
                .defineInRange("spacing_scale", d.familySpacingScale(), 0.0, 10.0);
        b.pop();
        b.push("regions");
        REGION_SCALE = b.comment("Approximate size in blocks of wilderness, rural, normal and dense regions.")
                .defineInRange("scale", d.regionScale(), 128, 20000);
        String[] names = {"wilderness", "rural", "normal", "dense"};
        for (int i = 0; i < 4; i++) {
            REGION_MULTIPLIERS[i] = b.comment("Density and budget multiplier in " + names[i] + " regions (blended smoothly between regions).")
                    .defineInRange(names[i], d.regionMultipliers()[i], 0.0, 4.0);
        }
        b.pop();
        b.push("budget");
        BUDGET_RADIUS = b.comment("Radius in blocks in which structure costs are summed.").defineInRange("radius", d.budgetRadius(), 64, 4096);
        BUDGET_LIMIT = b.comment("Total cost allowed inside the radius (multiplied by the region multiplier).")
                .defineInRange("limit", d.budgetLimit(), 0.0, 1000.0);
        MICRO_BUDGET = b.comment("Separate budget for micro sites (crash sites, camps); large structures do not use it up.")
                .defineInRange("micro_limit", d.microBudget(), 0.0, 1000.0);
        b.pop();
        b.push("proximity");
        PROXIMITY = b.comment("Minimum free gap in blocks between the edges of two categories, \"categoryA:categoryB=blocks\".",
                        "Categories: micro, town, small, medium, large, safe_zone, boss, story.")
                .defineListAllowEmpty("rules", LayoutSettings.DEFAULT_PROXIMITY, () -> "", o -> o instanceof String);
        b.pop();
        b.push("cities");
        CITY_DENSITY = b.comment("Chance that a possible city site becomes a city.").defineInRange("density", d.cityDensity(), 0.0, 1.0);
        b.pop();
        b.pop();
        SPEC = b.build();
    }

    private StructureConfig() {
    }

    public static LayoutSettings settings() {
        return current;
    }

    public static void onLoad(ModConfigEvent event) {
        if (event.getConfig().getSpec() != SPEC) {
            return;
        }
        List<String> warnings = new ArrayList<>();
        Map<Category, Double> density = new EnumMap<>(Category.class);
        Map<Category, Double> cost = new EnumMap<>(Category.class);
        Map<Category, Integer> spacing = new EnumMap<>(Category.class);
        LayoutSettings d = LayoutSettings.defaults();
        for (Category category : Category.values()) {
            density.put(category, CATEGORY_DENSITY.containsKey(category) ? CATEGORY_DENSITY.get(category).get() : d.densityOf(category));
            cost.put(category, CATEGORY_COST.containsKey(category) ? CATEGORY_COST.get(category).get() : category.cost);
            spacing.put(category, CATEGORY_SPACING.containsKey(category) ? CATEGORY_SPACING.get(category).get() : category.familySpacing);
        }
        double[] regions = new double[4];
        for (int i = 0; i < 4; i++) {
            regions[i] = REGION_MULTIPLIERS[i].get();
        }
        if (regions[0] > regions[3]) {
            warnings.add("Wilderness multiplier is higher than dense: regions will feel inverted");
        }
        current = new LayoutSettings(DENSITY.get(), density, cost, spacing,
                LayoutSettings.parseDoubles(FAMILY_WEIGHTS.get(), warnings, "family weight"),
                LayoutSettings.parseInts(FAMILY_SPACING.get(), warnings, "family spacing"), FAMILY_SPACING_SCALE.get(), PADDING.get(), d.slack(),
                REGION_SCALE.get(), regions, BUDGET_RADIUS.get(), BUDGET_LIMIT.get(), MICRO_BUDGET.get(),
                LayoutSettings.parseProximity(PROXIMITY.get(), warnings), CITY_DENSITY.get());
        warnings.forEach(w -> LOGGER.warn("[structures] {}", w));
        Distribution.invalidate();
        CityPlans.invalidate();
    }
}
