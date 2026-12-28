package com.eygarxion.deadmeridian.world.city;

import com.eygarxion.deadmeridian.registry.ModStructures;
import com.eygarxion.deadmeridian.world.structure.Slope;
import net.minecraft.core.BlockPos;
import net.minecraft.core.Direction;
import net.minecraft.core.registries.Registries;
import net.minecraft.nbt.CompoundTag;
import net.minecraft.resources.ResourceKey;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.util.RandomSource;
import net.minecraft.world.level.ChunkPos;
import net.minecraft.world.level.ServerLevelAccessor;
import net.minecraft.world.level.StructureManager;
import net.minecraft.world.level.WorldGenLevel;
import net.minecraft.world.level.block.BarrelBlock;
import net.minecraft.world.level.block.Blocks;
import net.minecraft.world.level.block.Mirror;
import net.minecraft.world.level.block.Rotation;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.level.chunk.ChunkGenerator;
import net.minecraft.world.level.levelgen.structure.BoundingBox;
import net.minecraft.world.level.levelgen.structure.StructurePiece;
import net.minecraft.world.level.levelgen.structure.TemplateStructurePiece;
import net.minecraft.world.level.levelgen.structure.pieces.StructurePieceSerializationContext;
import net.minecraft.world.level.levelgen.structure.templatesystem.AlwaysTrueTest;
import net.minecraft.world.level.levelgen.structure.templatesystem.BlockIgnoreProcessor;
import net.minecraft.world.level.levelgen.structure.templatesystem.BlockStateMatchTest;
import net.minecraft.world.level.levelgen.structure.templatesystem.LiquidSettings;
import net.minecraft.world.level.levelgen.structure.templatesystem.PosAlwaysTrueTest;
import net.minecraft.world.level.levelgen.structure.templatesystem.ProcessorRule;
import net.minecraft.world.level.levelgen.structure.templatesystem.RuleProcessor;
import net.minecraft.world.level.levelgen.structure.templatesystem.StructurePlaceSettings;
import net.minecraft.world.level.levelgen.structure.templatesystem.StructureTemplate;
import net.minecraft.world.level.levelgen.structure.templatesystem.StructureTemplateManager;
import net.minecraft.world.level.levelgen.structure.templatesystem.rule.blockentity.AppendLoot;

import java.util.ArrayList;
import java.util.Arrays;
import java.util.List;

public final class CityPieces {
    private CityPieces() {
    }

    public static List<StructurePiece> district(CityPlan plan, int di, int dj, StructureTemplateManager templates) {
        List<StructurePiece> out = new ArrayList<>();
        CityPlan.Context context = plan.context();
        for (CityPlan.Street street : plan.streets) {
            if (plan.inDistrict(street.area(), di, dj)) {
                List<CityPlan.Rect> near = street.style() == CityPlan.Style.TRAIL || street.style() == CityPlan.Style.TRACK
                        ? plan.occupiedNear(street.area().grow(CityPlan.BLEND_MAX)) : List.of();
                out.add(new Street(context, street, near));
            }
        }
        for (CityPlan.Span span : plan.spans) {
            if (plan.inDistrict(span.area(), di, dj)) {
                out.add(new Span(context, span));
            }
        }
        for (CityPlan.Lot lot : plan.lots) {
            if (plan.inDistrict(lot.area(), di, dj)) {
                out.add(new Lot(templates, lot, plan.ground, plan.hasOverpass()));
            }
        }
        CityPlan.Rect tile = plan.district(di, dj).grow(CityPlan.BLEND_MAX);
        List<CityPlan.Rect> near = plan.occupiedNear(tile.grow(CityPlan.BLEND_MAX));
        if (!near.isEmpty()) {
            out.add(new Edge(context, tile, near, plan.trailsNear(tile)));
        }
        return out;
    }

    public static int[] pack(List<CityPlan.Rect> rects) {
        int[] out = new int[rects.size() * 4];
        for (int i = 0; i < rects.size(); i++) {
            CityPlan.Rect r = rects.get(i);
            out[i * 4] = r.x0();
            out[i * 4 + 1] = r.z0();
            out[i * 4 + 2] = r.x1();
            out[i * 4 + 3] = r.z1();
        }
        return out;
    }

