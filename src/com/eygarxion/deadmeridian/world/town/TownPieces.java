package com.eygarxion.deadmeridian.world.town;

import com.eygarxion.deadmeridian.DeadMeridian;
import com.eygarxion.deadmeridian.registry.ModStructures;
import com.eygarxion.deadmeridian.world.city.CityPainter;
import com.eygarxion.deadmeridian.world.city.CityPieces;
import com.eygarxion.deadmeridian.world.city.CityPlan;
import com.eygarxion.deadmeridian.world.city.LevelCanvas;
import com.eygarxion.deadmeridian.world.structure.Slope;
import net.minecraft.core.BlockPos;
import net.minecraft.nbt.CompoundTag;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.util.RandomSource;
import net.minecraft.world.level.ChunkPos;
import net.minecraft.world.level.ServerLevelAccessor;
import net.minecraft.world.level.StructureManager;
import net.minecraft.world.level.WorldGenLevel;
import net.minecraft.world.level.block.Blocks;
import net.minecraft.world.level.block.Mirror;
import net.minecraft.world.level.block.Rotation;
import net.minecraft.world.level.chunk.ChunkGenerator;
import net.minecraft.world.level.levelgen.structure.BoundingBox;
import net.minecraft.world.level.levelgen.structure.StructurePiece;
import net.minecraft.world.level.levelgen.structure.TemplateStructurePiece;
import net.minecraft.world.level.levelgen.structure.pieces.StructurePieceSerializationContext;
import net.minecraft.world.level.levelgen.structure.templatesystem.BlockIgnoreProcessor;
import net.minecraft.world.level.levelgen.structure.templatesystem.LiquidSettings;
import net.minecraft.world.level.levelgen.structure.templatesystem.StructurePlaceSettings;
import net.minecraft.world.level.levelgen.structure.templatesystem.StructureTemplate;
import net.minecraft.world.level.levelgen.structure.templatesystem.StructureTemplateManager;

import java.util.ArrayList;
import java.util.HashMap;
import java.util.HashSet;
import java.util.List;
import java.util.Map;
import java.util.Set;
import java.util.SplittableRandom;

public final class TownPieces {
    private static final int[][] FRONTS = {{0, 1}, {-1, 0}, {0, -1}, {1, 0}};
    private static final int STREET_DEPTH = 8;
    private static final int STREET_HEIGHT = 14;
    private static final int EDGE_HEIGHT = 16;

    private TownPieces() {
    }

    public static List<StructurePiece> build(TownPlan plan, TownTheme theme, StructureTemplateManager templates) {
        List<StructurePiece> out = new ArrayList<>();
        List<CityPlan.Rect> solid = new ArrayList<>();
        List<CityPlan.Rect> exits = new ArrayList<>();
        for (TownPlan.Lot lot : plan.lots()) {
            solid.add(lot.area());
        }
        for (TownPlan.Street street : plan.streets()) {
            (street.kind() == TownPlan.Kind.EXIT ? exits : solid).add(street.area());
        }
        Map<String, Integer> used = new HashMap<>();
        Map<Long, Set<String>> placed = new HashMap<>();
        SplittableRandom rng = new SplittableRandom(CityPlan.mix(plan.seed(), plan.context().centerX(), 41, plan.context().centerZ()));
        for (TownPlan.Lot lot : plan.lots()) {
            Set<String> near = new HashSet<>();
            List<Integer> fronts = new ArrayList<>();
            for (int turn = 0; turn < FRONTS.length; turn++) {
                Set<String> beside = placed.get(ChunkPos.asLong(lot.i() + FRONTS[turn][0], lot.j() + FRONTS[turn][1]));
                near.addAll(beside == null ? Set.of() : beside);
                if (plan.has(lot.i() + FRONTS[turn][0], lot.j() + FRONTS[turn][1])) {
                    fronts.add(turn);
                }
            }
            if (fronts.isEmpty()) {
                fronts.add(rng.nextInt(4));
            }
            Set<String> own = placed.computeIfAbsent(ChunkPos.asLong(lot.i(), lot.j()), key -> new HashSet<>());
            fill(out, plan, theme, templates, lot, rng, used, near, own, fronts);
        }
        for (TownPlan.Street street : plan.streets()) {
            out.add(new Street(plan.context(), street, theme.name(), street.kind() == TownPlan.Kind.EXIT ? solid : List.of()));
        }
        CityPlan.Rect reach = new CityPlan.Rect(Integer.MAX_VALUE, Integer.MAX_VALUE, Integer.MIN_VALUE, Integer.MIN_VALUE);
        for (CityPlan.Rect rect : solid) {
            reach = new CityPlan.Rect(Math.min(reach.x0(), rect.x0()), Math.min(reach.z0(), rect.z0()), Math.max(reach.x1(), rect.x1()),
                    Math.max(reach.z1(), rect.z1()));
        }
        out.add(new Edge(plan.context(), reach.grow(CityPlan.BLEND_MAX), solid, exits));
        return out;
    }

