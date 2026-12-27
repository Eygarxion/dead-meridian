package com.eygarxion.deadmeridian.world.city;

import java.util.ArrayDeque;
import java.util.ArrayList;
import java.util.BitSet;
import java.util.Collections;
import java.util.Deque;
import java.util.HashMap;
import java.util.HashSet;
import java.util.List;
import java.util.Map;
import java.util.Set;
import java.util.SplittableRandom;

public final class CityPlan {
    public static final int PITCH = 49;
    public static final int LOT = 36;
    public static final int HALF = 18;
    public static final int BAND = 13;
    public static final int REACH = 5;
    public static final int SIZE = REACH * 2 + 1;
    public static final int RISE = 12;
    public static final int DISTRICT = 10;
    public static final int DISTRICT_REACH = 2;
    public static final int BLEND = 12;
    public static final int BLEND_MAX = 28;
    public static final int CLAIM_MARGIN = 112;
    private static final int HARD_SLACK = 6;
    private static final int SAMPLE = 12;
    private static final int SPREAD = REACH * PITCH + HALF + BAND;
    private static final int CLAIM_SPAN = 26;
    private static final CityPlan INVALID = new CityPlan();
    private static final int[][] LEANING = {{0, -1}, {-1, -1}, {0, 1}, {-1, 1}, {1, 0}, {-2, 0}};

    public enum Zone { CORE, MID, OUTER }

    public enum Style { AVENUE, STREET, LANE, HIGHWAY, RAMP, TRAIL, TRACK }

    public enum SpanKind { DECK, NODE, RAMP }

    public interface Terrain {
        int top(int x, int z);

        boolean wet(int x, int z, int top);

        default void warm(int[] xs, int[] zs) {
        }
    }

    public record Rect(int x0, int z0, int x1, int z1) {
        public boolean contains(int x, int z) {
            return x >= x0 && x <= x1 && z >= z0 && z <= z1;
        }

        public double distance(int x, int z) {
            int dx = Math.max(Math.max(x0 - x, 0), x - x1);
            int dz = Math.max(Math.max(z0 - z, 0), z - z1);
            return Math.sqrt(dx * dx + dz * dz);
        }

        public Rect grow(int by) {
            return new Rect(x0 - by, z0 - by, x1 + by, z1 + by);
        }

        public boolean intersects(Rect other) {
            return x0 <= other.x1 && x1 >= other.x0 && z0 <= other.z1 && z1 >= other.z0;
        }
    }

    public record Context(long seed, int ground, int centerX, int centerZ) {
        public int deck() {
            return ground + RISE;
        }
    }

    public record Lot(Rect area, String template, int rotation, Zone zone, boolean over, int depth) {
        public Lot(Rect area, String template, int rotation, Zone zone) {
            this(area, template, rotation, zone, false, 0);
        }
    }

    public record Street(Rect area, boolean alongX, boolean node, Style style, int sides, int outward, long key, boolean bare) {
        public Street(Rect area, boolean alongX, boolean node, Style style, int sides, int outward, long key) {
            this(area, alongX, node, style, sides, outward, key, false);
        }

        public int length() {
            return alongX ? area.x1 - area.x0 + 1 : area.z1 - area.z0 + 1;
        }
    }

    public record Span(Rect area, boolean alongX, SpanKind kind, int outward, boolean collapsed, boolean sign, long key, boolean boss) {
    }

    public boolean hasOverpass() {
        return spans.stream().anyMatch(Span::boss);
    }

    public final boolean valid;
    public final long seed;
    public final int centerX;
    public final int centerZ;
    public final int originX;
    public final int originZ;
    public final int ground;
    public final List<Lot> lots;
    public final List<Street> streets;
    public final List<Span> spans;
    public final List<Rect> occupied;
    public final List<Rect> trails;
    private final Zone[] zones;
    private final Map<Long, Set<String>> chosen = new HashMap<>();
    private final BitSet claimed;