    public static List<CityPlan.Rect> unpack(int[] data) {
        List<CityPlan.Rect> out = new ArrayList<>();
        for (int i = 0; i + 3 < data.length; i += 4) {
            out.add(new CityPlan.Rect(data[i], data[i + 1], data[i + 2], data[i + 3]));
        }
        return out;
    }

    public static void saveContext(CompoundTag tag, CityPlan.Context context) {
        tag.putLong("Seed", context.seed());
        tag.putInt("Ground", context.ground());
        tag.putInt("CenterX", context.centerX());
        tag.putInt("CenterZ", context.centerZ());
    }

    public static CityPlan.Context loadContext(CompoundTag tag) {
        return new CityPlan.Context(tag.getLong("Seed"), tag.getInt("Ground"), tag.getInt("CenterX"), tag.getInt("CenterZ"));
    }

    public static final class Street extends StructurePiece {
        private final CityPlan.Context context;
        private final CityPlan.Street street;
        private final List<CityPlan.Rect> near;

        Street(CityPlan.Context context, CityPlan.Street street, List<CityPlan.Rect> near) {
            super(ModStructures.CITY_STREET.get(), 0, box(context, street.area(), -8, 12));
            this.context = context;
            this.street = street;
            this.near = near;
        }

        public Street(CompoundTag tag) {
            super(ModStructures.CITY_STREET.get(), tag);
            context = loadContext(tag);
            int[] a = tag.getIntArray("Area");
            street = new CityPlan.Street(new CityPlan.Rect(a[0], a[1], a[2], a[3]), tag.getBoolean("AlongX"), tag.getBoolean("Node"),
                    CityPlan.Style.values()[tag.getInt("Style")], tag.getInt("Sides"), tag.getInt("Outward"), tag.getLong("Key"),
                    tag.getBoolean("Bare"));
            near = unpack(tag.getIntArray("Near"));
        }

        @Override
        protected void addAdditionalSaveData(StructurePieceSerializationContext ctx, CompoundTag tag) {
            saveContext(tag, context);
            CityPlan.Rect a = street.area();
            tag.putIntArray("Area", new int[]{a.x0(), a.z0(), a.x1(), a.z1()});
            tag.putBoolean("AlongX", street.alongX());
            tag.putBoolean("Node", street.node());
            tag.putInt("Style", street.style().ordinal());
            tag.putInt("Sides", street.sides());
            tag.putInt("Outward", street.outward());
            tag.putLong("Key", street.key());
            tag.putBoolean("Bare", street.bare());
            tag.putIntArray("Near", pack(near));
        }

        @Override
        public void postProcess(WorldGenLevel level, StructureManager structures, ChunkGenerator generator, RandomSource random, BoundingBox box,
                ChunkPos chunk, BlockPos pivot) {
            CityPainter.street(new LevelCanvas(level, box), context, street, near);
        }
    }

    public static final class Span extends StructurePiece {
        private final CityPlan.Context context;
        private final CityPlan.Span span;

        Span(CityPlan.Context context, CityPlan.Span span) {
            super(ModStructures.CITY_SPAN.get(), 0, box(context, span.area(), 0, CityPlan.RISE + 9));
            this.context = context;
            this.span = span;
        }

        public Span(CompoundTag tag) {
            super(ModStructures.CITY_SPAN.get(), tag);
            context = loadContext(tag);
            int[] a = tag.getIntArray("Area");
            span = new CityPlan.Span(new CityPlan.Rect(a[0], a[1], a[2], a[3]), tag.getBoolean("AlongX"),
                    CityPlan.SpanKind.values()[tag.getInt("Kind")], tag.getInt("Outward"), tag.getBoolean("Collapsed"), tag.getBoolean("Sign"),
                    tag.getLong("Key"), tag.getBoolean("Boss"));
        }

