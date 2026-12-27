package com.eygarxion.deadmeridian.world.town;

import com.eygarxion.deadmeridian.world.city.CityPlan;

import java.util.ArrayList;
import java.util.Collections;
import java.util.List;
import java.util.SplittableRandom;

public final class TownPlan {
    public static final int PITCH = CityPlan.PITCH;
    public static final int LOT = CityPlan.LOT;
    public static final int BAND = CityPlan.BAND;
    public static final int SPAN = 4;
    public static final int EXIT = 24;
    public static final int REACH = 105;
    private static final int CELLS = SPAN * SPAN;
    private static final int WIDTH = SPAN * LOT + (SPAN - 1) * BAND;
    private static final int STEP = 12;
    private static final int MARGIN = 24;
    private static final int COUNT = (WIDTH + 2 * MARGIN) / STEP + 1;
    private static final int SKIRT = 10;
    private static final int FILL = 5;
    private static final int PROOF = 5;
    private static final int SPOTS = 5;
    private static final int HALF = CityPlan.HALF;
    private static final int[][] SIDES = {{0, -1}, {1, 0}, {0, 1}, {-1, 0}};

    public enum Kind { STREET, RING, NODE, EXIT }

    public record Rules(int deviation, int relief, int least, int most) {
    }

    public record Lot(int i, int j, CityPlan.Rect area) {
    }

    public record Street(CityPlan.Rect area, boolean alongX, Kind kind, int sides, int outward, long key) {
        public int length() {
            return alongX ? area.x1() - area.x0() + 1 : area.z1() - area.z0() + 1;
        }
    }

    private final long seed;
    private final int centerX;
    private final int centerZ;
    private final int originX;
    private final int originZ;
    private final int ground;
    private final int mask;
    private final int heart;
    private final List<Lot> lots = new ArrayList<>();
    private final List<Street> streets = new ArrayList<>();

    private TownPlan(long seed, int centerX, int centerZ, int ground, int mask, CityPlan.Terrain terrain) {
        this.seed = seed;
        this.centerX = centerX;
        this.centerZ = centerZ;
        this.originX = centerX - WIDTH / 2;
        this.originZ = centerZ - WIDTH / 2;
        this.ground = ground;
        this.mask = mask;
        this.heart = heart(mask);
        for (int c = 0; c < CELLS; c++) {
            if ((mask >> c & 1) != 0) {
                lots.add(new Lot(c / SPAN, c % SPAN, lot(c / SPAN, c % SPAN)));
            }
        }
        layStreets(terrain);
    }