    private CityPlan() {
        valid = false;
        seed = 0;
        centerX = centerZ = originX = originZ = ground = 0;
        lots = List.of();
        streets = List.of();
        spans = List.of();
        occupied = List.of();
        trails = List.of();
        zones = new Zone[0];
        claimed = new BitSet();
    }

    private CityPlan(long seed, int centerX, int centerZ, int ground, Zone[] zones, SplittableRandom rng, Terrain terrain) {
        this.valid = true;
        this.seed = seed;
        this.centerX = centerX;
        this.centerZ = centerZ;
        this.originX = centerX - HALF;
        this.originZ = centerZ - HALF;
        this.ground = ground;
        this.zones = zones;
        this.lots = new ArrayList<>();
        this.streets = new ArrayList<>();
        this.spans = new ArrayList<>();
        this.occupied = new ArrayList<>();
        this.trails = new ArrayList<>();
        layLots(rng);
        lean();
        crown();
        layStreets(rng, terrain);
        dig();
        for (Lot lot : lots) {
            if (!lot.over() || lot.template().equals(CityCatalog.LEANING_SPAN)) {
                occupied.add(lot.area());
            }
        }
        for (Street street : streets) {
            if (street.style() == Style.TRAIL || street.style() == Style.TRACK) {
                trails.add(street.area());
            } else {
                occupied.add(street.area());
            }
        }
        this.claimed = claim();
    }

    private static boolean sample(Terrain terrain, int seaLevel, int x, int z, int[] heights, boolean[] wet, int at) {
        int top = terrain.top(x, z);
        heights[at] = top;
        wet[at] = top < seaLevel || terrain.wet(x, z, top);
        return !wet[at];
    }

    public static CityPlan invalid() {
        return INVALID;
    }

