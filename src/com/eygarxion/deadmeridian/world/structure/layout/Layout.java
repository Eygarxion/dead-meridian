package com.eygarxion.deadmeridian.world.structure.layout;

import java.util.List;
import java.util.Map;
import java.util.Optional;
import java.util.Random;
import java.util.concurrent.ConcurrentHashMap;


public final class Layout {
    public enum Verdict { PLANNED, DENSITY, REGION, BIOME, OVERLAP, FAMILY, PROXIMITY, BUDGET, TERRAIN }

    public record Site(int layer, int cellX, int cellZ, Layer.Entry entry, int x, int z, int slack, long rank, double field) {
        public Profile profile() {
            return entry.profile();
        }

        public Category category() {
            return entry.profile().category();
        }

        public Region region() {
            return RegionField.region(field);
        }
    }

    public interface Terrain {
        boolean biome(Layer.Entry entry, int x, int z);

        boolean ground(Layer.Entry entry, int x, int z);
    }

    private static final int CACHE_LIMIT = 250_000;

    private final long seed;
    private final List<Layer> layers;
    private final LayoutSettings settings;
    private final List<Site> fixed;
    private final Terrain terrain;
    private final RegionField field;
    private final Map<Long, Optional<Site>> candidates = new ConcurrentHashMap<>();
    private final Map<Long, Verdict> verdicts = new ConcurrentHashMap<>();
    private final Map<Long, Optional<Site>> raws = new ConcurrentHashMap<>();
    private final Map<Long, Site> forced = new ConcurrentHashMap<>();
    private final Map<Long, Integer> eases = new ConcurrentHashMap<>();

    public Layout(long seed, List<Layer> layers, LayoutSettings settings, List<Site> fixed, Terrain terrain) {
        this.seed = seed;
        this.layers = List.copyOf(layers);
        this.settings = settings;
        this.fixed = List.copyOf(fixed);
        this.terrain = terrain;
        this.field = new RegionField(seed, settings.regionScale());
    }

    public List<Layer> layers() {
        return layers;
    }

    public List<Site> fixed() {
        return fixed;
    }

    public LayoutSettings settings() {
        return settings;
    }

    public double field(int x, int z) {
        return field.value(x, z);
    }

    public int half(Site site) {
        return site.profile().extent() + site.slack() + settings.padding();
    }

    public Site siteAtChunk(int layer, int chunkX, int chunkZ) {
        Layer l = layers.get(layer);
        int cellX = l.cellOf(chunkX);
        int cellZ = l.cellOf(chunkZ);
        int[] chunk = l.candidateChunk(seed, cellX, cellZ);
        if (chunk[0] != chunkX || chunk[1] != chunkZ) {
            return null;
        }
        return verdict(layer, cellX, cellZ) == Verdict.PLANNED ? candidate(layer, cellX, cellZ) : null;
    }

    public Site tentative(int layer, int cellX, int cellZ, Layer.Entry entry) {
        int[] chunk = layers.get(layer).candidateChunk(seed, cellX, cellZ);
        int x = chunk[0] * 16 + 8;
        int z = chunk[1] * 16 + 8;
        return new Site(layer, cellX, cellZ, entry, x, z, settings.slack(), Long.MAX_VALUE, field.value(x, z));
    }

    public void force(Site site, int ease) {
        forced.put(key(site.layer(), site.cellX(), site.cellZ()), site);
        eases.put(key(site.layer(), site.cellX(), site.cellZ()), ease);
        reset();
    }

    public void release(Site site) {
        forced.remove(key(site.layer(), site.cellX(), site.cellZ()));
        eases.remove(key(site.layer(), site.cellX(), site.cellZ()));
        reset();
    }

    public int ease(Site site) {
        return site == null || site.layer() < 0 ? 0 : eases.getOrDefault(key(site.layer(), site.cellX(), site.cellZ()), 0);
    }

    public boolean guaranteed(Site site) {
        return forced.get(key(site.layer(), site.cellX(), site.cellZ())) == site;
    }

    public List<Site> guaranteed() {
        return List.copyOf(forced.values());
    }

    private void reset() {
        candidates.clear();
        verdicts.clear();
        raws.clear();
    }

    public boolean clashes(Site a, Site b) {
        return hardConflict(a, b) != null || hardConflict(b, a) != null;
    }

    public boolean biomeFits(Site site) {
        return terrain == null || terrain.biome(site.entry(), site.x(), site.z());
    }