    private static void fill(List<StructurePiece> out, TownPlan plan, TownTheme theme, StructureTemplateManager templates, TownPlan.Lot lot,
            SplittableRandom rng, Map<String, Integer> used, Set<String> near, Set<String> own, List<Integer> fronts) {
        CityPlan.Rect a = lot.area();
        int front = fronts.get(rng.nextInt(fronts.size()));
        int roll = rng.nextInt(100);
        int half = CityPlan.HALF;
        if (plan.heart(lot)) {
            add(out, plan, templates, a, TownTheme.pick(theme.hearts(), rng, used, near), front, own);
        } else if (roll < theme.blockShare() || theme.halves().isEmpty()) {
            add(out, plan, templates, a, TownTheme.pick(theme.blocks(), rng, used, near), front, own);
        } else if (roll < theme.blockShare() + theme.halfShare() || theme.quarters().isEmpty()) {
            boolean split = front % 2 == 0;
            for (int k = 0; k < 2; k++) {
                CityPlan.Rect part = split ? new CityPlan.Rect(a.x0() + k * half, a.z0(), a.x0() + k * half + half - 1, a.z1())
                        : new CityPlan.Rect(a.x0(), a.z0() + k * half, a.x1(), a.z0() + k * half + half - 1);
                near.addAll(own);
                add(out, plan, templates, part, TownTheme.pick(theme.halves(), rng, used, near), front, own);
            }
        } else {
            for (int k = 0; k < 4; k++) {
                int x = a.x0() + k % 2 * half;
                int z = a.z0() + k / 2 * half;
                int turn = front % 2 == 0 ? k / 2 == 0 ? 2 : 0 : k % 2 == 0 ? 1 : 3;
                near.addAll(own);
                add(out, plan, templates, new CityPlan.Rect(x, z, x + half - 1, z + half - 1), TownTheme.pick(theme.quarters(), rng, used, near),
                        turn, own);
            }
        }
    }

    private static void add(List<StructurePiece> out, TownPlan plan, StructureTemplateManager templates, CityPlan.Rect area,
            TownTheme.Building building, int turn, Set<String> own) {
        own.add(building.id());
        out.add(new Lot(templates, building, area, turn, plan.ground(), plan.seed()));
    }

    public static final class Lot extends TemplateStructurePiece {
        private final int ground;
        private final CityPlan.Rect area;
        private final long seed;

        Lot(StructureTemplateManager templates, TownTheme.Building building, CityPlan.Rect area, int turn, int ground, long seed) {
            super(ModStructures.TOWN_LOT.get(), 0, templates, DeadMeridian.id(building.id()), DeadMeridian.id(building.id()).toString(),
                    settings(Rotation.values()[turn]), corner(templates, building, area, turn, ground));
            this.ground = ground;
            this.area = area;
            this.seed = seed;
        }

        public Lot(StructureTemplateManager templates, CompoundTag tag) {
            super(ModStructures.TOWN_LOT.get(), tag, templates, id -> settings(Rotation.valueOf(tag.getString("Rot"))));
            ground = tag.getInt("Ground");
            area = CityPieces.unpack(tag.getIntArray("Area")).get(0);
            seed = tag.getLong("Seed");
        }

        private static StructurePlaceSettings settings(Rotation rotation) {
            return new StructurePlaceSettings().setRotation(rotation).setMirror(Mirror.NONE).addProcessor(BlockIgnoreProcessor.STRUCTURE_BLOCK)
                    .addProcessor(CityPieces.BARRELS).setLiquidSettings(LiquidSettings.IGNORE_WATERLOGGING).setKnownShape(true);
        }

        private static BlockPos corner(StructureTemplateManager templates, TownTheme.Building building, CityPlan.Rect area, int turn, int ground) {
            StructureTemplate template = templates.getOrCreate(DeadMeridian.id(building.id()));
            BlockPos far = StructureTemplate.transform(new BlockPos(template.getSize().getX() - 1, 0, template.getSize().getZ() - 1), Mirror.NONE,
                    Rotation.values()[turn], BlockPos.ZERO);
            return new BlockPos(area.x0() - Math.min(0, far.getX()), ground - building.depth(), area.z0() - Math.min(0, far.getZ()));
        }

        public int ground() {
            return ground;
        }

        public CityPlan.Rect area() {
            return area;
        }

        public long key() {
            return CityPlan.mix(seed, area.x0(), 51, area.z0());
        }

        @Override
        protected void addAdditionalSaveData(StructurePieceSerializationContext context, CompoundTag tag) {
            super.addAdditionalSaveData(context, tag);
            tag.putString("Rot", placeSettings.getRotation().name());
            tag.putInt("Ground", ground);
            tag.putIntArray("Area", CityPieces.pack(List.of(area)));
            tag.putLong("Seed", seed);
        }

        @Override
        protected ResourceLocation makeTemplateLocation() {
            return ResourceLocation.parse(templateName);
        }

        @Override
        protected void handleDataMarker(String name, BlockPos pos, ServerLevelAccessor level, RandomSource random, BoundingBox box) {
        }