    public static CityPlan create(long seed, int centerX, int centerZ, Terrain terrain, int seaLevel, boolean lenient, boolean hard) {
        SplittableRandom rng = new SplittableRandom(mix(seed, centerX, 0, centerZ));
        int count = SPREAD * 2 / SAMPLE + 1;
        int[] heights = new int[count * count];
        boolean[] wet = new boolean[count * count];
        List<Integer> middle = new ArrayList<>();
        int inner = 0;
        int soaked = 0;
        for (int a = 0; a < count; a++) {
            for (int b = 0; b < count; b++) {
                int dx = a * SAMPLE - SPREAD;
                int dz = b * SAMPLE - SPREAD;
                if (dx * dx + dz * dz > 70 * 70) {
                    continue;
                }
                inner++;
                if (!sample(terrain, seaLevel, centerX + dx, centerZ + dz, heights, wet, a * count + b)) {
                    if (!lenient) {
                        return INVALID;
                    }
                    soaked++;
                    continue;
                }
                middle.add(heights[a * count + b]);
            }
        }
        int[] xs = new int[count * count];
        int[] zs = new int[count * count];
        for (int a = 0; a < count; a++) {
            for (int b = 0; b < count; b++) {
                xs[a * count + b] = centerX + a * SAMPLE - SPREAD;
                zs[a * count + b] = centerZ + b * SAMPLE - SPREAD;
            }
        }
        terrain.warm(xs, zs);
        for (int a = 0; a < count; a++) {
            for (int b = 0; b < count; b++) {
                int dx = a * SAMPLE - SPREAD;
                int dz = b * SAMPLE - SPREAD;
                if (dx * dx + dz * dz > 70 * 70) {
                    sample(terrain, seaLevel, centerX + dx, centerZ + dz, heights, wet, a * count + b);
                }
            }
        }
        if (middle.isEmpty() || soaked * 5 > inner) {
            return INVALID;
        }
        Collections.sort(middle);
        int ground = middle.get(middle.size() / 2);
        double radius = 160 + rng.nextInt(80);
        double[] wave = {rng.nextDouble() * 0.12, rng.nextDouble() * 0.1, rng.nextDouble() * 0.08};
        double[] phase = {rng.nextDouble() * Math.PI * 2, rng.nextDouble() * Math.PI * 2, rng.nextDouble() * Math.PI * 2};
        Zone[] zones = new Zone[SIZE * SIZE];
        boolean[] usable = new boolean[SIZE * SIZE];
        boolean[] fillable = new boolean[SIZE * SIZE];
        for (int i = -REACH; i <= REACH; i++) {
            for (int j = -REACH; j <= REACH; j++) {
                int bx = centerX + i * PITCH;
                int bz = centerZ + j * PITCH;
                double angle = Math.atan2(bz - centerZ, bx - centerX);
                double reach = radius * (1 + wave[0] * Math.cos(angle + phase[0]) + wave[1] * Math.cos(2 * angle + phase[1]) + wave[2]
                        * Math.cos(3 * angle + phase[2]));
                double d = Math.sqrt((double) (bx - centerX) * (bx - centerX) + (double) (bz - centerZ) * (bz - centerZ)) / reach;
                if (d > 1.0 || d > 0.82 && rng.nextInt(100) < 35) {
                    continue;
                }
                Zone zone = i == 0 && j == 0 || d < 0.3 ? Zone.CORE : d < 0.62 ? Zone.MID : Zone.OUTER;
                int deviation = (zone == Zone.OUTER ? 7 : 6) + (hard ? HARD_SLACK : 0);
                int relief = (zone == Zone.OUTER ? 9 : 7) + (hard ? HARD_SLACK : 0);
                int x0 = bx - HALF - 6;
                int z0 = bz - HALF - 6;
                int x1 = bx + HALF + 6;
                int z1 = bz + HALF + 6;
                int low = Integer.MAX_VALUE;
                int high = Integer.MIN_VALUE;
                boolean dry = true;
                int off = 0;
                for (int a = Math.max(0, (x0 - centerX + SPREAD + SAMPLE - 1) / SAMPLE); a < count && centerX - SPREAD + a * SAMPLE <= x1
                        && dry; a++) {
                    for (int b = Math.max(0, (z0 - centerZ + SPREAD + SAMPLE - 1) / SAMPLE); b < count && centerZ - SPREAD + b * SAMPLE <= z1; b++) {
                        int h = heights[a * count + b];
                        if (wet[a * count + b]) {
                            dry = false;
                            break;
                        }
                        off = Math.max(off, Math.abs(h - ground));
                        low = Math.min(low, h);
                        high = Math.max(high, h);
                    }
                }
                usable[index(i, j)] = dry && off <= deviation && high - low <= relief;
                fillable[index(i, j)] = dry && off <= 16;
                zones[index(i, j)] = zone;
            }
        }
        if (!usable[index(0, 0)]) {
            return INVALID;
        }
        Zone[] city = new Zone[SIZE * SIZE];
        Deque<int[]> queue = new ArrayDeque<>();
        queue.add(new int[]{0, 0});
        city[index(0, 0)] = Zone.CORE;
        int core = 0;
        int total = 0;
        while (!queue.isEmpty()) {
            int[] at = queue.poll();
            total++;
            if (city[index(at[0], at[1])] == Zone.CORE) {
                core++;
            }
            for (int[] step : new int[][]{{1, 0}, {-1, 0}, {0, 1}, {0, -1}}) {
                int i = at[0] + step[0];
                int j = at[1] + step[1];
                if (Math.abs(i) > REACH || Math.abs(j) > REACH || city[index(i, j)] != null || !usable[index(i, j)]) {
                    continue;
                }
                city[index(i, j)] = zones[index(i, j)];
                queue.add(new int[]{i, j});
            }
        }
        if (core < (hard ? 2 : 3) || total < (hard ? 10 : 16)) {
            return INVALID;
        }
        for (int pass = 0; pass < 2; pass++) {
            for (int i = -REACH; i <= REACH; i++) {
                for (int j = -REACH; j <= REACH; j++) {
                    int at = index(i, j);
                    if (city[at] != null || zones[at] == null || !fillable[at]) {
                        continue;
                    }
                    int around = 0;
                    for (int[] step : new int[][]{{1, 0}, {-1, 0}, {0, 1}, {0, -1}}) {
                        int ni = i + step[0];
                        int nj = j + step[1];
                        if (Math.abs(ni) <= REACH && Math.abs(nj) <= REACH && city[index(ni, nj)] != null) {
                            around++;
                        }
                    }
                    if (around >= (zones[at] == Zone.OUTER ? 3 : 2)) {
                        city[at] = zones[at];
                    }
                }
            }
        }
        return new CityPlan(seed, centerX, centerZ, ground, city, rng, terrain);
    }

