package com.eygarxion.deadmeridian.world.structure;

import com.eygarxion.deadmeridian.DeadMeridian;
import com.eygarxion.deadmeridian.world.structure.layout.Category;
import com.eygarxion.deadmeridian.world.structure.layout.Layer;
import com.eygarxion.deadmeridian.world.structure.layout.Layout;
import com.eygarxion.deadmeridian.world.structure.layout.LayoutSettings;
import com.eygarxion.deadmeridian.world.structure.layout.Profile;
import com.eygarxion.deadmeridian.world.structure.layout.Region;
import com.mojang.logging.LogUtils;
import com.mojang.serialization.Codec;
import com.mojang.serialization.DataResult;
import com.mojang.serialization.codecs.RecordCodecBuilder;
import net.minecraft.core.Holder;
import net.minecraft.core.QuartPos;
import net.minecraft.core.Registry;
import net.minecraft.core.RegistryAccess;
import net.minecraft.core.registries.Registries;
import net.minecraft.resources.ResourceKey;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.tags.TagKey;
import net.minecraft.world.level.ChunkPos;
import net.minecraft.world.level.LevelHeightAccessor;
import net.minecraft.world.level.biome.Biome;
import net.minecraft.world.level.chunk.ChunkGenerator;
import net.minecraft.world.level.levelgen.RandomState;
import net.minecraft.world.level.levelgen.structure.BoundingBox;
import net.minecraft.world.level.levelgen.structure.Structure;
import net.minecraft.world.level.levelgen.structure.StructureSet;
import org.slf4j.Logger;

import java.util.ArrayList;
import java.util.Collections;
import java.util.List;
import java.util.Map;
import java.util.Set;
import java.util.WeakHashMap;
import java.util.concurrent.ConcurrentHashMap;
import java.util.concurrent.atomic.AtomicLong;

public final class Distribution {
    public static final Codec<Profile> PROFILE_CODEC = RecordCodecBuilder.create(instance -> instance.group(
            Codec.STRING.fieldOf("family").forGetter(Profile::family),
            Codec.STRING.xmap(Category::byKey, Category::key).fieldOf("category").forGetter(Profile::category),
            Codec.STRING.optionalFieldOf("rarity", "common").forGetter(Profile::rarity),
            Codec.intRange(1, 512).fieldOf("extent").forGetter(Profile::extent),
            Codec.intRange(0, 512).optionalFieldOf("surface_extent", 0).forGetter(Profile::surface),
            Codec.doubleRange(-1, 100).optionalFieldOf("cost", -1.0).forGetter(Profile::cost),
            Codec.intRange(-1, 20000).optionalFieldOf("family_spacing", -1).forGetter(Profile::familySpacing),
            Codec.STRING.validate(t -> Profile.TERRAINS.contains(t) ? DataResult.success(t)
                    : DataResult.error(() -> "Unknown terrain profile " + t)).optionalFieldOf("terrain", "normal").forGetter(Profile::terrain),
            Codec.STRING.xmap(Region::byKey, Region::key).listOf().optionalFieldOf("regions", List.of()).forGetter(Profile::regions),
            Codec.STRING.optionalFieldOf("loot", "none").forGetter(Profile::loot),
            Codec.intRange(0, 3).optionalFieldOf("radiation", 0).forGetter(Profile::radiation),
            Codec.BOOL.optionalFieldOf("story", false).forGetter(Profile::story),
            Codec.STRING.optionalFieldOf("boss", "").forGetter(Profile::boss),
            Codec.intRange(1, 1000).optionalFieldOf("variants", 1).forGetter(Profile::variants),
            Codec.STRING.listOf().optionalFieldOf("exempt", List.of()).forGetter(Profile::exempt)
    ).apply(instance, Profile::new));

    public record Admission(boolean managed, Layout layout, Layout.Site site) {
        public static final Admission UNMANAGED = new Admission(false, null, null);
    }

    private record Cached(long seed, RegistryAccess registries, LayoutSettings settings, Layout layout) {
    }

    private static final Logger LOGGER = LogUtils.getLogger();
    private static final int PROFESSOR_SLACK = 64;
    private static final Map<ChunkGenerator, Cached> LAYOUTS = Collections.synchronizedMap(new WeakHashMap<>());
    private static final Set<String> WARNED = ConcurrentHashMap.newKeySet();