    public boolean groundFits(Site site) {
        return terrain == null || terrain.ground(site.entry(), site.x(), site.z());
    }

    public Site candidate(int layer, int cellX, int cellZ) {
        long key = key(layer, cellX, cellZ);
        Site pinned = forced.get(key);
        if (pinned != null) {
            return pinned;
        }
        Optional<Site> cached = candidates.get(key);
        if (cached == null) {
            trim(candidates);
            cached = Optional.ofNullable(roll(layer, cellX, cellZ));
            candidates.put(key, cached);
        }
        return cached.orElse(null);
    }

    public Site raw(int layer, int cellX, int cellZ) {
        long key = key(layer, cellX, cellZ);
        Site pinned = forced.get(key);
        if (pinned != null) {
            return pinned;
        }
        Optional<Site> cached = raws.get(key);
        if (cached == null) {
            trim(raws);
            cached = Optional.ofNullable(pick(layer, cellX, cellZ));
            raws.put(key, cached);
        }
        return cached.orElse(null);
    }

    public Verdict verdict(int layer, int cellX, int cellZ) {
        long key = key(layer, cellX, cellZ);
        if (forced.containsKey(key)) {
            return Verdict.PLANNED;
        }
        Verdict cached = verdicts.get(key);
        if (cached != null) {
            return cached;
        }
        Verdict verdict = evaluate(layer, cellX, cellZ);
        trim(verdicts);
        verdicts.put(key, verdict);
        return verdict;
    }

    private Site pick(int layer, int cellX, int cellZ) {
        Layer l = layers.get(layer);
        Random random = new Random(mix(seed, l.salt(), cellX, cellZ));
        double total = 0;
        for (Layer.Entry entry : l.entries()) {
            total += entry.weight() * settings.weightOf(entry.profile().family());
        }
        if (total <= 0) {
            return null;
        }
        double roll = random.nextDouble() * total;
        Layer.Entry chosen = null;
        for (Layer.Entry entry : l.entries()) {
            roll -= entry.weight() * settings.weightOf(entry.profile().family());
            if (roll < 0) {
                chosen = entry;
                break;
            }
        }
        if (chosen == null) {
            chosen = l.entries().get(l.entries().size() - 1);
        }
        int[] chunk = l.candidateChunk(seed, cellX, cellZ);
        int x = chunk[0] * 16 + 8;
        int z = chunk[1] * 16 + 8;
        long rank = ((long) chosen.profile().category().priority << 56) | (mix(seed ^ 0x2545F4914F6CDD1DL, l.salt(), cellX, cellZ) >>> 8);
        return new Site(layer, cellX, cellZ, chosen, x, z, settings.slack(), rank, field.value(x, z));
    }

    private Site roll(int layer, int cellX, int cellZ) {
        Site site = raw(layer, cellX, cellZ);
        return site == null || preVerdict(site) != null ? null : site;
    }

    private Verdict preVerdict(Site site) {
        Layer l = layers.get(site.layer());
        Random random = new Random(mix(seed ^ 0x9E3779B97F4A7C15L, l.salt(), site.cellX(), site.cellZ()));
        Profile profile = site.profile();
        double p = settings.density() * settings.densityOf(profile.category()) * RegionField.multiplier(site.field(), settings.regionMultipliers());
        if (!profile.exempt("density") && random.nextDouble() >= p) {
            return Verdict.DENSITY;
        }
        if (!profile.exempt("region") && !profile.allows(site.region())) {
            return Verdict.REGION;
        }
        if (terrain != null && !terrain.biome(site.entry(), site.x(), site.z())) {
            return Verdict.BIOME;
        }
        return null;
    }