    private static int index(int i, int j) {
        return (i + REACH) * SIZE + j + REACH;
    }

    public Zone zone(int i, int j) {
        return Math.abs(i) > REACH || Math.abs(j) > REACH ? null : zones[index(i, j)];
    }

    public int blockX(int i) {
        return originX + i * PITCH;
    }

    public int blockZ(int j) {
        return originZ + j * PITCH;
    }

    private void layLots(SplittableRandom rng) {
        Map<String, Integer> used = new HashMap<>();
        List<int[]> order = new ArrayList<>();
        for (int i = -REACH; i <= REACH; i++) {
            for (int j = -REACH; j <= REACH; j++) {
                if (zone(i, j) != null) {
                    order.add(new int[]{i, j});
                }
            }
        }
        order.sort((a, b) -> Integer.compare(Math.abs(a[0]) + Math.abs(a[1]), Math.abs(b[0]) + Math.abs(b[1])));
        for (int[] at : order) {
            int i = at[0];
            int j = at[1];
            Zone zone = zone(i, j);
            int x = blockX(i);
            int z = blockZ(j);
            if (i == 0 && j == 0) {
                full(x, z, choose(CityCatalog.PLAZA, rng, used, i, j), 0, zone);
                continue;
            }
            boolean edge = zone(i + 1, j) == null || zone(i - 1, j) == null || zone(i, j + 1) == null || zone(i, j - 1) == null;
            switch (zone) {
                case CORE -> full(x, z, choose(CityCatalog.CORE, rng, used, i, j), rng.nextInt(4), zone);
                case MID -> {
                    int roll = rng.nextInt(11);
                    if (roll < 4) {
                        full(x, z, choose(CityCatalog.MID_FULL, rng, used, i, j), rng.nextInt(4), zone);
                    } else if (roll < 9) {
                        halves(x, z, CityCatalog.MID_HALF, rng, used, zone, i, j);
                    } else {
                        quads(x, z, CityCatalog.MID_QUAD, rng, used, zone, i, j);
                    }
                }
                case OUTER -> {
                    if (!edge && rng.nextInt(10) == 0) {
                        full(x, z, choose(CityCatalog.OUTER_FULL, rng, used, i, j), rng.nextInt(4), zone);
                    } else {
                        halves(x, z, CityCatalog.OUTER_HALF, rng, used, zone, i, j);
                    }
                }
            }
        }
    }

    private void lean() {
        List<int[]> open = new ArrayList<>();
        for (int[] at : LEANING) {
            if (zone(at[0], at[1]) != null && zone(at[0] + 1, at[1]) != null) {
                open.add(at);
            }
        }
        if (open.isEmpty()) {
            return;
        }
        SplittableRandom rng = new SplittableRandom(mix(seed, centerX, 61, centerZ));
        int[] at = open.get(rng.nextInt(open.size()));
        boolean turned = rng.nextBoolean();
        int rotation = turned ? 2 : 0;
        int west = blockX(at[0]);
        int east = blockX(at[0] + 1);
        int z = blockZ(at[1]);
        Rect whole = new Rect(west, z, east + LOT - 1, z + LOT - 1);
        lots.removeIf(lot -> lot.area().intersects(whole));
        full(west, z, turned ? CityCatalog.LEANING_ROOT : CityCatalog.LEANING_REST, rotation, Zone.CORE);
        full(east, z, turned ? CityCatalog.LEANING_REST : CityCatalog.LEANING_ROOT, rotation, Zone.CORE);
        lots.add(new Lot(new Rect(west + LOT, z, east - 1, z + LOT - 1), CityCatalog.LEANING_SPAN, rotation, Zone.CORE, true, 0));
    }