    private static final AtomicLong CHECKS = new AtomicLong();
    private static final AtomicLong CHECK_NANOS = new AtomicLong();
    private static final AtomicLong LAST_REPORT = new AtomicLong();

    public record Guarantee(String layer, int cellX, int cellZ, String structure, int ease) {
    }

    private static final Map<Long, List<Guarantee>> GUARANTEES = new ConcurrentHashMap<>();
    private static final TagKey<Biome> CAVES = TagKey.create(Registries.BIOME, ResourceLocation.fromNamespaceAndPath("c", "is_cave"));

    private Distribution() {
    }

    public static void guarantees(long seed, List<Guarantee> list) {
        GUARANTEES.put(seed, List.copyOf(list));
        invalidate();
    }

    public static Holder<Biome> surfaceBiome(ChunkGenerator generator, RandomState random, LevelHeightAccessor heights, int x, int z) {
        int top = TerrainCache.top(generator, x, z, heights, random);
        if (top > generator.getSeaLevel() + 8) {
            Holder<Biome> biome = generator.getBiomeSource().getNoiseBiome(QuartPos.fromBlock(x), QuartPos.fromBlock(top - 2),
                    QuartPos.fromBlock(z), random.sampler());
            if (!underground(biome)) {
                return biome;
            }
        }
        return surfaceBiome(generator, random, x, z);
    }

    public static Holder<Biome> surfaceBiome(ChunkGenerator generator, RandomState random, int x, int z) {
        int y = generator.getSeaLevel() + 8;
        Holder<Biome> biome = generator.getBiomeSource().getNoiseBiome(QuartPos.fromBlock(x), QuartPos.fromBlock(y), QuartPos.fromBlock(z),
                random.sampler());
        for (int lift = 64; lift <= 192 && underground(biome); lift += 64) {
            biome = generator.getBiomeSource().getNoiseBiome(QuartPos.fromBlock(x), QuartPos.fromBlock(y + lift), QuartPos.fromBlock(z),
                    random.sampler());
        }
        return biome;
    }

    private static boolean underground(Holder<Biome> biome) {
        if (biome.is(CAVES)) {
            return true;
        }
        String path = biome.unwrapKey().map(key -> key.location().getPath()).orElse("");
        return path.contains("cave") || path.equals("deep_dark");
    }

    private static void report(long nanos) {
        long count = CHECKS.incrementAndGet();
        long total = CHECK_NANOS.addAndGet(nanos);
        long now = System.nanoTime();
        long last = LAST_REPORT.get();
        if (now - last > 20_000_000_000L && LAST_REPORT.compareAndSet(last, now)) {
            LOGGER.info("[structures] terrain pre-checks so far: {} in {} ms", count, total / 1_000_000L);
        }
    }

    public static void invalidate() {
        LAYOUTS.clear();
    }

    public static Layout layout(RegistryAccess registries, ChunkGenerator generator, RandomState random, long seed) {
        LayoutSettings settings = StructureConfig.settings();
        Cached cached = LAYOUTS.get(generator);
        if (cached != null && cached.seed() == seed && cached.registries() == registries && cached.settings() == settings) {
            return cached.layout();
        }
        Layout layout = build(registries, generator, random, seed, settings);
        LAYOUTS.put(generator, new Cached(seed, registries, settings, layout));
        return layout;
    }

    public static Admission admit(Structure.GenerationContext context, Structure structure) {
        Layout layout = layout(context.registryAccess(), context.chunkGenerator(), context.randomState(), context.seed());
        List<Layer> layers = layout.layers();
        for (int i = 0; i < layers.size(); i++) {
            for (Layer.Entry entry : layers.get(i).entries()) {
                if (entry.handle() == structure) {
                    ChunkPos chunk = context.chunkPos();
                    Layout.Site site = layout.siteAtChunk(i, chunk.x, chunk.z);
                    return new Admission(true, layout, site != null && site.entry().handle() == structure ? site : null);
                }
            }
        }
        return Admission.UNMANAGED;
    }

    public static boolean fits(Admission admission, BoundingBox box) {
        Layout.Site site = admission.site();
        int half = admission.layout().half(site) - admission.layout().settings().padding();
        boolean inside = box.minX() >= site.x() - half && box.maxX() <= site.x() + half && box.minZ() >= site.z() - half
                && box.maxZ() <= site.z() + half;
        if (!inside && WARNED.add(site.entry().id())) {
            LOGGER.warn("[structures] {} is larger than its distribution extent {}; raise \"extent\" in its structure file", site.entry().id(),
                    site.profile().extent());
        }
        return inside;
    }

