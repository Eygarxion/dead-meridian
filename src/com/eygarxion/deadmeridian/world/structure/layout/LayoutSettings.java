package com.eygarxion.deadmeridian.world.structure.layout;

import java.util.ArrayList;
import java.util.EnumMap;
import java.util.HashMap;
import java.util.List;
import java.util.Map;


public record LayoutSettings(double density, Map<Category, Double> categoryDensity, Map<Category, Double> categoryCost,
                             Map<Category, Integer> categorySpacing, Map<String, Double> familyWeights, Map<String, Integer> familySpacing,
                             double familySpacingScale, int padding, int slack, int regionScale, double[] regionMultipliers,
                             int budgetRadius, double budgetLimit, double microBudget, Map<String, Integer> proximity, double cityDensity) {
    public static final List<String> DEFAULT_PROXIMITY = List.of(
            "large:large=192", "large:boss=256", "boss:boss=384", "large:safe_zone=128", "boss:safe_zone=256",
            "medium:large=48", "medium:medium=48", "medium:boss=96", "story:large=96", "story:boss=128", "story:medium=64",
            "story:safe_zone=128", "story:small=32", "safe_zone:safe_zone=512");

    public static LayoutSettings defaults() {
        Map<Category, Double> density = new EnumMap<>(Category.class);
        Map<Category, Double> cost = new EnumMap<>(Category.class);
        Map<Category, Integer> spacing = new EnumMap<>(Category.class);
        for (Category category : Category.values()) {
            density.put(category, category.density);
            cost.put(category, category.cost);
            spacing.put(category, category.familySpacing);
        }
        return new LayoutSettings(1.0, density, cost, spacing, Map.of(), Map.of(), 1.0, 10, 40, 1400,
                new double[]{0.3, 0.7, 1.0, 1.35}, 512, 12.0, 6.0, parseProximity(DEFAULT_PROXIMITY, new ArrayList<>()), 1.0);
    }

    public double densityOf(Category category) {
        return categoryDensity.getOrDefault(category, category.density);
    }

    public double costOf(Profile profile) {
        return profile.cost() >= 0 ? profile.cost() : categoryCost.getOrDefault(profile.category(), profile.category().cost);
    }

    public double weightOf(String family) {
        return familyWeights.getOrDefault(family, 1.0);
    }

    public int spacingOf(Profile profile) {
        Integer override = familySpacing.get(profile.family());
        int base = override != null ? override : profile.familySpacing() >= 0 ? profile.familySpacing()
                : categorySpacing.getOrDefault(profile.category(), profile.category().familySpacing);
        return (int) Math.round(base * familySpacingScale);
    }

    public int gap(Category a, Category b) {
        Integer value = proximity.get(pairKey(a, b));
        return value == null ? 0 : value;
    }

    public int maxGap(Category a) {
        int max = 0;
        for (Category b : Category.values()) {
            max = Math.max(max, gap(a, b));
        }
        return max;
    }

    public static String pairKey(Category a, Category b) {
        return a.ordinal() <= b.ordinal() ? a.key() + ":" + b.key() : b.key() + ":" + a.key();
    }

    public static Map<String, Integer> parseProximity(List<? extends String> lines, List<String> warnings) {
        Map<String, Integer> out = new HashMap<>();
        for (String line : lines) {
            try {
                String[] kv = line.split("=");
                String[] pair = kv[0].split(":");
                int value = Integer.parseInt(kv[1].trim());
                if (value < 0) {
                    warnings.add("Negative proximity gap ignored: " + line);
                    continue;
                }
                out.put(pairKey(Category.byKey(pair[0]), Category.byKey(pair[1])), value);
            } catch (RuntimeException e) {
                warnings.add("Unreadable proximity rule ignored: " + line);
            }
        }
        return out;
    }

    public static Map<String, Double> parseDoubles(List<? extends String> lines, List<String> warnings, String what) {
        Map<String, Double> out = new HashMap<>();
        for (String line : lines) {
            try {
                String[] kv = line.split("=");
                double value = Double.parseDouble(kv[1].trim());
                if (value < 0) {
                    warnings.add("Negative " + what + " ignored: " + line);
                    continue;
                }
                out.put(kv[0].trim(), value);
            } catch (RuntimeException e) {
                warnings.add("Unreadable " + what + " ignored: " + line);
            }
        }
        return out;
    }

    public static Map<String, Integer> parseInts(List<? extends String> lines, List<String> warnings, String what) {
        Map<String, Integer> out = new HashMap<>();
        parseDoubles(lines, warnings, what).forEach((key, value) -> out.put(key, (int) Math.round(value)));
        return out;
    }

    public List<String> validate(List<Layer> layers) {
        List<String> warnings = new ArrayList<>();
        if (density <= 0) {
            warnings.add("structures.density is 0: no distributed structures will generate");
        }
        for (Category category : Category.values()) {
            if (category != Category.STORY && category != Category.SETTLEMENT && densityOf(category) <= 0) {
                warnings.add("Category " + category.key() + " density is 0: it will never generate");
            }
        }
        for (Layer layer : layers) {
            if (layer.separation() >= layer.spacing()) {
                warnings.add("Structure set " + layer.id() + " has separation >= spacing");
            }
            for (Layer.Entry entry : layer.entries()) {
                Profile profile = entry.profile();
                double cost = costOf(profile);
                boolean micro = profile.category() == Category.MICRO;
                if (!profile.exempt("budget") && cost > (micro ? microBudget : budgetLimit) * regionMultipliers[3]) {
                    warnings.add("Structure " + entry.id() + " costs " + cost + ", more than the densest region budget: it can never generate");
                }
                if (2 * (profile.extent() + slack + padding) > layer.spacing() * 16 * 3) {
                    warnings.add("Structure " + entry.id() + " is wide compared to its set spacing; expect many overlap rejections");
                }
            }
        }
        for (String family : familyWeights.keySet()) {
            if (layers.stream().flatMap(l -> l.entries().stream()).noneMatch(e -> e.profile().family().equals(family))) {
                warnings.add("Family weight for unknown family " + family);
            }
        }
        for (String family : familySpacing.keySet()) {
            if (layers.stream().flatMap(l -> l.entries().stream()).noneMatch(e -> e.profile().family().equals(family))) {
                warnings.add("Family spacing for unknown family " + family);
            }
        }
        return warnings;
    }
}