    private void crown() {
        List<Integer> whole = new ArrayList<>();
        for (int n = 0; n < lots.size(); n++) {
            Lot lot = lots.get(n);
            boolean full = lot.area().x1() - lot.area().x0() == LOT - 1 && lot.area().z1() - lot.area().z0() == LOT - 1;
            boolean fixed = lot.template().startsWith("city/plaza/") || lot.template().startsWith("city/core/leaning");
            if (full && !fixed && lot.zone() != Zone.OUTER) {
                whole.add(n);
            }
        }
        whole.sort((a, b) -> Double.compare(remote(lots.get(a)), remote(lots.get(b))));
        SplittableRandom rng = new SplittableRandom(mix(seed, centerX, 67, centerZ));
        place(whole, CityCatalog.SKYLINE, Zone.CORE, rng);
        place(whole, CityCatalog.CIVIC, Zone.MID, rng);
    }

    private double remote(Lot lot) {
        double dx = (lot.area().x0() + lot.area().x1()) / 2.0 - centerX;
        double dz = (lot.area().z0() + lot.area().z1()) / 2.0 - centerZ;
        return Math.sqrt(dx * dx + dz * dz) + random(seed, lot.area().x0(), 68, lot.area().z0()) * 12.0;
    }

    private void place(List<Integer> open, List<String> templates, Zone zone, SplittableRandom rng) {
        List<String> order = new ArrayList<>(templates);
        if (rng.nextBoolean()) {
            Collections.reverse(order);
        }
        for (String template : order) {
            Integer spot = open.stream().filter(n -> lots.get(n).zone() == zone).findFirst().orElse(open.isEmpty() ? null : open.get(0));
            if (spot == null) {
                return;
            }
            Lot lot = lots.get(spot);
            lots.set(spot, new Lot(lot.area(), template, rng.nextInt(4), lot.zone()));
            open.remove(spot);
        }
    }

    private void dig() {
        List<Street> open = new ArrayList<>();
        for (Street street : streets) {
            if (street.node() || street.style() != Style.AVENUE || street.length() != LOT) {
                continue;
            }
            Rect near = street.area().grow(1);
            int sides = 0;
            boolean taken = false;
            for (Lot lot : lots) {
                if (lot.over() && lot.area().intersects(street.area())) {
                    taken = true;
                } else if (!lot.over() && lot.zone() != Zone.OUTER && lot.area().intersects(near)) {
                    sides |= street.alongX() ? lot.area().z1() < street.area().z0() ? 1 : 2 : lot.area().x1() < street.area().x0() ? 1 : 2;
                }
            }
            if (!taken && sides == 3) {
                open.add(street);
            }
        }
        SplittableRandom rng = new SplittableRandom(mix(seed, centerX, 69, centerZ));
        for (CityCatalog.Feature feature : CityCatalog.STREETS) {
            for (int n = 0; n < feature.count() && !open.isEmpty(); n++) {
                Street street = open.remove(rng.nextInt(open.size()));
                open.removeIf(other -> other.area().grow(BAND + 1).intersects(street.area()));
                streets.set(streets.indexOf(street), new Street(street.area(), street.alongX(), false, street.style(), street.sides(), street.outward(),
                        street.key(), true));
                lots.add(new Lot(street.area(), feature.id(), (street.alongX() ? 0 : 1) + (rng.nextBoolean() ? 2 : 0), Zone.MID, true, feature.depth()));
            }
        }
    }

    private void full(int x, int z, String template, int rotation, Zone zone) {
        lots.add(new Lot(new Rect(x, z, x + LOT - 1, z + LOT - 1), template, rotation, zone));
    }