        @Override
        protected void addAdditionalSaveData(StructurePieceSerializationContext ctx, CompoundTag tag) {
            saveContext(tag, context);
            CityPlan.Rect a = span.area();
            tag.putIntArray("Area", new int[]{a.x0(), a.z0(), a.x1(), a.z1()});
            tag.putBoolean("AlongX", span.alongX());
            tag.putInt("Kind", span.kind().ordinal());
            tag.putInt("Outward", span.outward());
            tag.putBoolean("Collapsed", span.collapsed());
            tag.putBoolean("Sign", span.sign());
            tag.putLong("Key", span.key());
            tag.putBoolean("Boss", span.boss());
        }

        @Override
        public void postProcess(WorldGenLevel level, StructureManager structures, ChunkGenerator generator, RandomSource random, BoundingBox box,
                ChunkPos chunk, BlockPos pivot) {
            CityPainter.span(new LevelCanvas(level, box), context, span);
            if (span.boss()) {
                CityPopulation.overpass(level, span.area(), context.deck(), box, random);
            }
        }
    }

    public static final class Edge extends StructurePiece implements Slope {
        private final CityPlan.Context context;
        private final CityPlan.Rect tile;
        private final List<CityPlan.Rect> near;
        private final List<CityPlan.Rect> trails;

        Edge(CityPlan.Context context, CityPlan.Rect tile, List<CityPlan.Rect> near, List<CityPlan.Rect> trails) {
            super(ModStructures.CITY_EDGE.get(), 0, box(context, tile, -16, 16));
            this.context = context;
            this.tile = tile;
            this.near = near;
            this.trails = trails;
        }

        public Edge(CompoundTag tag) {
            super(ModStructures.CITY_EDGE.get(), tag);
            context = loadContext(tag);
            int[] a = tag.getIntArray("Tile");
            tile = new CityPlan.Rect(a[0], a[1], a[2], a[3]);
            near = unpack(tag.getIntArray("Near"));
            trails = unpack(tag.getIntArray("Trails"));
        }

        @Override
        protected void addAdditionalSaveData(StructurePieceSerializationContext ctx, CompoundTag tag) {
            saveContext(tag, context);
            tag.putIntArray("Tile", new int[]{tile.x0(), tile.z0(), tile.x1(), tile.z1()});
            tag.putIntArray("Near", pack(near));
            tag.putIntArray("Trails", pack(trails));
        }

        @Override
        public boolean levels(BlockPos pos) {
            return tile.contains(pos.getX(), pos.getZ()) && CityPainter.levels(context, near, trails, pos.getX(), pos.getZ(), pos.getY() - 1);
        }

        @Override
        public void postProcess(WorldGenLevel level, StructureManager structures, ChunkGenerator generator, RandomSource random, BoundingBox box,
                ChunkPos chunk, BlockPos pivot) {
            CityPainter.edge(new LevelCanvas(level, box), context, tile, near, trails);
        }
    }

    public static final RuleProcessor BARRELS = new RuleProcessor(Arrays.stream(Direction.values()).map(facing -> {
        BlockState barrel = Blocks.BARREL.defaultBlockState().setValue(BarrelBlock.FACING, facing);
        return new ProcessorRule(new BlockStateMatchTest(barrel), AlwaysTrueTest.INSTANCE, PosAlwaysTrueTest.INSTANCE, barrel,
                new AppendLoot(ResourceKey.create(Registries.LOOT_TABLE,
                        ResourceLocation.fromNamespaceAndPath("deadmeridian", "containers/storage_barrel"))));
    }).toList());

    public static final class Lot extends TemplateStructurePiece {
        private final int ground;
        private final CityPlan.Rect area;
        private final CityPlan.Zone zone;
        private final boolean overpass;
        private final boolean over;

        Lot(StructureTemplateManager templates, CityPlan.Lot lot, int ground, boolean overpass) {
            super(ModStructures.CITY_LOT.get(), 0, templates, ResourceLocation.fromNamespaceAndPath("deadmeridian", lot.template()),
                    "deadmeridian:" + lot.template(), settings(Rotation.values()[lot.rotation()]), position(templates, lot, ground - lot.depth()));
            this.ground = ground;
            this.area = lot.area();
            this.zone = lot.zone();
            this.overpass = overpass;
            this.over = lot.over();
        }

