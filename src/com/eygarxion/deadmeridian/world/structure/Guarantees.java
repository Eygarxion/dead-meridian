package com.eygarxion.deadmeridian.world.structure;

import com.eygarxion.deadmeridian.world.city.CityPlacement;
import com.eygarxion.deadmeridian.world.city.CityPlan;
import com.eygarxion.deadmeridian.world.city.CityPlans;
import com.eygarxion.deadmeridian.world.structure.layout.Category;
import com.eygarxion.deadmeridian.world.structure.layout.Layer;
import com.eygarxion.deadmeridian.world.structure.layout.Layout;
import com.eygarxion.deadmeridian.world.structure.layout.Profile;
import com.mojang.logging.LogUtils;
import net.minecraft.core.HolderLookup;
import net.minecraft.core.registries.Registries;
import net.minecraft.nbt.CompoundTag;
import net.minecraft.nbt.ListTag;
import net.minecraft.nbt.Tag;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.world.level.ChunkPos;
import net.minecraft.world.level.Level;
import net.minecraft.world.level.chunk.ChunkGenerator;
import net.minecraft.world.level.levelgen.FlatLevelSource;
import net.minecraft.world.level.levelgen.RandomState;
import net.minecraft.world.level.levelgen.structure.BoundingBox;
import net.minecraft.world.level.levelgen.structure.Structure;
import net.minecraft.world.level.saveddata.SavedData;
import net.neoforged.neoforge.event.level.LevelEvent;
import org.slf4j.Logger;

import java.util.ArrayList;
import java.util.Comparator;
import java.util.LinkedHashMap;
import java.util.List;
import java.util.Map;
import java.util.Random;
import java.util.concurrent.atomic.AtomicInteger;

public final class Guarantees {
    private static final Logger LOGGER = LogUtils.getLogger();
    private static final int LIMIT = 7000;
    private static final int[][] PASSES = {{0, 120}, {4, 120}, {8, 200}, {12, 200}, {16, 200}};
    private static final int ANCHOR = 40;
    private static final int ANCHOR_TRIES = 24;
    private static final int ANCHOR_POOL = 600;
    private static final int BORDER = 8000;
    private static final int CITY_TRIES = 64;
    private static final double CITY_TARGET = 2500.0;
    private static final int HIGH_GROUND = 100;
    private static final int PEAK_GROUND = 160;
    private static final int SPAWN_CLEAR = 1000;
    private static final int CITY_STEP = 8;
    private static final int CITY_PICKS = 6;
    private static final int CITY_PROBE = 48;

    private record Pick(Layout.Site site, int ease) {
    }

    private record Option(int layer, Layer.Entry entry) {
    }

    private Guarantees() {
    }

    public static void prepare(LevelEvent.Load event) {
        if (!(event.getLevel() instanceof ServerLevel level) || level.dimension() != Level.OVERWORLD
                || level.getChunkSource().getGenerator() instanceof FlatLevelSource) {
            return;
        }
        Saved saved = level.getDataStorage().computeIfAbsent(new SavedData.Factory<>(Saved::new, Saved::load), "deadmeridian_guaranteed_sites");
        CityPlacement placement = cityPlacement(level);
        for (long city : saved.cities) {
            if (placement != null) {
                placement.move(level.getSeed(), new ChunkPos(city));
            }
            CityPlans.force(level.getSeed(), new ChunkPos(city));
        }
        for (long city : saved.hardCities) {
            CityPlans.forceHard(level.getSeed(), new ChunkPos(city));
        }
        if (!saved.done) {
            saved.done = true;
            if (level.getGameTime() == 0) {
                long started = System.nanoTime();
                try {
                    ChunkPos city = city(level);
                    if (city != null) {
                        saved.cities.add(city.toLong());
                        if (CityPlans.hard(level.getSeed(), city)) {
                            saved.hardCities.add(city.toLong());
                        }
                    }
                    saved.sites.addAll(search(level));
                } catch (RuntimeException e) {
                    LOGGER.error("[structures] Guaranteed site search failed", e);
                }
                LOGGER.info("[structures] Guaranteed sites: {} found in {} ms", saved.sites.size(), (System.nanoTime() - started) / 1_000_000);
            }
            saved.setDirty();
        }
        Distribution.guarantees(level.getSeed(), saved.sites);
    }