    private String choose(List<CityCatalog.Entry> list, SplittableRandom rng, Map<String, Integer> used, int i, int j) {
        Set<String> avoid = new HashSet<>();
        for (int[] d : new int[][]{{0, 0}, {1, 0}, {-1, 0}, {0, 1}, {0, -1}}) {
            avoid.addAll(chosen.getOrDefault(mix(0, i + d[0], 3, j + d[1]), Set.of()));
        }
        String template = CityCatalog.pick(list, rng, used, avoid);
        chosen.computeIfAbsent(mix(0, i, 3, j), k -> new HashSet<>()).add(template);
        return template;
    }

    private void halves(int x, int z, List<CityCatalog.Entry> list, SplittableRandom rng, Map<String, Integer> used, Zone zone, int i, int j) {
        boolean split = rng.nextBoolean();
        for (int k = 0; k < 2; k++) {
            String template = choose(list, rng, used, i, j);
            if (split) {
                lots.add(new Lot(new Rect(x + k * HALF, z, x + k * HALF + HALF - 1, z + LOT - 1), template, rng.nextBoolean() ? 0 : 2, zone));
            } else {
                lots.add(new Lot(new Rect(x, z + k * HALF, x + LOT - 1, z + k * HALF + HALF - 1), template, rng.nextBoolean() ? 1 : 3, zone));
            }
        }
    }

    private void quads(int x, int z, List<CityCatalog.Entry> list, SplittableRandom rng, Map<String, Integer> used, Zone zone, int i, int j) {
        boolean facingZ = rng.nextInt(10) < 7;
        for (int qx = 0; qx < 2; qx++) {
            for (int qz = 0; qz < 2; qz++) {
                int rotation = facingZ ? (qz == 0 ? 2 : 0) : (qx == 0 ? 1 : 3);
                lots.add(new Lot(new Rect(x + qx * HALF, z + qz * HALF, x + qx * HALF + HALF - 1, z + qz * HALF + HALF - 1),
                        choose(list, rng, used, i, j), rotation, zone));
            }
        }
    }

    private Style styleOf(Zone a, Zone b) {
        Zone best = a == null ? b : b == null ? a : a.ordinal() < b.ordinal() ? a : b;
        if (best == Zone.OUTER) {
            return a == null || b == null ? Style.LANE : Style.STREET;
        }
        return Style.AVENUE;
    }

    private Rect segmentX(int line, int col) {
        int x = blockX(col);
        int z = originZ + line * PITCH - BAND;
        return new Rect(x, z, x + LOT - 1, z + BAND - 1);
    }

    private Rect segmentZ(int line, int row) {
        int x = originX + line * PITCH - BAND;
        int z = blockZ(row);
        return new Rect(x, z, x + BAND - 1, z + LOT - 1);
    }

    private Rect node(int lineX, int lineZ) {
        int x = originX + lineX * PITCH - BAND;
        int z = originZ + lineZ * PITCH - BAND;
        return new Rect(x, z, x + BAND - 1, z + BAND - 1);
    }

    private static long key(int line, int k) {
        return (long) line << 32 | k & 0xFFFFFFFFL;
    }