        public Lot(StructureTemplateManager templates, CompoundTag tag) {
            super(ModStructures.CITY_LOT.get(), tag, templates, id -> settings(Rotation.valueOf(tag.getString("Rot"))));
            ground = tag.getInt("Ground");
            int[] a = tag.getIntArray("Area");
            area = new CityPlan.Rect(a[0], a[1], a[2], a[3]);
            zone = tag.contains("Zone") ? CityPlan.Zone.values()[tag.getInt("Zone")] : CityPlan.Zone.MID;
            overpass = tag.getBoolean("Overpass");
            over = tag.getBoolean("Over");
        }

        public String plot() {
            return templateName.substring(templateName.indexOf(':') + 1);
        }

        public Rotation turn() {
            return placeSettings.getRotation();
        }

        public int ground() {
            return ground;
        }

        private static StructurePlaceSettings settings(Rotation rotation) {
            return new StructurePlaceSettings().setRotation(rotation).setMirror(Mirror.NONE).addProcessor(BlockIgnoreProcessor.STRUCTURE_BLOCK)
                    .addProcessor(BARRELS).setLiquidSettings(LiquidSettings.IGNORE_WATERLOGGING).setKnownShape(true);
        }

        private static BlockPos position(StructureTemplateManager templates, CityPlan.Lot lot, int ground) {
            StructureTemplate template = templates.getOrCreate(ResourceLocation.fromNamespaceAndPath("deadmeridian", lot.template()));
            BlockPos far = StructureTemplate.transform(new BlockPos(template.getSize().getX() - 1, 0, template.getSize().getZ() - 1), Mirror.NONE,
                    Rotation.values()[lot.rotation()], BlockPos.ZERO);
            return new BlockPos(lot.area().x0() - Math.min(0, far.getX()), ground, lot.area().z0() - Math.min(0, far.getZ()));
        }

        @Override
        protected void addAdditionalSaveData(StructurePieceSerializationContext ctx, CompoundTag tag) {
            super.addAdditionalSaveData(ctx, tag);
            tag.putString("Rot", placeSettings.getRotation().name());
            tag.putInt("Ground", ground);
            tag.putIntArray("Area", new int[]{area.x0(), area.z0(), area.x1(), area.z1()});
            tag.putInt("Zone", zone.ordinal());
            tag.putBoolean("Overpass", overpass);
            tag.putBoolean("Over", over);
        }

        @Override
        protected ResourceLocation makeTemplateLocation() {
            return templateName.contains(":") ? ResourceLocation.parse(templateName)
                    : ResourceLocation.fromNamespaceAndPath("deadmeridian", templateName);
        }

        @Override
        protected void handleDataMarker(String name, BlockPos pos, ServerLevelAccessor level, RandomSource random, BoundingBox box) {
        }

        @Override
        public void postProcess(WorldGenLevel level, StructureManager structures, ChunkGenerator generator, RandomSource random, BoundingBox box,
                ChunkPos chunk, BlockPos pivot) {
            if (over) {
                super.postProcess(level, structures, generator, random, box, chunk, pivot);
                return;
            }
            LevelCanvas canvas = new LevelCanvas(level, box);
            for (int x = Math.max(area.x0(), box.minX()); x <= Math.min(area.x1(), box.maxX()); x++) {
                for (int z = Math.max(area.z0(), box.minZ()); z <= Math.min(area.z1(), box.maxZ()); z++) {
                    CityPainter.prepare(canvas, x, z, ground, Blocks.DIRT.defaultBlockState());
                }
            }
            super.postProcess(level, structures, generator, random, box, chunk, pivot);
            CityPopulation.populate(level, area, zone, ground, box);
            if (templateName.endsWith("plaza/statue_square") && !overpass) {
                CityPopulation.boss(level, area, ground, box, random);
            }
        }
    }

    private static BoundingBox box(CityPlan.Context context, CityPlan.Rect area, int below, int above) {
        return new BoundingBox(area.x0(), context.ground() + below, area.z0(), area.x1(), context.ground() + above, area.z1());
    }
}
