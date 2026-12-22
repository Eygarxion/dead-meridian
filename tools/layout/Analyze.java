import com.google.gson.JsonArray;
import com.google.gson.JsonElement;
import com.google.gson.JsonObject;
import com.google.gson.JsonParser;
import com.eygarxion.deadmeridian.world.structure.layout.Category;
import com.eygarxion.deadmeridian.world.structure.layout.Layer;
import com.eygarxion.deadmeridian.world.structure.layout.Layout;
import com.eygarxion.deadmeridian.world.structure.layout.LayoutSettings;
import com.eygarxion.deadmeridian.world.structure.layout.Profile;
import com.eygarxion.deadmeridian.world.structure.layout.Region;
import com.eygarxion.deadmeridian.world.structure.layout.RegionField;

import javax.imageio.ImageIO;
import java.awt.Color;
import java.awt.Graphics2D;
import java.awt.image.BufferedImage;
import java.io.File;
import java.io.PrintWriter;
import java.nio.file.Files;
import java.nio.file.Path;
import java.util.*;
import java.util.concurrent.ExecutorService;
import java.util.concurrent.Executors;
import java.util.concurrent.TimeUnit;

public class Analyze {
    record S(String id, String family, Category category, int x, int z, int extent, String loot, int radiation) {
    }

    static final int R = Integer.getInteger("radius", 8000);
    static final Path ROOT = Path.of(System.getProperty("root", "."));
    static final StringBuilder OUT = new StringBuilder();
    static final List<String> CSV = new ArrayList<>();

    public static void main(String[] args) throws Exception {
        long[] seeds = args.length > 0 ? Arrays.stream(args).mapToLong(Long::parseLong).toArray() : new long[]{1L, 42L, 20261205L, -7322517763L, 987654321L};
        List<Layer> layers = loadLayers();
        LayoutSettings settings = LayoutSettings.defaults();
        line("# Structure distribution analysis (candidate level)");
        line("Area: " + (2 * R) + " x " + (2 * R) + " blocks around 0,0. Biome, slope, water and jigsaw checks are NOT simulated: these are planned candidates, not generated structures.");
        line("Settings: built-in defaults (same as the default config).");
        settings.validate(layers).forEach(w -> line("- config warning: " + w));
        line("");
        Map<String, List<Double>> totalsNew = new TreeMap<>();
        Map<String, List<Double>> totalsOld = new TreeMap<>();
        for (long seed : seeds) {
            line("## Seed " + seed);
            Layout layout = new Layout(seed, layers, settings, List.of(professor(seed, layers)), null);
            long t0 = System.nanoTime();
            EnumMap<Layout.Verdict, Integer> verdicts = new EnumMap<>(Layout.Verdict.class);
            Map<String, EnumMap<Layout.Verdict, Integer>> byCategory = new TreeMap<>();
            List<S> planned = new ArrayList<>();
            int evaluated = 0;
            for (int li = 0; li < layers.size(); li++) {
                Layer l = layers.get(li);
                int span = l.spacing() * 16;
                for (int cx = Math.floorDiv(-R, span); cx <= Math.floorDiv(R, span); cx++) {
                    for (int cz = Math.floorDiv(-R, span); cz <= Math.floorDiv(R, span); cz++) {
                        Layout.Site raw = layout.raw(li, cx, cz);
                        if (raw == null || Math.abs(raw.x()) > R || Math.abs(raw.z()) > R) {
                            continue;
                        }
                        evaluated++;
                        Layout.Verdict v = layout.verdict(li, cx, cz);
                        verdicts.merge(v, 1, Integer::sum);
                        byCategory.computeIfAbsent(raw.category().key(), k -> new EnumMap<>(Layout.Verdict.class)).merge(v, 1, Integer::sum);
                        if (v == Layout.Verdict.PLANNED) {
                            Profile p = raw.profile();
                            planned.add(new S(raw.entry().id(), p.family(), p.category(), raw.x(), raw.z(), p.extent(), p.loot(), p.radiation()));
                        }
                    }
                }
            }
            double ms = (System.nanoTime() - t0) / 1e6;
            Layout.Site prof = layout.fixed().get(0);
            planned.add(new S(prof.entry().id(), "professor_zone", Category.STORY, prof.x(), prof.z(), prof.profile().extent(), "story", 0));
            line(String.format("Evaluated %d candidates in %.0f ms (%.3f ms per candidate, cold cache).", evaluated, ms, ms / Math.max(1, evaluated)));
            line("Verdicts: " + verdicts);
            byCategory.forEach((k, v) -> line("- " + k + ": " + v));
            line("");
            line("### New system");
            report(planned, totalsNew, seed, true);
            line("### Old system (same seed, previous structure sets)");
            report(old(seed), totalsOld, seed, false);
            map(seed, layout, planned, "new");
            map(seed, null, old(seed), "old");
            orderTest(seed, layers, settings);
            story(planned);
        }
        line("## Averages over all seeds");
        line("| Metric | Old | New |");
        line("|---|---|---|");
        for (String key : totalsNew.keySet()) {
            line(String.format("| %s | %.1f | %.1f |", key, avg(totalsOld.get(key)), avg(totalsNew.get(key))));
        }
        Files.writeString(ROOT.resolve("tools/layout/out/report.md"), OUT.toString());
        Files.write(ROOT.resolve("tools/layout/out/sites.csv"), CSV);
        System.out.println(OUT);
    }