    private static List<Distribution.Guarantee> search(ServerLevel level) {
        ChunkGenerator generator = level.getChunkSource().getGenerator();
        RandomState random = level.getChunkSource().randomState();
        long seed = level.getSeed();
        Distribution.guarantees(seed, List.of());
        Layout layout = Distribution.layout(level.registryAccess(), generator, random, seed);
        Map<String, List<Option>> families = new LinkedHashMap<>();
        for (int i = 0; i < layout.layers().size(); i++) {
            for (Layer.Entry entry : layout.layers().get(i).entries()) {
                if (entry.profile().category() == Category.MICRO || entry.profile().exempt("guarantee")) {
                    continue;
                }
                families.computeIfAbsent(entry.profile().family(), f -> new ArrayList<>()).add(new Option(i, entry));
            }
        }
        List<Map.Entry<String, List<Option>>> order = new ArrayList<>(families.entrySet());
        order.sort(Comparator.comparing((Map.Entry<String, List<Option>> e) -> !e.getValue().get(0).entry().profile().story())
                .thenComparingInt(e -> -e.getValue().get(0).entry().profile().category().priority)
                .thenComparingInt(e -> -e.getValue().get(0).entry().profile().extent()).thenComparing(Map.Entry::getKey));
        List<Layout.Site> taken = new ArrayList<>(layout.fixed());
        List<Distribution.Guarantee> found = new ArrayList<>();
        for (Map.Entry<String, List<Option>> family : order) {
            for (Option option : family.getValue()) {
                Random dice = new Random(seed ^ option.entry().id().hashCode() * 0x9E3779B97F4A7C15L);
                Pick pick = place(level, generator, random, seed, layout, option, taken, dice);
                if (pick == null) {
                    LOGGER.warn("[structures] No guaranteed site found for {}", option.entry().id());
                    continue;
                }
                Layout.Site site = pick.site();
                taken.add(site);
                found.add(new Distribution.Guarantee(layout.layers().get(option.layer()).id(), site.cellX(), site.cellZ(), option.entry().id(),
                        pick.ease()));
                LOGGER.info("[structures] Guaranteed {} at {} {} (ease {})", option.entry().id(), site.x(), site.z(), pick.ease());
            }
        }
        return found;
    }

    private static CityPlacement cityPlacement(ServerLevel level) {
        var set = level.registryAccess().registryOrThrow(Registries.STRUCTURE_SET).get(CityPlans.SET);
        return set != null && set.placement() instanceof CityPlacement placement ? placement : null;
    }