    public static TownPlan create(long seed, int centerX, int centerZ, CityPlan.Terrain terrain, CityPlan.Terrain proof, Rules rules) {
        int originX = centerX - WIDTH / 2;
        int originZ = centerZ - WIDTH / 2;
        int[] low = new int[CELLS];
        int[] high = new int[CELLS];
        boolean[] dry = new boolean[CELLS];
        for (int c = 0; c < CELLS; c++) {
            low[c] = Integer.MAX_VALUE;
            high[c] = Integer.MIN_VALUE;
            dry[c] = true;
        }
        for (int a = 0; a < COUNT; a++) {
            for (int b = 0; b < COUNT; b++) {
                int x = originX - MARGIN + a * STEP;
                int z = originZ - MARGIN + b * STEP;
                int top = terrain.top(x, z);
                boolean wet = terrain.wet(x, z, top);
                for (int c = 0; c < CELLS; c++) {
                    if (cell(originX, originZ, c / SPAN, c % SPAN).grow(SKIRT).contains(x, z)) {
                        low[c] = Math.min(low[c], top);
                        high[c] = Math.max(high[c], top);
                        dry[c] &= !wet;
                    }
                }
            }
        }
        int bestMask = 0;
        int bestGround = 0;
        long bestScore = Long.MIN_VALUE;
        int from = Integer.MAX_VALUE;
        int to = Integer.MIN_VALUE;
        for (int c = 0; c < CELLS; c++) {
            if (dry[c]) {
                from = Math.min(from, low[c]);
                to = Math.max(to, high[c]);
            }
        }
        for (int g = from; g <= to; g++) {
            int usable = 0;
            for (int c = 0; c < CELLS; c++) {
                if (dry[c] && high[c] - g <= rules.deviation() && g - low[c] <= rules.deviation() && high[c] - low[c] <= rules.relief()) {
                    usable |= 1 << c;
                }
            }
            int part = largest(usable);
            long score = Integer.bitCount(part) * 1000L;
            for (int c = 0; c < CELLS; c++) {
                if ((part >> c & 1) != 0) {
                    score -= Math.abs((low[c] + high[c]) / 2 - g);
                }
            }
            if (part != 0 && score > bestScore) {
                bestScore = score;
                bestMask = part;
                bestGround = g;
            }
        }
        if (Integer.bitCount(bestMask) < rules.least()) {
            return null;
        }
        for (int c = 0; c < CELLS; c++) {
            if ((bestMask >> c & 1) == 0 && dry[c] && links(bestMask, c) >= 3 && high[c] - bestGround <= rules.deviation() + FILL
                    && bestGround - low[c] <= rules.deviation() + FILL) {
                bestMask |= 1 << c;
            }
        }
        if (proof != null) {
            int shift = shift(bestMask, originX, originZ, terrain, proof);
            bestGround += shift;
            for (int c = 0; c < CELLS; c++) {
                if ((bestMask >> c & 1) != 0 && !holds(cell(originX, originZ, c / SPAN, c % SPAN), bestGround, proof, rules)) {
                    bestMask &= ~(1 << c);
                }
            }
            bestMask = largest(bestMask);
            if (Integer.bitCount(bestMask) < rules.least()) {
                return null;
            }
        }
        SplittableRandom rng = new SplittableRandom(CityPlan.mix(seed, centerX, 11, centerZ));
        int target = rules.least() + 1 + rng.nextInt(Math.max(1, rules.most() - rules.least()));
        return new TownPlan(seed, centerX, centerZ, bestGround, trim(bestMask, target, rng), terrain);
    }

    private static int[] spot(CityPlan.Rect area, int n) {
        return n == 4 ? new int[]{area.x0() + HALF, area.z0() + HALF}
                : new int[]{n % 2 == 0 ? area.x0() : area.x1(), n / 2 == 0 ? area.z0() : area.z1()};
    }

    private static int shift(int mask, int originX, int originZ, CityPlan.Terrain terrain, CityPlan.Terrain proof) {
        List<Integer> gaps = new ArrayList<>();
        for (int c = 0; c < CELLS; c++) {
            for (int n = 0; n < SPOTS && (mask >> c & 1) != 0; n++) {
                int[] at = spot(cell(originX, originZ, c / SPAN, c % SPAN), n);
                int top = proof.top(at[0], at[1]);
                if (!proof.wet(at[0], at[1], top)) {
                    gaps.add(top - terrain.top(at[0], at[1]));
                }
            }
        }
        Collections.sort(gaps);
        return gaps.isEmpty() ? 0 : gaps.get(gaps.size() / 2);
    }

    private static boolean holds(CityPlan.Rect area, int ground, CityPlan.Terrain proof, Rules rules) {
        int wet = 0;
        int off = 0;
        for (int n = 0; n < SPOTS; n++) {
            int[] at = spot(area, n);
            int top = proof.top(at[0], at[1]);
            if (proof.wet(at[0], at[1], top)) {
                wet++;
            } else if (Math.abs(top - ground) > rules.deviation() + PROOF) {
                return false;
            } else if (Math.abs(top - ground) > rules.deviation()) {
                off++;
            }
        }
        return wet <= 1 && off <= 1;
    }