    static double avg(List<Double> v) {
        return v == null ? Double.NaN : v.stream().mapToDouble(Double::doubleValue).average().orElse(Double.NaN);
    }

    static void line(String s) {
        OUT.append(s).append('\n');
    }

    static List<Layer> loadLayers() throws Exception {
        List<Layer> out = new ArrayList<>();
        for (String base : List.of("res/data/deadmeridian/worldgen", "buildings/res/data/deadmeridian/worldgen")) {
            File[] sets = ROOT.resolve(base + "/structure_set").toFile().listFiles();
            for (File f : sets) {
                JsonObject set = JsonParser.parseString(Files.readString(f.toPath())).getAsJsonObject();
                JsonObject pl = set.getAsJsonObject("placement");
                if (!pl.get("type").getAsString().equals("deadmeridian:distributed")) {
                    continue;
                }
                List<Layer.Entry> entries = new ArrayList<>();
                for (JsonElement e : set.getAsJsonArray("structures")) {
                    String id = e.getAsJsonObject().get("structure").getAsString();
                    int weight = e.getAsJsonObject().get("weight").getAsInt();
                    String name = id.substring(id.indexOf(':') + 1);
                    Path p = ROOT.resolve("res/data/deadmeridian/worldgen/structure/" + name + ".json");
                    if (!Files.exists(p)) {
                        p = ROOT.resolve("buildings/res/data/deadmeridian/worldgen/structure/" + name + ".json");
                    }
                    JsonObject d = JsonParser.parseString(Files.readString(p)).getAsJsonObject().getAsJsonObject("distribution");
                    entries.add(new Layer.Entry(id, weight, profile(d), id));
                }
                String id = "deadmeridian:" + f.getName().replace(".json", "");
                out.add(new Layer(id, pl.get("spacing").getAsInt(), pl.get("separation").getAsInt(), pl.get("salt").getAsInt(), entries));
            }
        }
        out.sort(Comparator.comparing(Layer::id));
        return out;
    }

    static Profile profile(JsonObject d) {
        List<Region> regions = new ArrayList<>();
        if (d.has("regions")) {
            for (JsonElement e : d.getAsJsonArray("regions")) {
                regions.add(Region.byKey(e.getAsString()));
            }
        }
        List<String> exempt = new ArrayList<>();
        if (d.has("exempt")) {
            for (JsonElement e : d.getAsJsonArray("exempt")) {
                exempt.add(e.getAsString());
            }
        }
        return new Profile(d.get("family").getAsString(), Category.byKey(d.get("category").getAsString()), str(d, "rarity", "common"),
                d.get("extent").getAsInt(), d.has("surface_extent") ? d.get("surface_extent").getAsInt() : 0, d.has("cost") ? d.get("cost").getAsDouble() : -1, d.has("family_spacing") ? d.get("family_spacing").getAsInt() : -1,
                str(d, "terrain", "normal"), regions, str(d, "loot", "none"), d.has("radiation") ? d.get("radiation").getAsInt() : 0,
                d.has("story") && d.get("story").getAsBoolean(), str(d, "boss", ""), d.has("variants") ? d.get("variants").getAsInt() : 1, exempt);
    }

    static String str(JsonObject d, String k, String def) {
        return d.has(k) ? d.get(k).getAsString() : def;
    }