    private static ChunkPos city(ServerLevel level) {
        Structure city = level.registryAccess().registryOrThrow(Registries.STRUCTURE).get(CityPlans.CITY);
        CityPlacement placement = cityPlacement(level);
        if (city == null || placement == null) {
            return null;
        }
        ChunkGenerator generator = level.getChunkSource().getGenerator();
        RandomState random = level.getChunkSource().randomState();
        long seed = level.getSeed();
        int reach = (CityPlan.DISTRICT * CityPlan.DISTRICT_REACH
                + CityPlan.DISTRICT) * 16;
        int limit = BORDER - reach;
        int spacing = placement.spacing();
        List<ChunkPos> centers = new ArrayList<>();
        for (int rx = Math.floorDiv(-limit >> 4, spacing) - 1; rx <= Math.floorDiv(limit >> 4, spacing) + 1; rx++) {
            for (int rz = Math.floorDiv(-limit >> 4, spacing) - 1; rz <= Math.floorDiv(limit >> 4, spacing) + 1; rz++) {
                ChunkPos center = placement.getPotentialStructureChunk(seed, rx * spacing, rz * spacing);
                if (Math.abs(center.getMiddleBlockX()) <= limit && Math.abs(center.getMiddleBlockZ()) <= limit) {
                    centers.add(center);
                }
            }
        }
        centers.sort(Comparator.comparingDouble(c -> Math.abs(Math.hypot(c.getMiddleBlockX(), c.getMiddleBlockZ()) - CITY_TARGET)));
        int checked = 0;
        for (ChunkPos center : centers) {
            if (checked >= CITY_TRIES || !CityPlans.likely(seed, center)) {
                continue;
            }
            checked++;
            if (CityPlans.get(seed, center, generator, random, level, city.biomes(), level.registryAccess()).valid) {
                LOGGER.info("[structures] City inside the border at {} {}", center.getMiddleBlockX(), center.getMiddleBlockZ());
                return null;
            }
        }
        int tries = 0;
        for (ChunkPos center : centers) {
            tries++;
            CityPlans.force(seed, center);
            if (CityPlans.get(seed, center, generator, random, level, city.biomes(), level.registryAccess()).valid) {
                LOGGER.info("[structures] Guaranteed city at {} {}", center.getMiddleBlockX(), center.getMiddleBlockZ());
                return center;
            }
            CityPlans.forget(seed, center);
        }
        for (ChunkPos grid : centers) {
            for (ChunkPos center : flattest(level, placement, grid, limit)) {
                tries++;
                placement.move(seed, center);
                CityPlans.force(seed, center);
                if (CityPlans.get(seed, center, generator, random, level, city.biomes(), level.registryAccess()).valid) {
                    LOGGER.info("[structures] Guaranteed city at {} {} (moved off the grid point)", center.getMiddleBlockX(),
                            center.getMiddleBlockZ());
                    return center;
                }
                CityPlans.forget(seed, center);
                placement.unmove(seed, center);
            }
        }
        for (ChunkPos grid : centers) {
            for (ChunkPos center : flattest(level, placement, grid, limit)) {
                tries++;
                placement.move(seed, center);
                CityPlans.forceHard(seed, center);
                if (CityPlans.get(seed, center, generator, random, level, city.biomes(), level.registryAccess()).valid) {
                    LOGGER.info("[structures] Guaranteed city at {} {} (rough ground, terrain reshaped)", center.getMiddleBlockX(),
                            center.getMiddleBlockZ());
                    return center;
                }
                CityPlans.forget(seed, center);
                placement.unmove(seed, center);
            }
        }
        LOGGER.warn("[structures] No city site found inside the border ({} candidates, {} forced)", centers.size(), tries);
        return null;
    }

    private static List<ChunkPos> flattest(ServerLevel level, CityPlacement placement, ChunkPos grid, int limit) {
        ChunkGenerator generator = level.getChunkSource().getGenerator();
        RandomState random = level.getChunkSource().randomState();
        int spacing = placement.spacing();
        int fromX = Math.floorDiv(grid.x, spacing) * spacing;
        int fromZ = Math.floorDiv(grid.z, spacing) * spacing;
        List<ChunkPos> spots = new ArrayList<>();
        for (int cx = fromX; cx < fromX + spacing - placement.separation(); cx += CITY_STEP) {
            for (int cz = fromZ; cz < fromZ + spacing - placement.separation(); cz += CITY_STEP) {
                ChunkPos spot = new ChunkPos(cx, cz);
                if (Math.abs(spot.getMiddleBlockX()) <= limit && Math.abs(spot.getMiddleBlockZ()) <= limit) {
                    spots.add(spot);
                }
            }
        }
        List<long[]> scored = new ArrayList<>(Crew.map(spots.size(), i -> {
            ChunkPos spot = spots.get(i);
            int wet = 0;
            int low = Integer.MAX_VALUE;
            int high = Integer.MIN_VALUE;
            for (int dx = -3; dx <= 3; dx++) {
                for (int dz = -3; dz <= 3; dz++) {
                    int x = spot.getMiddleBlockX() + dx * CITY_PROBE;
                    int z = spot.getMiddleBlockZ() + dz * CITY_PROBE;
                    if (TerrainCache.dry(generator, x, z, level, random) == TerrainCache.WET) {
                        wet++;
                    }
                    int top = Math.max(TerrainCache.top(generator, x, z, level, random), generator.getSeaLevel());
                    low = Math.min(low, top);
                    high = Math.max(high, top);
                }
            }
            return new long[]{wet * 1000L + (high - low), i};
        }));
        scored.sort(Comparator.comparingLong(a -> a[0]));
        List<ChunkPos> best = new ArrayList<>();
        for (int i = 0; i < Math.min(CITY_PICKS, scored.size()); i++) {
            best.add(spots.get((int) scored.get(i)[1]));
        }
        return best;
    }

