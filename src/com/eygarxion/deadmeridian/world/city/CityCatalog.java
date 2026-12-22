package com.eygarxion.deadmeridian.world.city;

import java.util.List;
import java.util.Map;
import java.util.Set;
import java.util.SplittableRandom;
import java.util.stream.Stream;


public final class CityCatalog {
    public record Entry(String id, int weight, int max) {
    }

    public static final List<Entry> PLAZA = List.of(entry("plaza/statue_square", 1, 0));
    public static final List<Entry> CORE = List.of(
            entry("core/finance_tower", 4, 0), entry("core/media_tower", 4, 0), entry("core/insurance_tower", 3, 0), entry("core/civic_tower", 3, 0),
            entry("core/gutted_tower", 2, 2), entry("core/construction_tower", 2, 1), entry("core/collapsed_tower", 2, 1));
    public static final List<Entry> MID_FULL = List.of(
            entry("mid/brick_apartments", 4, 0), entry("mid/concrete_apartments", 3, 0), entry("mid/plaster_apartments", 3, 0), entry("mid/police_station", 2, 1),
            entry("mid/supermarket", 2, 2), entry("mid/parking_lot", 2, 0), entry("mid/park", 2, 2), entry("mid/church", 1, 1));
    public static final List<Entry> MID_HALF = List.of(
            entry("mid/shops_pharmacy", 2, 0), entry("mid/shops_market", 2, 0), entry("mid/shops_diner", 2, 0), entry("mid/shops_hardware", 2, 0),
            entry("mid/apartments_brick", 3, 0), entry("mid/apartments_concrete", 3, 0), entry("mid/burned_building", 1, 0));
    public static final List<Entry> MID_QUAD = List.of(
            entry("mid/corner_store", 3, 0), entry("mid/cafe", 2, 0), entry("mid/townhouse_brick", 3, 0), entry("mid/townhouse_stone", 2, 0),
            entry("mid/rubble_lot", 1, 0));
    public static final List<Entry> OUTER_HALF = List.of(
            entry("outer/modern_house", 3, 0), entry("outer/modern_house_dark", 2, 0), entry("outer/ranch_house", 3, 0), entry("outer/ranch_house_siding", 3, 0),
            entry("outer/empty_lot", 1, 3));
    public static final List<Entry> OUTER_FULL = List.of(entry("outer/neighborhood_park", 2, 0), entry("outer/gas_station", 1, 1));

    private CityCatalog() {
    }

    private static Entry entry(String id, int weight, int max) {
        return new Entry("city/" + id, weight, max);
    }

    public static String pick(List<Entry> list, SplittableRandom rng, Map<String, Integer> used, Set<String> avoid) {
        String choice = roll(list, rng, used, avoid);
        if (choice == null) {
            choice = roll(list, rng, used, Set.of());
        }
        if (choice == null) {
            choice = list.get(0).id();
        }
        used.merge(choice, 1, Integer::sum);
        return choice;
    }

    private static String roll(List<Entry> list, SplittableRandom rng, Map<String, Integer> used, Set<String> avoid) {
        int total = 0;
        for (Entry entry : list) {
            if (open(entry, used, avoid)) {
                total += entry.weight();
            }
        }
        if (total == 0) {
            return null;
        }
        int roll = rng.nextInt(total);
        for (Entry entry : list) {
            if (!open(entry, used, avoid)) {
                continue;
            }
            roll -= entry.weight();
            if (roll < 0) {
                return entry.id();
            }
        }
        return null;
    }

    private static boolean open(Entry entry, Map<String, Integer> used, Set<String> avoid) {
        return (entry.max() == 0 || used.getOrDefault(entry.id(), 0) < entry.max()) && !avoid.contains(entry.id());
    }

    public static List<String> all() {
        return Stream.of(PLAZA, CORE, MID_FULL, MID_HALF, MID_QUAD, OUTER_HALF, OUTER_FULL)
                .flatMap(List::stream).map(Entry::id).distinct().toList();
    }
}