    static Layout.Site professor(long seed, List<Layer> layers) throws Exception {
        JsonObject set = JsonParser.parseString(Files.readString(ROOT.resolve("res/data/deadmeridian/worldgen/structure_set/professor_zone.json"))).getAsJsonObject();
        JsonObject pl = set.getAsJsonObject("placement");
        int min = pl.get("min_distance").getAsInt(), max = pl.get("max_distance").getAsInt(), salt = pl.get("salt").getAsInt();
        Random random = new Random(seed ^ (long) salt * 341873128712L);
        double angle = random.nextDouble() * Math.PI * 2.0;
        double distance = min + random.nextDouble() * (max - min);
        int cx = (int) Math.floor(Math.cos(angle) * distance) >> 4, cz = (int) Math.floor(Math.sin(angle) * distance) >> 4;
        JsonObject d = JsonParser.parseString(Files.readString(ROOT.resolve("res/data/deadmeridian/worldgen/structure/professor_zone.json"))).getAsJsonObject().getAsJsonObject("distribution");
        return new Layout.Site(-1, cx, cz, new Layer.Entry("deadmeridian:professor_zone", 1, profile(d), "professor"), cx * 16 + 8, cz * 16 + 8, 64, Long.MAX_VALUE, 0.5);
    }

    record Old(String file, int spacing, int separation, int salt, String exclusion, int chunks) {
    }

    static List<S> old(long seed) throws Exception {
        Map<String, Profile> profiles = new HashMap<>();
        for (Layer l : loadLayers()) {
            for (Layer.Entry e : l.entries()) {
                profiles.put(e.id(), e.profile());
            }
        }
        Old[] sets = {new Old("res/data/deadmeridian/worldgen/structure_set/boss_sites.json", 40, 16, 61803397, null, 0),
                new Old("buildings/res/data/deadmeridian/worldgen/structure_set/sites.json", 14, 9, 30571942, "boss", 4),
                new Old("buildings/res/data/deadmeridian/worldgen/structure_set/safe_zones.json", 72, 32, 77104411, "sites", 2)};
        List<S> out = new ArrayList<>();
        for (Old o : sets) {
            JsonArray entries = JsonParser.parseString(Files.readString(ROOT.resolve(o.file))).getAsJsonObject().getAsJsonArray("structures");
            int span = o.spacing * 16;
            for (int cx = Math.floorDiv(-R, span); cx <= Math.floorDiv(R, span); cx++) {
                for (int cz = Math.floorDiv(-R, span); cz <= Math.floorDiv(R, span); cz++) {
                    int[] ch = Layer.candidateChunk(seed, o.spacing, o.separation, o.salt, cx, cz);
                    int x = ch[0] * 16 + 8, z = ch[1] * 16 + 8;
                    if (Math.abs(x) > R || Math.abs(z) > R) {
                        continue;
                    }
                    if (o.exclusion != null) {
                        Old other = o.exclusion.equals("boss") ? sets[0] : sets[1];
                        if (near(seed, other, ch[0], ch[1], o.chunks)) {
                            continue;
                        }
                    }
                    Random r = new Random(seed ^ (cx * 31L + cz) * 0x9E3779B97F4A7C15L ^ o.salt);
                    int total = 0;
                    for (JsonElement e : entries) {
                        total += e.getAsJsonObject().get("weight").getAsInt();
                    }
                    int roll = r.nextInt(total);
                    for (JsonElement e : entries) {
                        roll -= e.getAsJsonObject().get("weight").getAsInt();
                        if (roll < 0) {
                            String id = e.getAsJsonObject().get("structure").getAsString();
                            Profile p = profiles.get(id);
                            out.add(new S(id, p.family(), p.category(), x, z, p.extent(), p.loot(), p.radiation()));
                            break;
                        }
                    }
                }
            }
        }
        Layout.Site prof = professor(seed, null);
        out.add(new S("deadmeridian:professor_zone", "professor_zone", Category.STORY, prof.x(), prof.z(), 48, "story", 0));
        return out;
    }

    static boolean near(long seed, Old o, int chx, int chz, int chunks) {
        int cellX = Math.floorDiv(chx, o.spacing), cellZ = Math.floorDiv(chz, o.spacing);
        for (int a = -1; a <= 1; a++) {
            for (int b = -1; b <= 1; b++) {
                int[] c = Layer.candidateChunk(seed, o.spacing, o.separation, o.salt, cellX + a, cellZ + b);
                if (Math.abs(c[0] - chx) <= chunks && Math.abs(c[1] - chz) <= chunks) {
                    return true;
                }
            }
        }
        return false;
    }