    private static Pick anchor(ServerLevel level, ChunkGenerator generator, RandomState random, long seed, Layout layout, Option option,
            List<Layout.Site> open, Structure structure) {
        FlatJigsawStructure.Ground ground = FlatJigsawStructure.terrain(level.registryAccess(), generator, random, seed, level, structure.biomes());
        int half = option.entry().profile().surfaceExtent();
        List<long[]> scored = new ArrayList<>(Crew.map(Math.min(open.size(), ANCHOR_POOL), i -> {
            Layout.Site site = open.get(i);
            int wet = 0;
            int low = Integer.MAX_VALUE;
            int high = Integer.MIN_VALUE;
            for (int dx = -half; dx <= half; dx += 32) {
                for (int dz = -half; dz <= half; dz += 32) {
                    if (ground.dry(site.x() + dx, site.z() + dz) == TerrainCache.WET) {
                        wet++;
                    }
                    int top = Math.max(ground.top(site.x() + dx, site.z() + dz), generator.getSeaLevel());
                    low = Math.min(low, top);
                    high = Math.max(high, top);
                }
            }
            return new long[]{wet * 1000L + (high - low), i, wet};
        }));
        scored.sort(Comparator.comparingLong(a -> a[0]));
        List<Pick> tries = new ArrayList<>();
        for (int i = 0; i < Math.min(scored.size(), ANCHOR_TRIES); i++) {
            tries.add(new Pick(open.get((int) scored.get(i)[1]), scored.get(i)[2] > 0 ? ANCHOR + FlatJigsawStructure.SOAK : ANCHOR));
        }
        for (int ceiling : new int[]{HIGH_GROUND, PEAK_GROUND, Integer.MAX_VALUE}) {
            Pick pick = first(level, generator, random, seed, layout, structure, tries, false, ceiling, new AtomicInteger());
            if (pick != null) {
                return pick;
            }
        }
        return null;
    }

    private static Pick first(ServerLevel level, ChunkGenerator generator, RandomState random, long seed, Layout layout, Structure structure,
            List<Pick> picks, boolean survey, int ceiling, AtomicInteger grounded) {
        for (int from = 0; from < picks.size(); from += Crew.WIDTH) {
            List<Pick> group = picks.subList(from, Math.min(picks.size(), from + Crew.WIDTH));
            AtomicInteger best = new AtomicInteger(Integer.MAX_VALUE);
            Crew.each(group.size(), i -> {
                Pick pick = group.get(i);
                if (best.get() < i || survey && !fits(layout, pick)) {
                    return;
                }
                grounded.incrementAndGet();
                layout.force(pick.site(), pick.ease());
                Structure.GenerationContext context = new Structure.GenerationContext(level.registryAccess(), generator, generator.getBiomeSource(),
                        random, level.getServer().getStructureManager(), seed, new ChunkPos(pick.site().x() >> 4, pick.site().z() >> 4), level,
                        structure.biomes()::contains);
                if (structure.findValidGenerationPoint(context).filter(stub -> stub.position().getY() <= ceiling).isPresent()) {
                    best.accumulateAndGet(i, Math::min);
                }
            });
            for (int i = 0; i < group.size(); i++) {
                if (i != best.get()) {
                    layout.release(group.get(i).site());
                }
            }
            if (best.get() != Integer.MAX_VALUE) {
                return group.get(best.get());
            }
        }
        return null;
    }