    private void layStreets(SplittableRandom rng, Terrain terrain) {
        Map<Long, Style> alongX = new HashMap<>();
        Map<Long, Style> alongZ = new HashMap<>();
        for (int line = -REACH; line <= REACH + 1; line++) {
            for (int k = -REACH; k <= REACH; k++) {
                Zone north = zone(k, line - 1);
                Zone south = zone(k, line);
                if (north != null || south != null) {
                    alongX.put(key(line, k), styleOf(north, south));
                }
                Zone west = zone(line - 1, k);
                Zone east = zone(line, k);
                if (west != null || east != null) {
                    alongZ.put(key(line, k), styleOf(west, east));
                }
            }
        }
        int west = 0;
        int east = 0;
        while (alongX.get(key(0, west - 1)) == Style.AVENUE) {
            west--;
        }
        while (alongX.get(key(0, east + 1)) == Style.AVENUE) {
            east++;
        }
        while (east - west >= 2 && wet(terrain, segmentX(0, west - 1))) {
            west++;
        }
        while (east - west >= 2 && wet(terrain, segmentX(0, east + 1))) {
            east--;
        }
        boolean landed = !wet(terrain, segmentX(0, west - 1)) && !wet(terrain, segmentX(0, east + 1));
        if (alongX.get(key(0, 0)) == Style.AVENUE && east - west >= 2 && landed) {
            int collapse = east - west >= 3 && rng.nextInt(10) < 6 ? west + 1 + rng.nextInt(east - west - 1) : Integer.MIN_VALUE;
            int boss = (west + east) / 2;
            if (boss == collapse) {
                boss = boss + 1 <= east ? boss + 1 : boss - 1;
            }
            for (int col = west; col <= east; col++) {
                alongX.put(key(0, col), Style.HIGHWAY);
                spans.add(new Span(segmentX(0, col), true, SpanKind.DECK, 0, col == collapse, col == west || col == east, mix(seed, col, 7, 0),
                        col == boss));
            }
            for (int line = west; line <= east + 1; line++) {
                spans.add(new Span(node(line, 0), true, SpanKind.NODE, 0, false, false, mix(seed, line, 8, 0), false));
            }
            for (int side : new int[]{-1, 1}) {
                int col = side < 0 ? west - 1 : east + 1;
                alongX.put(key(0, col), Style.RAMP);
                spans.add(new Span(segmentX(0, col), true, SpanKind.RAMP, side, false, false, mix(seed, col, 9, side), false));
            }
        }
        extendTrails(alongX, true, terrain);
        extendTrails(alongZ, false, terrain);
        alongX.forEach((key, style) -> {
            int line = (int) (key >> 32);
            int k = (int) key.longValue();
            streets.add(new Street(segmentX(line, k), true, false, style, 0, Integer.signum(k), mix(seed, line, 1, k)));
        });
        alongZ.forEach((key, style) -> {
            int line = (int) (key >> 32);
            int k = (int) key.longValue();
            streets.add(new Street(segmentZ(line, k), false, false, style, 0, Integer.signum(k), mix(seed, line, 2, k)));
        });
        for (int lx = -REACH - 3; lx <= REACH + 4; lx++) {
            for (int lz = -REACH - 3; lz <= REACH + 4; lz++) {
                Style n = alongZ.get(key(lx, lz - 1));
                Style s = alongZ.get(key(lx, lz));
                Style w = alongX.get(key(lz, lx - 1));
                Style e = alongX.get(key(lz, lx));
                int sides = (n != null ? 1 : 0) | (e != null ? 2 : 0) | (s != null ? 4 : 0) | (w != null ? 8 : 0);
                if (sides == 0) {
                    continue;
                }
                Style style = strongest(n, e, s, w);
                if (style == Style.RAMP) {
                    style = Style.STREET;
                }
                if ((style == Style.TRAIL || style == Style.TRACK) && Integer.bitCount(sides) < 2) {
                    continue;
                }
                streets.add(new Street(node(lx, lz), true, true, style, sides, 0, mix(seed, lx, 5, lz)));
            }
        }
    }

    private void extendTrails(Map<Long, Style> grid, boolean alongX, Terrain terrain) {
        for (int side : new int[]{-1, 1}) {
            int k = 0;
            while (grid.containsKey(key(0, k + side))) {
                k += side;
            }
            for (int step = 1; step <= 2; step++) {
                int at = k + side * step;
                if (wet(terrain, alongX ? segmentX(0, at) : segmentZ(0, at))) {
                    break;
                }
                grid.put(key(0, at), step == 1 ? Style.TRAIL : Style.TRACK);
            }
        }
    }

    private static Style strongest(Style... styles) {
        Style best = null;
        for (Style style : styles) {
            if (style != null && (best == null || rank(style) < rank(best))) {
                best = style;
            }
        }
        return best;
    }

    private static int rank(Style style) {
        return switch (style) {
            case HIGHWAY -> 0;
            case AVENUE -> 1;
            case STREET -> 2;
            case LANE -> 3;
            case RAMP -> 4;
            case TRAIL -> 5;
            case TRACK -> 6;
        };
    }