    static void report(List<S> sites, Map<String, List<Double>> totals, long seed, boolean fresh) {
        double km2 = (2.0 * R / 1000) * (2.0 * R / 1000);
        Map<String, Integer> fam = new TreeMap<>();
        Map<String, Integer> cat = new TreeMap<>();
        for (S s : sites) {
            fam.merge(s.family, 1, Integer::sum);
            cat.merge(s.category.key(), 1, Integer::sum);
            if (fresh) {
                CSV.add(seed + "," + s.id + "," + s.family + "," + s.category.key() + "," + s.x + "," + s.z + "," + s.extent + "," + s.loot + "," + s.radiation);
            }
        }
        line(String.format("Total %d structures, %.2f per km². By category: %s", sites.size(), sites.size() / km2, cat));
        line("By family: " + fam);
        put(totals, "structures per km²", sites.size() / km2);
        List<Double> nn = new ArrayList<>();
        for (S a : sites) {
            double best = Double.MAX_VALUE;
            for (S b : sites) {
                if (a != b) {
                    best = Math.min(best, Math.hypot(a.x - b.x, a.z - b.z));
                }
            }
            nn.add(best);
        }
        line("Nearest structure (centre distance): " + stats(nn));
        put(totals, "nearest structure median (blocks)", pct(nn, 50));
        put(totals, "nearest structure p10 (blocks)", pct(nn, 10));
        Map<String, List<Double>> same = new TreeMap<>();
        for (S a : sites) {
            double best = Double.MAX_VALUE;
            for (S b : sites) {
                if (a != b && a.family.equals(b.family)) {
                    best = Math.min(best, Math.hypot(a.x - b.x, a.z - b.z));
                }
            }
            if (best < Double.MAX_VALUE) {
                same.computeIfAbsent(a.family, k -> new ArrayList<>()).add(best);
            }
        }
        line("Nearest same-family structure (min / median):");
        double worst = Double.MAX_VALUE;
        for (Map.Entry<String, List<Double>> e : same.entrySet()) {
            double min = Collections.min(e.getValue());
            worst = Math.min(worst, min);
            line(String.format("- %s: %.0f / %.0f", e.getKey(), min, pct(e.getValue(), 50)));
        }
        put(totals, "closest same-family pair (blocks)", worst);
        int overlaps = 0;
        double closeLarge = Double.MAX_VALUE;
        for (int i = 0; i < sites.size(); i++) {
            for (int j = i + 1; j < sites.size(); j++) {
                S a = sites.get(i), b = sites.get(j);
                int dx = Math.abs(a.x - b.x), dz = Math.abs(a.z - b.z);
                if (dx < a.extent + b.extent && dz < a.extent + b.extent) {
                    overlaps++;
                }
                if (big(a) && big(b)) {
                    closeLarge = Math.min(closeLarge, Math.max(0, Math.max(dx, dz) - a.extent - b.extent));
                }
            }
        }
        line("Possible footprint overlaps (if both generated at candidate centre): " + overlaps);
        line(String.format("Smallest edge gap between two large/boss/safe-zone/story structures: %.0f", closeLarge));
        put(totals, "footprint overlaps", overlaps);
        put(totals, "smallest large-large edge gap (blocks)", closeLarge);
        int view = 256, crowded3 = 0, crowded4 = 0, cells = 0;
        List<Double> empty = new ArrayList<>();
        for (int x = -R + view; x <= R - view; x += 128) {
            for (int z = -R + view; z <= R - view; z += 128) {
                int bigs = 0;
                double d = Double.MAX_VALUE;
                for (S s : sites) {
                    double dist = Math.hypot(s.x - x, s.z - z);
                    d = Math.min(d, dist);
                    if (dist <= view && s.category.priority >= Category.MEDIUM.priority) {
                        bigs++;
                    }
                }
                cells++;
                crowded3 += bigs >= 3 ? 1 : 0;
                crowded4 += bigs >= 4 ? 1 : 0;
                empty.add(d);
            }
        }
        line(String.format("View windows (radius %d) with 3+ medium-or-bigger structures: %.2f%%, with 4+: %.2f%%", view, 100.0 * crowded3 / cells, 100.0 * crowded4 / cells));
        line("Distance from any point to the nearest structure: " + stats(empty));
        long far500 = empty.stream().filter(d -> d > 500).count(), far1000 = empty.stream().filter(d -> d > 1000).count();
        line(String.format("Area farther than 500 blocks from any structure: %.1f%%, farther than 1000: %.1f%%", 100.0 * far500 / empty.size(), 100.0 * far1000 / empty.size()));
        put(totals, "view windows with 3+ medium+ (%)", 100.0 * crowded3 / cells);
        put(totals, "view windows with 4+ medium+ (%)", 100.0 * crowded4 / cells);
        put(totals, "area >500 blocks from a structure (%)", 100.0 * far500 / empty.size());
        put(totals, "area >1000 blocks from a structure (%)", 100.0 * far1000 / empty.size());
        put(totals, "largest empty distance p99 (blocks)", pct(empty, 99));
        routes(sites, totals);
        line("");
    }