    private static boolean fits(Layout layout, Pick pick) {
        FlatJigsawStructure.ease(pick.ease());
        try {
            return layout.groundFits(pick.site());
        } finally {
            FlatJigsawStructure.ease(0);
        }
    }

    private static Pick place(ServerLevel level, ChunkGenerator generator, RandomState random, long seed, Layout layout, Option option,
                                     List<Layout.Site> taken, Random dice) {
        Profile profile = option.entry().profile();
        Layer layer = layout.layers().get(option.layer());
        int limit = LIMIT - profile.extent();
        int priority = profile.category().priority;
        int near = priority >= Category.BOSS.priority ? 2000 : priority >= Category.LARGE.priority ? 1000 : 400;
        int far = priority >= Category.BOSS.priority ? 5500 : priority >= Category.LARGE.priority ? 4500 : 3500;
        double angle = dice.nextDouble() * Math.PI * 2.0;
        double distance = near + dice.nextDouble() * (far - near);
        double targetX = Math.max(-limit, Math.min(limit, Math.cos(angle) * distance));
        double targetZ = Math.max(-limit, Math.min(limit, Math.sin(angle) * distance));
        int span = layer.spacing() * 16;
        List<Layout.Site> sites = new ArrayList<>();
        for (int cx = Math.floorDiv(-limit, span); cx <= Math.floorDiv(limit, span); cx++) {
            for (int cz = Math.floorDiv(-limit, span); cz <= Math.floorDiv(limit, span); cz++) {
                Layout.Site site = layout.tentative(option.layer(), cx, cz, option.entry());
                if (Math.abs(site.x()) <= limit && Math.abs(site.z()) <= limit) {
                    sites.add(site);
                }
            }
        }
        boolean boss = priority >= Category.BOSS.priority;
        sites.sort(Comparator.comparing((Layout.Site s) -> boss && Math.hypot(s.x(), s.z()) < SPAWN_CLEAR)
                .thenComparingDouble(s -> Math.hypot(s.x() - targetX, s.z() - targetZ)));
        Structure structure = (Structure) option.entry().handle();
        List<Boolean> suits = Crew.map(sites.size(),
                i -> taken.stream().noneMatch(other -> layout.clashes(sites.get(i), other)) && layout.biomeFits(sites.get(i)));
        List<Layout.Site> open = new ArrayList<>();
        for (int i = 0; i < sites.size(); i++) {
            if (suits.get(i)) {
                open.add(sites.get(i));
            }
        }
        AtomicInteger grounded = new AtomicInteger();
        for (int[] pass : PASSES) {
            List<Pick> picks = new ArrayList<>();
            for (Layout.Site site : open.subList(0, Math.min(open.size(), pass[1]))) {
                picks.add(new Pick(site, pass[0]));
            }
            Pick pick = first(level, generator, random, seed, layout, structure, picks, true, HIGH_GROUND, grounded);
            if (pick != null) {
                return pick;
            }
        }
        Pick anchor = anchor(level, generator, random, seed, layout, option, open, structure);
        if (anchor != null) {
            return anchor;
        }
        Pick reshaped = reshape(level, generator, random, seed, layout, option, sites, taken, structure, boss);
        if (reshaped != null) {
            LOGGER.info("[structures] {} found no fitting ground; placing it on the least rough site and reshaping the terrain", option.entry().id());
            return reshaped;
        }
        LOGGER.warn("[structures] {}: {} cells, {} open, {} passed ground but failed generation", option.entry().id(), sites.size(), open.size(),
                grounded.get());
        return null;
    }