    private Verdict evaluate(int layer, int cellX, int cellZ) {
        Site site = raw(layer, cellX, cellZ);
        if (site == null) {
            return Verdict.DENSITY;
        }
        Verdict pre = preVerdict(site);
        if (pre != null) {
            return pre;
        }
        for (Site other : fixed) {
            Verdict conflict = hardConflict(site, other);
            if (conflict != null) {
                return conflict;
            }
        }
        Profile profile = site.profile();
        boolean micro = profile.category() == Category.MICRO;
        boolean budgeted = !profile.exempt("budget");
        double used = settings.costOf(profile);
        double limit = (micro ? settings.microBudget() : settings.budgetLimit()) * RegionField.multiplier(site.field(), settings.regionMultipliers());
        int ownHalf = half(site);
        int spacing = profile.exempt("family") ? 0 : settings.spacingOf(profile);
        int gapReach = profile.exempt("proximity") ? 0 : settings.maxGap(profile.category()) + profile.extent();
        for (int i = 0; i < layers.size(); i++) {
            Layer other = layers.get(i);
            int otherHalf = other.reach() + settings.slack() + settings.padding();
            int radius = Math.max(ownHalf + otherHalf, gapReach + other.reach());
            if (budgeted) {
                radius = Math.max(radius, settings.budgetRadius());
            }
            if (spacing > 0 && hasFamily(other, profile.family())) {
                radius = Math.max(radius, spacing);
            }
            int span = other.spacing() * 16;
            int minX = Math.floorDiv(site.x() - radius, span) - 1;
            int maxX = Math.floorDiv(site.x() + radius, span) + 1;
            int minZ = Math.floorDiv(site.z() - radius, span) - 1;
            int maxZ = Math.floorDiv(site.z() + radius, span) + 1;
            for (int cx = minX; cx <= maxX; cx++) {
                for (int cz = minZ; cz <= maxZ; cz++) {
                    if (i == layer && cx == cellX && cz == cellZ) {
                        continue;
                    }
                    Site neighbour = candidate(i, cx, cz);
                    if (neighbour == null || neighbour.rank() <= site.rank()) {
                        continue;
                    }
                    Verdict conflict = hardConflict(site, neighbour);
                    boolean costs = budgeted && countsTowards(site, neighbour) && distance(site, neighbour) <= settings.budgetRadius();
                    if (conflict == null && !costs) {
                        continue;
                    }
                    if (verdict(i, cx, cz) != Verdict.PLANNED) {
                        continue;
                    }
                    if (conflict != null) {
                        return conflict;
                    }
                    used += settings.costOf(neighbour.profile());
                }
            }
        }
        if (budgeted && used > limit) {
            return Verdict.BUDGET;
        }
        return terrain == null || terrain.ground(site.entry(), site.x(), site.z()) ? Verdict.PLANNED : Verdict.TERRAIN;
    }

    private Verdict hardConflict(Site site, Site other) {
        int dx = Math.abs(site.x() - other.x());
        int dz = Math.abs(site.z() - other.z());
        int reach = half(site) + half(other);
        if (dx < reach && dz < reach) {
            return Verdict.OVERLAP;
        }
        Profile a = site.profile();
        Profile b = other.profile();
        if (!a.exempt("proximity")) {
            int edge = Math.max(dx, dz) - a.extent() - b.extent();
            if (edge < settings.gap(a.category(), b.category())) {
                return Verdict.PROXIMITY;
            }
        }
        if (!a.exempt("family") && a.family().equals(b.family())) {
            int spacing = Math.max(settings.spacingOf(a), settings.spacingOf(b));
            if ((long) dx * dx + (long) dz * dz < (long) spacing * spacing) {
                return Verdict.FAMILY;
            }
        }
        return null;
    }

    private static boolean countsTowards(Site site, Site other) {
        Category c = other.category();
        if (c == Category.STORY || c == Category.SETTLEMENT || other.profile().exempt("budget")) {
            return false;
        }
        return (site.category() == Category.MICRO) == (c == Category.MICRO);
    }

    private static boolean hasFamily(Layer layer, String family) {
        for (Layer.Entry entry : layer.entries()) {
            if (entry.profile().family().equals(family)) {
                return true;
            }
        }
        return false;
    }

    public static double distance(Site a, Site b) {
        return Math.hypot(a.x() - b.x(), a.z() - b.z());
    }

    private static long key(int layer, int cellX, int cellZ) {
        return ((long) layer << 56) ^ ((long) (cellX & 0xFFFFFFF) << 28) ^ (cellZ & 0xFFFFFFF);
    }

    private static long mix(long seed, int salt, int x, int z) {
        long h = seed ^ (salt * 0xD6E8FEB86659FD93L) ^ (x * 0x9E3779B97F4A7C15L) ^ (z * 0xC2B2AE3D27D4EB4FL);
        h = (h ^ (h >>> 30)) * 0xBF58476D1CE4E5B9L;
        h = (h ^ (h >>> 27)) * 0x94D049BB133111EBL;
        return h ^ (h >>> 31);
    }

    private static void trim(Map<Long, ?> map) {
        if (map.size() > CACHE_LIMIT) {
            map.clear();
        }
    }
}