    static boolean big(S s) {
        return s.category.priority >= Category.LARGE.priority;
    }

    static void routes(List<S> sites, Map<String, List<Double>> totals) {
        int length = Math.min(6000, R - 200), sight = 160;
        List<Double> perKm = new ArrayList<>(), gaps = new ArrayList<>(), chains = new ArrayList<>(), repeats = new ArrayList<>();
        StringBuilder sb = new StringBuilder();
        for (int dir = 0; dir < 8; dir++) {
            double a = dir * Math.PI / 4 + 0.3;
            List<double[]> hits = new ArrayList<>();
            for (S s : sites) {
                double along = s.x * Math.cos(a) + s.z * Math.sin(a);
                double across = Math.abs(-s.x * Math.sin(a) + s.z * Math.cos(a));
                if (along >= 0 && along <= length && across <= sight + s.extent) {
                    hits.add(new double[]{along, sites.indexOf(s)});
                }
            }
            hits.sort(Comparator.comparingDouble(h -> h[0]));
            double prev = 0, gap = 0;
            int chain = 0, best = 0, rep = 0;
            String last = "";
            for (double[] h : hits) {
                S s = sites.get((int) h[1]);
                gap = Math.max(gap, h[0] - prev);
                boolean loot = s.category != Category.STORY;
                chain = loot && h[0] - prev < 250 ? chain + 1 : 1;
                best = Math.max(best, chain);
                rep += s.family.equals(last) ? 1 : 0;
                last = s.family;
                prev = h[0];
            }
            gap = Math.max(gap, length - prev);
            perKm.add(hits.size() / (length / 1000.0));
            gaps.add(gap);
            chains.add((double) best);
            repeats.add((double) rep);
            sb.append(String.format("%d:%d/%.0f ", dir, hits.size(), gap));
        }
        line("Routes (8 directions, " + length + " blocks, seen within " + sight + " blocks): encounters/longest gap = " + sb);
        line(String.format("Route averages: %.1f structures per km, longest gap avg %.0f max %.0f, longest chain of structures <250 blocks apart avg %.1f, same family twice in a row %.1f per route",
                avg(perKm), avg(gaps), Collections.max(gaps), avg(chains), avg(repeats)));
        put(totals, "route structures per km", avg(perKm));
        put(totals, "route longest gap avg (blocks)", avg(gaps));
        put(totals, "route chain <250 apart avg", avg(chains));
        put(totals, "route same family in a row", avg(repeats));
    }

    static void story(List<S> planned) {
        Map<String, Double> nearest = new TreeMap<>();
        for (S s : planned) {
            if (s.category == Category.BOSS || s.category == Category.STORY) {
                nearest.merge(s.family, Math.hypot(s.x, s.z), Math::min);
            }
        }
        line("Story/boss reachability from spawn (nearest planned candidate, blocks): " + fmt(nearest));
        line("");
    }

    static String fmt(Map<String, Double> m) {
        StringBuilder sb = new StringBuilder();
        m.forEach((k, v) -> sb.append(k).append('=').append(Math.round(v)).append(' '));
        return sb.toString();
    }