    private static int trim(int mask, int target, SplittableRandom rng) {
        int current = mask;
        while (Integer.bitCount(current) > target) {
            int worst = -1;
            double most = -1;
            for (int c = 0; c < CELLS; c++) {
                if ((current >> c & 1) == 0 || largest(current & ~(1 << c)) != (current & ~(1 << c))) {
                    continue;
                }
                double score = 4 - links(current, c) + rng.nextDouble() * 1.5;
                if (score > most) {
                    most = score;
                    worst = c;
                }
            }
            if (worst < 0) {
                return current;
            }
            current &= ~(1 << worst);
        }
        return current;
    }

    private static int heart(int mask) {
        int best = -1;
        double top = -1;
        for (int c = 0; c < CELLS; c++) {
            if ((mask >> c & 1) != 0) {
                double score = links(mask, c) * 10 - Math.abs(c / SPAN - (SPAN - 1) / 2.0) - Math.abs(c % SPAN - (SPAN - 1) / 2.0);
                if (score > top) {
                    top = score;
                    best = c;
                }
            }
        }
        return best;
    }

    private static boolean has(int mask, int i, int j) {
        return i >= 0 && j >= 0 && i < SPAN && j < SPAN && (mask >> i * SPAN + j & 1) != 0;
    }

    private static int links(int mask, int c) {
        int out = 0;
        for (int[] side : SIDES) {
            out += has(mask, c / SPAN + side[0], c % SPAN + side[1]) ? 1 : 0;
        }
        return out;
    }

    private static int largest(int usable) {
        int best = 0;
        int left = usable;
        while (left != 0) {
            int part = Integer.lowestOneBit(left);
            int before;
            do {
                before = part;
                for (int c = 0; c < CELLS; c++) {
                    if ((usable >> c & 1) != 0 && links(part, c) > 0) {
                        part |= 1 << c;
                    }
                }
            } while (part != before);
            if (Integer.bitCount(part) > Integer.bitCount(best)) {
                best = part;
            }
            left &= ~part;
        }
        return best;
    }

    private static CityPlan.Rect cell(int originX, int originZ, int i, int j) {
        int x = originX + i * PITCH;
        int z = originZ + j * PITCH;
        return new CityPlan.Rect(x, z, x + LOT - 1, z + LOT - 1);
    }

    private CityPlan.Rect lot(int i, int j) {
        return cell(originX, originZ, i, j);
    }

    private CityPlan.Rect segment(boolean alongX, int line, int k) {
        int along = (alongX ? originX : originZ) + k * PITCH;
        int across = (alongX ? originZ : originX) + line * PITCH - BAND;
        return alongX ? new CityPlan.Rect(along, across, along + LOT - 1, across + BAND - 1)
                : new CityPlan.Rect(across, along, across + BAND - 1, along + LOT - 1);
    }

    private CityPlan.Rect node(int lineX, int lineZ) {
        int x = originX + lineX * PITCH - BAND;
        int z = originZ + lineZ * PITCH - BAND;
        return new CityPlan.Rect(x, z, x + BAND - 1, z + BAND - 1);
    }

    private boolean road(boolean alongX, int line, int k) {
        return alongX ? has(mask, k, line - 1) || has(mask, k, line) : has(mask, line - 1, k) || has(mask, line, k);
    }