    public static Layout.Site professor(RegistryAccess registries, ChunkGenerator generator, RandomState random, long seed) {
        List<Layout.Site> fixed = layout(registries, generator, random, seed).fixed();
        return fixed.isEmpty() ? null : fixed.get(0);
    }

    private static Layout build(RegistryAccess registries, ChunkGenerator generator, RandomState random, long seed, LayoutSettings settings) {
        Registry<StructureSet> sets = registries.registryOrThrow(Registries.STRUCTURE_SET);
        List<Layer> layers = new ArrayList<>();
        List<Layout.Site> fixed = new ArrayList<>();
        for (Map.Entry<ResourceKey<StructureSet>, StructureSet> set : sets.entrySet()) {
            String id = set.getKey().location().toString();
            if (set.getValue().placement() instanceof UniquePlacement unique && id.equals(DeadMeridian.id("professor_zone").toString())) {
                fixed.add(professorSite(unique, set.getValue(), generator, random, seed));
                continue;
            }
            if (!(set.getValue().placement() instanceof DistributedPlacement placement)) {
                continue;
            }
            List<Layer.Entry> entries = new ArrayList<>();
            for (StructureSet.StructureSelectionEntry selection : set.getValue().structures()) {
                Holder<Structure> holder = selection.structure();
                String structureId = holder.unwrapKey().map(k -> k.location().toString()).orElse("?");
                if (holder.value() instanceof Distributed planned && planned.profile().isPresent()) {
                    entries.add(new Layer.Entry(structureId, selection.weight(), planned.profile().get(), holder.value()));
                } else {
                    LOGGER.warn("[structures] {} in distributed set {} has no distribution profile and will not generate", structureId, id);
                }
            }
            if (!entries.isEmpty()) {
                layers.add(new Layer(id, placement.spacing(), placement.separation(), placement.salt(), entries));
            }
        }
        layers.sort((a, b) -> a.id().compareTo(b.id()));
        settings.validate(layers).forEach(w -> LOGGER.warn("[structures] {}", w));
        LevelHeightAccessor heights = LevelHeightAccessor.create(generator.getMinY(), generator.getGenDepth());
        Layout.Terrain terrain = new Layout.Terrain() {
            @Override
            public boolean biome(Layer.Entry entry, int x, int z) {
                return ((Structure) entry.handle()).biomes().contains(surfaceBiome(generator, random, heights, x, z));
            }

            @Override
            public boolean ground(Layer.Entry entry, int x, int z) {
                Distributed structure = (Distributed) entry.handle();
                long started = System.nanoTime();
                boolean fits = structure.siteFits(registries, generator, random, seed, heights, x, z);
                report(System.nanoTime() - started);
                return fits;
            }
        };
        Layout layout = new Layout(seed, layers, settings, fixed, terrain);
        for (Guarantee guarantee : GUARANTEES.getOrDefault(seed, List.of())) {
            for (int i = 0; i < layers.size(); i++) {
                if (!layers.get(i).id().equals(guarantee.layer())) {
                    continue;
                }
                for (Layer.Entry entry : layers.get(i).entries()) {
                    if (entry.id().equals(guarantee.structure())) {
                        layout.force(layout.tentative(i, guarantee.cellX(), guarantee.cellZ(), entry), guarantee.ease());
                    }
                }
            }
        }
        return layout;
    }

    private static Layout.Site professorSite(UniquePlacement placement, StructureSet set, ChunkGenerator generator, RandomState random, long seed) {
        ChunkPos chunk = placement.target(seed, generator, random);
        Structure structure = set.structures().get(0).structure().value();
        Profile profile = structure instanceof FlatJigsawStructure flat && flat.profile().isPresent() ? flat.profile().get()
                : new Profile("professor_zone", Category.STORY, "unique", 48, 0, 0, 0, "any", List.of(), "story", 0, true, "", 1, List.of());
        Layer.Entry entry = new Layer.Entry(DeadMeridian.id("professor_zone").toString(), 1, profile, structure);
        return new Layout.Site(-1, chunk.x, chunk.z, entry, chunk.getMiddleBlockX(), chunk.getMiddleBlockZ(), PROFESSOR_SLACK, Long.MAX_VALUE, 0.5);
    }
}