    private static Pick reshape(ServerLevel level, ChunkGenerator generator, RandomState random, long seed, Layout layout, Option option,
            List<Layout.Site> sites, List<Layout.Site> taken, Structure structure, boolean boss) {
        FlatJigsawStructure.Ground ground = FlatJigsawStructure.terrain(level.registryAccess(), generator, random, seed, level, structure.biomes());
        int half = option.entry().profile().surfaceExtent();
        int extent = option.entry().profile().extent();
        List<Layout.Site> pool = sites.subList(0, Math.min(sites.size(), ANCHOR_POOL));
        List<long[]> scored = new ArrayList<>(Crew.map(pool.size(), i -> {
            Layout.Site site = pool.get(i);
            if (taken.stream().anyMatch(other -> layout.clashes(site, other))
                    || ground.city(new BoundingBox(site.x() - extent, 0, site.z() - extent, site.x() + extent, 0, site.z() + extent))) {
                return new long[]{Long.MAX_VALUE, i};
            }
            int wet = 0;
            int low = Integer.MAX_VALUE;
            int high = Integer.MIN_VALUE;
            for (int dx = -half; dx <= half; dx += 32) {
                for (int dz = -half; dz <= half; dz += 32) {
                    if (ground.dry(site.x() + dx, site.z() + dz) == TerrainCache.WET) {
                        wet++;
                    }
                    int top = Math.max(ground.top(site.x() + dx, site.z() + dz), generator.getSeaLevel());
                    low = Math.min(low, top);
                    high = Math.max(high, top);
                }
            }
            long spawn = boss && Math.hypot(site.x(), site.z()) < SPAWN_CLEAR ? 1L << 40 : 0L;
            return new long[]{spawn + wet * 1000L + (high - low), i};
        }));
        scored.sort(Comparator.comparingLong(a -> a[0]));
        List<Pick> tries = new ArrayList<>();
        for (int i = 0; i < Math.min(scored.size(), ANCHOR_TRIES) && scored.get(i)[0] != Long.MAX_VALUE; i++) {
            tries.add(new Pick(pool.get((int) scored.get(i)[1]), FlatJigsawStructure.FORCE));
        }
        return first(level, generator, random, seed, layout, structure, tries, false, Integer.MAX_VALUE, new AtomicInteger());
    }

    private static final class Saved extends SavedData {
        private boolean done;
        private final List<Distribution.Guarantee> sites = new ArrayList<>();
        private final List<Long> cities = new ArrayList<>();
        private final List<Long> hardCities = new ArrayList<>();

        private static Saved load(CompoundTag tag, HolderLookup.Provider registries) {
            Saved saved = new Saved();
            saved.done = tag.getBoolean("done");
            for (long city : tag.getLongArray("cities")) {
                saved.cities.add(city);
            }
            for (long city : tag.getLongArray("hard_cities")) {
                saved.hardCities.add(city);
            }
            ListTag list = tag.getList("sites", Tag.TAG_COMPOUND);
            for (int i = 0; i < list.size(); i++) {
                CompoundTag entry = list.getCompound(i);
                saved.sites.add(new Distribution.Guarantee(Relocated.id(entry.getString("layer")), entry.getInt("x"), entry.getInt("z"),
                        Relocated.id(entry.getString("structure")), entry.getInt("ease")));
            }
            return saved;
        }

        @Override
        public CompoundTag save(CompoundTag tag, HolderLookup.Provider registries) {
            tag.putBoolean("done", done);
            tag.putLongArray("cities", cities.stream().mapToLong(Long::longValue).toArray());
            tag.putLongArray("hard_cities", hardCities.stream().mapToLong(Long::longValue).toArray());
            ListTag list = new ListTag();
            for (Distribution.Guarantee site : sites) {
                CompoundTag entry = new CompoundTag();
                entry.putString("layer", site.layer());
                entry.putInt("x", site.cellX());
                entry.putInt("z", site.cellZ());
                entry.putString("structure", site.structure());
                entry.putInt("ease", site.ease());
                list.add(entry);
            }
            tag.put("sites", list);
            return tag;
        }
    }
}