    private static boolean wet(Terrain terrain, Rect area) {
        for (int x = area.x0(); x <= area.x1(); x += 6) {
            for (int z = area.z0(); z <= area.z1(); z += 6) {
                if (terrain.wet(x, z, terrain.top(x, z))) {
                    return true;
                }
            }
        }
        return false;
    }

    private BitSet claim() {
        BitSet set = new BitSet(CLAIM_SPAN * 2 * CLAIM_SPAN * 2);
        int baseX = (centerX >> 4) - CLAIM_SPAN;
        int baseZ = (centerZ >> 4) - CLAIM_SPAN;
        List<Rect> all = new ArrayList<>(occupied);
        all.addAll(trails);
        for (Rect rect : all) {
            Rect grown = rect.grow(CLAIM_MARGIN);
            for (int cx = grown.x0() >> 4; cx <= grown.x1() >> 4; cx++) {
                for (int cz = grown.z0() >> 4; cz <= grown.z1() >> 4; cz++) {
                    int a = cx - baseX;
                    int b = cz - baseZ;
                    if (a >= 0 && b >= 0 && a < CLAIM_SPAN * 2 && b < CLAIM_SPAN * 2) {
                        set.set(a * CLAIM_SPAN * 2 + b);
                    }
                }
            }
        }
        return set;
    }

    public boolean claims(int chunkX, int chunkZ) {
        if (!valid) {
            return false;
        }
        int a = chunkX - ((centerX >> 4) - CLAIM_SPAN);
        int b = chunkZ - ((centerZ >> 4) - CLAIM_SPAN);
        return a >= 0 && b >= 0 && a < CLAIM_SPAN * 2 && b < CLAIM_SPAN * 2 && claimed.get(a * CLAIM_SPAN * 2 + b);
    }

    public int districtOf(int x, int z, boolean alongX) {
        int cx = (alongX ? x : z) >> 4;
        int base = (alongX ? centerX : centerZ) >> 4;
        return Math.floorDiv(cx - base + DISTRICT / 2, DISTRICT);
    }

    public Rect district(int di, int dj) {
        int bx = ((centerX >> 4) + di * DISTRICT - DISTRICT / 2) << 4;
        int bz = ((centerZ >> 4) + dj * DISTRICT - DISTRICT / 2) << 4;
        return new Rect(bx, bz, bx + DISTRICT * 16 - 1, bz + DISTRICT * 16 - 1);
    }

    public boolean inDistrict(Rect area, int di, int dj) {
        return districtOf(area.x0(), area.z0(), true) == di && districtOf(area.x0(), area.z0(), false) == dj;
    }

    public Context context() {
        return new Context(seed, ground, centerX, centerZ);
    }

    public List<Rect> occupiedNear(Rect area) {
        List<Rect> out = new ArrayList<>();
        for (Rect rect : occupied) {
            if (rect.intersects(area)) {
                out.add(rect);
            }
        }
        return out;
    }

    public List<Rect> trailsNear(Rect area) {
        List<Rect> out = new ArrayList<>();
        for (Rect rect : trails) {
            if (rect.intersects(area)) {
                out.add(rect);
            }
        }
        return out;
    }

    public static long mix(long seed, int a, int b, int c) {
        long h = seed ^ 0x9E3779B97F4A7C15L;
        h = (h ^ a * 0xBF58476D1CE4E5B9L) * 0x94D049BB133111EBL;
        h = (h ^ (h >>> 29) ^ b * 0x632BE59BD9B4E019L) * 0xBF58476D1CE4E5B9L;
        h = (h ^ (h >>> 32) ^ c * 0x9E3779B97F4A7C15L) * 0x94D049BB133111EBL;
        return h ^ (h >>> 31);
    }

    public static double random(long seed, int a, int b, int c) {
        return (mix(seed, a, b, c) >>> 11) * 0x1.0p-53;
    }

    @Override
    public String toString() {
        return valid ? "CityPlan[" + centerX + "," + centerZ + " lots=" + lots.size() + " streets=" + streets.size() + " spans=" + spans.size()
                + "]" : "CityPlan[invalid]";
    }
}