        @Override
        public void postProcess(WorldGenLevel level, StructureManager structures, ChunkGenerator generator, RandomSource random, BoundingBox box,
                ChunkPos chunk, BlockPos pivot) {
            LevelCanvas canvas = new LevelCanvas(level, box);
            for (int x = Math.max(area.x0(), box.minX()); x <= Math.min(area.x1(), box.maxX()); x++) {
                for (int z = Math.max(area.z0(), box.minZ()); z <= Math.min(area.z1(), box.maxZ()); z++) {
                    CityPainter.prepare(canvas, x, z, ground, Blocks.DIRT.defaultBlockState());
                }
            }
            super.postProcess(level, structures, generator, random, box, chunk, pivot);
        }
    }

    public static final class Street extends StructurePiece {
        private final CityPlan.Context context;
        private final TownPlan.Street street;
        private final String theme;
        private final List<CityPlan.Rect> near;

        Street(CityPlan.Context context, TownPlan.Street street, String theme, List<CityPlan.Rect> near) {
            super(ModStructures.TOWN_STREET.get(), 0, box(street.area(), context.ground() - STREET_DEPTH, context.ground() + STREET_HEIGHT));
            this.context = context;
            this.street = street;
            this.theme = theme;
            this.near = near;
        }

        public Street(CompoundTag tag) {
            super(ModStructures.TOWN_STREET.get(), tag);
            context = CityPieces.loadContext(tag);
            street = new TownPlan.Street(CityPieces.unpack(tag.getIntArray("Area")).get(0), tag.getBoolean("AlongX"),
                    TownPlan.Kind.valueOf(tag.getString("Kind")), tag.getInt("Sides"), tag.getInt("Outward"), tag.getLong("Key"));
            theme = tag.getString("Theme");
            near = CityPieces.unpack(tag.getIntArray("Near"));
        }

        public TownPlan.Street street() {
            return street;
        }

        public int ground() {
            return context.ground();
        }

        @Override
        protected void addAdditionalSaveData(StructurePieceSerializationContext serialization, CompoundTag tag) {
            CityPieces.saveContext(tag, context);
            tag.putIntArray("Area", CityPieces.pack(List.of(street.area())));
            tag.putBoolean("AlongX", street.alongX());
            tag.putString("Kind", street.kind().name());
            tag.putInt("Sides", street.sides());
            tag.putInt("Outward", street.outward());
            tag.putLong("Key", street.key());
            tag.putString("Theme", theme);
            tag.putIntArray("Near", CityPieces.pack(near));
        }

        @Override
        public void postProcess(WorldGenLevel level, StructureManager structures, ChunkGenerator generator, RandomSource random, BoundingBox box,
                ChunkPos chunk, BlockPos pivot) {
            new TownPainter(new LevelCanvas(level, box), context, street, TownStyle.of(theme), near).paint();
        }
    }

    public static final class Edge extends StructurePiece implements Slope {
        private final CityPlan.Context context;
        private final CityPlan.Rect area;
        private final List<CityPlan.Rect> near;
        private final List<CityPlan.Rect> exits;

        Edge(CityPlan.Context context, CityPlan.Rect area, List<CityPlan.Rect> near, List<CityPlan.Rect> exits) {
            super(ModStructures.TOWN_EDGE.get(), 0, box(area, context.ground() - EDGE_HEIGHT, context.ground() + EDGE_HEIGHT));
            this.context = context;
            this.area = area;
            this.near = near;
            this.exits = exits;
        }

        public Edge(CompoundTag tag) {
            super(ModStructures.TOWN_EDGE.get(), tag);
            context = CityPieces.loadContext(tag);
            area = CityPieces.unpack(tag.getIntArray("Area")).get(0);
            near = CityPieces.unpack(tag.getIntArray("Near"));
            exits = CityPieces.unpack(tag.getIntArray("Exits"));
        }

        @Override
        protected void addAdditionalSaveData(StructurePieceSerializationContext serialization, CompoundTag tag) {
            CityPieces.saveContext(tag, context);
            tag.putIntArray("Area", CityPieces.pack(List.of(area)));
            tag.putIntArray("Near", CityPieces.pack(near));
            tag.putIntArray("Exits", CityPieces.pack(exits));
        }

        @Override
        public boolean levels(BlockPos pos) {
            return area.contains(pos.getX(), pos.getZ()) && CityPainter.levels(context, near, exits, pos.getX(), pos.getZ(), pos.getY() - 1);
        }

        @Override
        public void postProcess(WorldGenLevel level, StructureManager structures, ChunkGenerator generator, RandomSource random, BoundingBox box,
                ChunkPos chunk, BlockPos pivot) {
            CityPlan.Rect here = new CityPlan.Rect(Math.max(area.x0(), box.minX()), Math.max(area.z0(), box.minZ()), Math.min(area.x1(), box.maxX()),
                    Math.min(area.z1(), box.maxZ()));
            CityPainter.edge(new LevelCanvas(level, box), context, here, near, exits);
        }
    }

    private static BoundingBox box(CityPlan.Rect area, int from, int to) {
        return new BoundingBox(area.x0(), from, area.z0(), area.x1(), to, area.z1());
    }
}