    static void orderTest(long seed, List<Layer> layers, LayoutSettings settings) throws Exception {
        List<int[]> cells = new ArrayList<>();
        int r = 3000;
        for (int li = 0; li < layers.size(); li++) {
            int span = layers.get(li).spacing() * 16;
            for (int cx = Math.floorDiv(-r, span); cx <= Math.floorDiv(r, span); cx++) {
                for (int cz = Math.floorDiv(-r, span); cz <= Math.floorDiv(r, span); cz++) {
                    cells.add(new int[]{li, cx, cz});
                }
            }
        }
        Layout.Site prof = professor(seed, layers);
        Set<String> reference = null;
        boolean same = true;
        for (int run = 0; run < 4; run++) {
            Layout layout = new Layout(seed, layers, settings, List.of(prof), null);
            List<int[]> order = new ArrayList<>(cells);
            Collections.shuffle(order, new Random(run * 977L));
            Set<String> result = Collections.synchronizedSet(new TreeSet<>());
            if (run == 3) {
                ExecutorService pool = Executors.newFixedThreadPool(8);
                for (int[] c : order) {
                    pool.submit(() -> {
                        if (layout.verdict(c[0], c[1], c[2]) == Layout.Verdict.PLANNED) {
                            result.add(c[0] + ":" + c[1] + ":" + c[2]);
                        }
                    });
                }
                pool.shutdown();
                pool.awaitTermination(5, TimeUnit.MINUTES);
            } else {
                for (int[] c : order) {
                    if (layout.verdict(c[0], c[1], c[2]) == Layout.Verdict.PLANNED) {
                        result.add(c[0] + ":" + c[1] + ":" + c[2]);
                    }
                }
            }
            if (reference == null) {
                reference = result;
            } else {
                same &= reference.equals(result);
            }
        }
        line("Order independence (3 shuffled orders + 8 threads, " + cells.size() + " cells): " + (same ? "identical results" : "DIFFERENT RESULTS"));
    }

    static void map(long seed, Layout layout, List<S> sites, String tag) throws Exception {
        if (seed != 1L) {
            return;
        }
        int scale = 10, size = 2 * R / scale;
        BufferedImage img = new BufferedImage(size, size, BufferedImage.TYPE_INT_RGB);
        Graphics2D g = img.createGraphics();
        RegionField field = new RegionField(seed, LayoutSettings.defaults().regionScale());
        for (int px = 0; px < size; px += 4) {
            for (int pz = 0; pz < size; pz += 4) {
                Color c = new Color(70, 92, 62);
                if (layout != null) {
                    Region region = RegionField.region(field.value(px * scale - R, pz * scale - R));
                    c = switch (region) {
                        case WILDERNESS -> new Color(46, 70, 44);
                        case RURAL -> new Color(70, 92, 62);
                        case NORMAL -> new Color(96, 110, 80);
                        case DENSE -> new Color(124, 122, 96);
                    };
                }
                g.setColor(c);
                g.fillRect(px, pz, 4, 4);
            }
        }
        for (S s : sites) {
            g.setColor(switch (s.category) {
                case STORY -> Color.MAGENTA;
                case BOSS -> Color.RED;
                case SAFE_ZONE -> Color.CYAN;
                case LARGE -> Color.ORANGE;
                case MEDIUM -> Color.YELLOW;
                default -> Color.WHITE;
            });
            int w = Math.max(3, 2 * s.extent / scale);
            g.fillRect((s.x + R) / scale - w / 2, (s.z + R) / scale - w / 2, w, w);
        }
        g.setColor(Color.BLACK);
        g.drawLine(size / 2 - 6, size / 2, size / 2 + 6, size / 2);
        g.drawLine(size / 2, size / 2 - 6, size / 2, size / 2 + 6);
        ImageIO.write(img, "png", ROOT.resolve("tools/layout/out/map_seed1_" + tag + ".png").toFile());
    }

    static void put(Map<String, List<Double>> m, String k, double v) {
        m.computeIfAbsent(k, x -> new ArrayList<>()).add(v);
    }

    static double pct(List<Double> v, double p) {
        List<Double> s = new ArrayList<>(v);
        Collections.sort(s);
        return s.isEmpty() ? Double.NaN : s.get(Math.min(s.size() - 1, (int) Math.floor(p / 100.0 * s.size())));
    }

    static String stats(List<Double> v) {
        return String.format("mean %.0f, median %.0f, p10 %.0f, p90 %.0f, min %.0f, max %.0f", v.stream().mapToDouble(d -> d).average().orElse(0),
                pct(v, 50), pct(v, 10), pct(v, 90), Collections.min(v), Collections.max(v));
    }
}