    private void layStreets(CityPlan.Terrain terrain) {
        for (int line = 0; line <= SPAN; line++) {
            for (int k = 0; k < SPAN; k++) {
                for (boolean alongX : new boolean[]{true, false}) {
                    if (!road(alongX, line, k)) {
                        continue;
                    }
                    boolean before = alongX ? has(mask, k, line - 1) : has(mask, line - 1, k);
                    boolean after = alongX ? has(mask, k, line) : has(mask, line, k);
                    streets.add(new Street(segment(alongX, line, k), alongX, before && after ? Kind.STREET : Kind.RING, 0,
                            before && after ? 0 : after ? 1 : -1, CityPlan.mix(seed, line * 8 + k, alongX ? 21 : 22, centerX ^ centerZ)));
                }
            }
        }
        List<Street> exits = new ArrayList<>();
        for (int lx = 0; lx <= SPAN; lx++) {
            for (int lz = 0; lz <= SPAN; lz++) {
                int sides = (road(false, lx, lz - 1) ? 1 : 0) | (road(true, lz, lx) ? 2 : 0) | (road(false, lx, lz) ? 4 : 0)
                        | (road(true, lz, lx - 1) ? 8 : 0);
                if (sides == 0) {
                    continue;
                }
                if (Integer.bitCount(sides) == 3) {
                    int side = Integer.numberOfTrailingZeros(~sides & 15);
                    Street exit = exit(lx, lz, side, terrain);
                    if (exit != null) {
                        exits.add(exit);
                    }
                }
                streets.add(new Street(node(lx, lz), true, Kind.NODE, sides, 0, CityPlan.mix(seed, lx, 23, lz)));
            }
        }
        exits.sort((a, b) -> Long.compare(a.key(), b.key()));
        for (Street exit : exits.subList(0, Math.min(3, exits.size()))) {
            streets.add(exit);
            CityPlan.Rect a = exit.area();
            for (int n = 0; n < streets.size(); n++) {
                Street at = streets.get(n);
                if (at.kind() == Kind.NODE && at.area().grow(1).intersects(a)) {
                    int side = exit.alongX() ? exit.outward() > 0 ? 2 : 8 : exit.outward() > 0 ? 4 : 1;
                    streets.set(n, new Street(at.area(), at.alongX(), at.kind(), at.sides() | side, 0, at.key()));
                }
            }
        }
    }

    private Street exit(int lx, int lz, int side, CityPlan.Terrain terrain) {
        CityPlan.Rect at = node(lx, lz);
        boolean alongX = side == 1 || side == 3;
        int outward = side == 1 || side == 2 ? 1 : -1;
        int i = side == 1 ? lx : lx - 1;
        int j = side == 2 ? lz : lz - 1;
        if (alongX ? has(mask, i, lz - 1) || has(mask, i, lz) : has(mask, lx - 1, j) || has(mask, lx, j)) {
            return null;
        }
        CityPlan.Rect area = switch (side) {
            case 0 -> new CityPlan.Rect(at.x0(), at.z0() - EXIT, at.x1(), at.z0() - 1);
            case 1 -> new CityPlan.Rect(at.x1() + 1, at.z0(), at.x1() + EXIT, at.z1());
            case 2 -> new CityPlan.Rect(at.x0(), at.z1() + 1, at.x1(), at.z1() + EXIT);
            default -> new CityPlan.Rect(at.x0() - EXIT, at.z0(), at.x0() - 1, at.z1());
        };
        for (int x = area.x0(); x <= area.x1(); x += 6) {
            for (int z = area.z0(); z <= area.z1(); z += 6) {
                if (terrain.wet(x, z, terrain.top(x, z))) {
                    return null;
                }
            }
        }
        return new Street(area, alongX, Kind.EXIT, 0, outward, CityPlan.mix(seed, lx * 5 + side, 24, lz));
    }

    public long seed() {
        return seed;
    }

    public int ground() {
        return ground;
    }

    public CityPlan.Context context() {
        return new CityPlan.Context(seed, ground, centerX, centerZ);
    }

    public List<Lot> lots() {
        return lots;
    }

    public List<Street> streets() {
        return streets;
    }

    public boolean has(int i, int j) {
        return has(mask, i, j);
    }

    public boolean heart(Lot lot) {
        return lot.i() * SPAN + lot.j() == heart;
    }

    @Override
    public String toString() {
        StringBuilder out = new StringBuilder("TownPlan[" + centerX + "," + centerZ + " y" + ground + " lots=" + lots.size());
        for (int j = 0; j < SPAN; j++) {
            out.append(' ');
            for (int i = 0; i < SPAN; i++) {
                out.append(i * SPAN + j == heart ? 'O' : has(mask, i, j) ? '#' : '.');
            }
        }
        return out.append(']').toString();
    }
}
