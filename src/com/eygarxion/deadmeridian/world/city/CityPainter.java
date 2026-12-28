package com.eygarxion.deadmeridian.world.city;

import com.eygarxion.deadmeridian.world.structure.Clearings;
import net.minecraft.core.Direction;
import net.minecraft.tags.BlockTags;
import net.minecraft.util.Mth;
import net.minecraft.world.level.block.Blocks;
import net.minecraft.world.level.block.LeavesBlock;
import net.minecraft.world.level.block.RotatedPillarBlock;
import net.minecraft.world.level.block.SlabBlock;
import net.minecraft.world.level.block.StairBlock;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.level.block.state.properties.SlabType;

import java.util.List;
import java.util.Map;

public final class CityPainter {
    private static final int DEPTH = 48;
    private static final int COVER = 2;
    private static final int SWELL = 9;
    private static final BlockState AIR = Blocks.AIR.defaultBlockState();
    private static final BlockState STONE = Blocks.STONE.defaultBlockState();
    private static final BlockState DIRT = Blocks.DIRT.defaultBlockState();
    private static final BlockState ASPHALT = Blocks.GRAY_CONCRETE.defaultBlockState();
    private static final BlockState PATCH = Blocks.BLACK_CONCRETE.defaultBlockState();
    private static final BlockState WORN = Blocks.ANDESITE.defaultBlockState();
    private static final BlockState POTHOLE = Blocks.COBBLESTONE.defaultBlockState();
    private static final BlockState GRAVEL = Blocks.GRAVEL.defaultBlockState();
    private static final BlockState YELLOW = Blocks.YELLOW_CONCRETE.defaultBlockState();
    private static final BlockState WHITE = Blocks.WHITE_CONCRETE.defaultBlockState();
    private static final BlockState SIDEWALK = Blocks.SMOOTH_STONE.defaultBlockState();
    private static final BlockState CURB = Blocks.POLISHED_ANDESITE.defaultBlockState();
    private static final BlockState GRASS = Blocks.GRASS_BLOCK.defaultBlockState();
    private static final BlockState MOSS = Blocks.MOSS_BLOCK.defaultBlockState();
    private static final BlockState TUFT = Blocks.SHORT_GRASS.defaultBlockState();
    private static final BlockState CONCRETE = Blocks.LIGHT_GRAY_CONCRETE.defaultBlockState();
    private static final BlockState DECK = Blocks.POLISHED_DEEPSLATE.defaultBlockState();
    private static final BlockState DECK_SLAB = Blocks.POLISHED_DEEPSLATE_SLAB.defaultBlockState().setValue(SlabBlock.TYPE, SlabType.BOTTOM);
    private static final BlockState WALL = Blocks.STONE_BRICKS.defaultBlockState();
    private static final BlockState POST = Blocks.ANDESITE_WALL.defaultBlockState();
    private static final BlockState LOG = Blocks.OAK_LOG.defaultBlockState().setValue(RotatedPillarBlock.AXIS, Direction.Axis.Y);
    private static final BlockState LEAVES = Blocks.OAK_LEAVES.defaultBlockState().setValue(LeavesBlock.PERSISTENT, true);
    private static final BlockState[] SIDEWALK_WEAR = {Blocks.STONE.defaultBlockState(), Blocks.ANDESITE.defaultBlockState(),
            Blocks.STONE_BRICKS.defaultBlockState(), Blocks.CRACKED_STONE_BRICKS.defaultBlockState()};
    private static final BlockState[] RUBBLE = {Blocks.COBBLESTONE.defaultBlockState(), Blocks.ANDESITE.defaultBlockState(), CONCRETE,
            Blocks.GRAVEL.defaultBlockState(), DECK, Blocks.COBBLED_DEEPSLATE.defaultBlockState(), Blocks.MOSSY_COBBLESTONE.defaultBlockState(), MOSS,
            Blocks.MOSSY_STONE_BRICKS.defaultBlockState(), Blocks.STONE_BRICKS.defaultBlockState()};
    private static final String[] CORPSES = {"corpse_bitten", "corpse_legless", "corpse_torso", "corpse_skeleton", "body_bag", "corpse_rubble"};
    private static final Map<String, int[]> VEHICLES = Map.ofEntries(Map.entry("sedan_crashed", new int[]{2, 3}),
            Map.entry("sedan_burnt", new int[]{2, 3}), Map.entry("sedan_blue", new int[]{2, 3}), Map.entry("taxi", new int[]{2, 3}),
            Map.entry("police_car", new int[]{2, 3}), Map.entry("hatchback_stripped", new int[]{2, 3}),
            Map.entry("hatchback_overgrown", new int[]{2, 3}), Map.entry("suv_black", new int[]{2, 4}),
            Map.entry("suv_black_burnt", new int[]{2, 4}), Map.entry("offroad_flipped", new int[]{2, 4}), Map.entry("ambulance", new int[]{2, 5}),
            Map.entry("truck_cab", new int[]{3, 4}), Map.entry("city_bus", new int[]{3, 10}), Map.entry("city_bus_wrecked", new int[]{3, 10}),
            Map.entry("school_bus_burnt", new int[]{3, 10}));
    private static final String[] TOWN_CARS = {"sedan_crashed", "sedan_burnt", "sedan_blue", "taxi", "taxi", "police_car", "suv_black",
            "suv_black_burnt", "hatchback_stripped", "offroad_flipped", "ambulance", "truck_cab", "sedan_crashed", "sedan_burnt"};
    private static final String[] SUBURB_CARS = {"hatchback_overgrown", "hatchback_stripped", "sedan_blue", "sedan_burnt", "suv_black",
            "offroad_flipped", "sedan_crashed", "hatchback_overgrown"};
    private static final String[] BUSES = {"city_bus", "city_bus_wrecked", "school_bus_burnt"};

    private CityPainter() {
    }

    private record Frame(int x0, int z0, boolean alongX) {
        int x(int u, int v) {
            return alongX ? x0 + v : x0 + u;
        }

        int z(int u, int v) {
            return alongX ? z0 + u : z0 + v;
        }

        Direction across() {
            return alongX ? Direction.SOUTH : Direction.EAST;
        }

        Direction along() {
            return alongX ? Direction.EAST : Direction.SOUTH;
        }
    }

    private static double chance(CityPlan.Context plan, int x, int y, int z, int salt) {
        return CityPlan.random(plan.seed() + salt * 0x51ED27L, x, y, z);
    }

    public static void prepare(CityCanvas c, int x, int z, int ground, BlockState fill) {
        int top = ground(c, x, z);
        for (int y = ground + 1, end = c.surface(x, z) + COVER; y <= end; y++) {
            c.set(x, y, z, AIR);
        }
        for (int y = top + 1; y < ground; y++) {
            c.set(x, y, z, y < ground - 2 ? STONE : fill);
        }
        for (int y = ground - 1; y >= ground - 4; y--) {
            if (!c.get(x, y, z).getFluidState().isEmpty()) {
                c.set(x, y, z, STONE);
            }
        }
    }

    public static void street(CityCanvas c, CityPlan.Context plan, CityPlan.Street street, List<CityPlan.Rect> near) {
        if (street.style() == CityPlan.Style.TRAIL || street.style() == CityPlan.Style.TRACK) {
            trail(c, plan, street, near);
        } else if (street.node()) {
            node(c, plan, street);
        } else {
            segment(c, plan, street);
        }
    }

    private static BlockState asphalt(CityPlan.Context plan, int x, int z, boolean worn) {
        double r = chance(plan, x, 0, z, 1);
        if (r < 0.05) {
            return PATCH;
        }
        if (r < (worn ? 0.12 : 0.09)) {
            return WORN;
        }
        if (r < (worn ? 0.145 : 0.105)) {
            return POTHOLE;
        }
        if (worn && r < 0.17) {
            return MOSS;
        }
        return ASPHALT;
    }

    private static BlockState marking(CityPlan.Context plan, int x, int z, BlockState paint, boolean worn) {
        return chance(plan, x, 1, z, 2) < 0.22 ? asphalt(plan, x, z, worn) : paint;
    }

    private static BlockState sidewalk(CityPlan.Context plan, int x, int z, boolean worn) {
        double r = chance(plan, x, 2, z, 3);
        if (r < (worn ? 0.1 : 0.04)) {
            return MOSS;
        }
        if (r < 0.3) {
            return SIDEWALK_WEAR[(int) (r * 1000) % SIDEWALK_WEAR.length];
        }
        return SIDEWALK;
    }

    private static void cover(CityCanvas c, CityPlan.Context plan, int x, int y, int z, BlockState top) {
        c.set(x, y, z, top);
        if ((top == MOSS || top == GRASS) && chance(plan, x, 3, z, 4) < 0.35) {
            c.set(x, y + 1, z, TUFT);
        }
    }

    private static void segment(CityCanvas c, CityPlan.Context plan, CityPlan.Street s) {
        CityPlan.Rect a = s.area();
        Frame f = new Frame(a.x0(), a.z0(), s.alongX());
        int g = plan.ground();
        int length = s.length();
        CityPlan.Style style = s.style();
        for (int u = 0; u < CityPlan.BAND; u++) {
            for (int v = 0; v < length; v++) {
                int x = f.x(u, v);
                int z = f.z(u, v);
                if (!c.writable(x, z)) {
                    continue;
                }
                prepare(c, x, z, g, DIRT);
                BlockState top = switch (style) {
                    case RAMP -> STONE;
                    case LANE -> u >= 4 && u <= 8 ? (u == 6 && v % 7 < 2 ? marking(plan, x, z, WHITE, true) : asphalt(plan, x, z, true))
                            : u == 3 || u == 9 ? (chance(plan, x, 4, z, 5) < 0.5 ? GRAVEL : Blocks.COARSE_DIRT.defaultBlockState())
                            : GRASS;
                    case STREET -> u == 0 || u == 12 ? (chance(plan, x, 4, z, 5) < 0.08 ? DIRT : GRASS)
                            : u == 1 || u == 11 ? sidewalk(plan, x, z, true)
                            : u == 2 || u == 10 ? CURB
                            : u == 6 && v % 5 < 2 ? marking(plan, x, z, WHITE, true)
                            : asphalt(plan, x, z, true);
                    case HIGHWAY -> u == 0 || u == 12 ? sidewalk(plan, x, z, false)
                            : u >= 5 && u <= 7 ? CONCRETE
                            : (u == 1 || u == 11) && v % 6 < 3 ? marking(plan, x, z, WHITE, false)
                            : asphalt(plan, x, z, false);
                    default -> u <= 1 || u >= 11 ? (u == 1 || u == 11 ? CURB : sidewalk(plan, x, z, false))
                            : u == 6 && v % 6 < 3 ? marking(plan, x, z, YELLOW, false)
                            : asphalt(plan, x, z, false);
                };
                if (style == CityPlan.Style.RAMP) {
                    cover(c, plan, x, g, z, top);
                } else {
                    top = CityGrowth.soil(plan, x, z, top);
                    c.set(x, g, z, top);
                    CityGrowth.sprout(c, plan, x, g + 1, z, top, u != 6);
                }
            }
        }
        if (style != CityPlan.Style.RAMP && !s.bare()) {
            furnish(c, plan, s, f);
            reclaim(c, plan, s, f, length);
        }
    }

    private static void reclaim(CityCanvas c, CityPlan.Context plan, CityPlan.Street s, Frame f, int length) {
        if (s.style() == CityPlan.Style.HIGHWAY) {
            return;
        }
        long k = s.key();
        int count = CityPlan.random(k, 80, 0, 0) < 0.3 ? 1 : 2;
        for (int n = 0; n < count; n++) {
            int slot = length / count;
            int best = -1;
            double most = 0.0;
            for (int attempt = 0; attempt < 5; attempt++) {
                int v = n * slot + 3 + (int) (CityPlan.random(k, 81, n, attempt) * (slot - 6));
                double wild = CityGrowth.wild(plan, f.x(6, v), f.z(6, v));
                if (wild > most) {
                    most = wild;
                    best = v;
                }
            }
            if (best >= 0 && most > 0.4) {
                int height = 6 + (int) (CityPlan.random(k, 82, n, 0) * 3);
                CityGrowth.tree(c, plan, f.x(6, best), f.z(6, best), plan.ground(), height, CityPlan.random(k, 83, n, 0) < 0.4 ? 4 : 3);
            }
        }
    }

    private static void node(CityCanvas c, CityPlan.Context plan, CityPlan.Street s) {
        CityPlan.Rect a = s.area();
        int g = plan.ground();
        boolean town = s.style() != CityPlan.Style.STREET && s.style() != CityPlan.Style.LANE;
        boolean lane = s.style() == CityPlan.Style.LANE;
        int lo = town ? 2 : lane ? 4 : 3;
        int hi = town ? 10 : lane ? 8 : 9;
        int sides = s.sides();
        for (int i = 0; i < CityPlan.BAND; i++) {
            for (int j = 0; j < CityPlan.BAND; j++) {
                int x = a.x0() + i;
                int z = a.z0() + j;
                if (!c.writable(x, z)) {
                    continue;
                }
                prepare(c, x, z, g, DIRT);
                boolean inI = i >= lo && i <= hi;
                boolean inJ = j >= lo && j <= hi;
                boolean road;
                int edge;
                if (inI && inJ) {
                    road = true;
                    edge = 0;
                } else if (inI) {
                    road = (sides & (j < lo ? 1 : 4)) != 0;
                    edge = j < lo ? j : 12 - j;
                } else if (inJ) {
                    road = (sides & (i < lo ? 8 : 2)) != 0;
                    edge = i < lo ? i : 12 - i;
                } else {
                    road = false;
                    edge = Math.min(i < lo ? i : 12 - i, j < lo ? j : 12 - j);
                }
                BlockState top = road ? asphalt(plan, x, z, !town) : lane ? (edge >= 3 ? GRAVEL : GRASS) : rim(plan, x, z, edge, town);
                boolean zebra = (sides & 1) != 0 && j >= 1 && j <= 3 && inI && i % 2 == 1
                        || (sides & 4) != 0 && j >= 9 && j <= 11 && inI && i % 2 == 1
                        || (sides & 8) != 0 && i >= 1 && i <= 3 && inJ && j % 2 == 1
                        || (sides & 2) != 0 && i >= 9 && i <= 11 && inJ && j % 2 == 1;
                if (town && road && zebra) {
                    top = marking(plan, x, z, WHITE, false);
                }
                top = CityGrowth.soil(plan, x, z, top);
                c.set(x, g, z, top);
                CityGrowth.sprout(c, plan, x, g + 1, z, top, true);
            }
        }
        boolean covered = a.z0() + CityPlan.BAND == plan.centerZ() - CityPlan.HALF;
        if (!covered && !lane && CityPlan.random(s.key(), 84, 0, 0) < 0.4) {
            CityGrowth.tree(c, plan, a.x0() + 6, a.z0() + 6, g, 8 + (int) (CityPlan.random(s.key(), 85, 0, 0) * 3), 5);
        }
        if (town && Integer.bitCount(sides) >= 3) {
            c.decor(a.x0() + 1, g + 1, a.z0() + 1, "traffic_light", Direction.EAST);
            c.decor(a.x0() + 11, g + 1, a.z0() + 11, "traffic_light", Direction.WEST);
        } else if (!town && !lane && chance(plan, a.x0(), 5, a.z0(), 6) < 0.5) {
            c.decor(a.x0() + 1, g + 1, a.z0() + 1, "stop_sign", Direction.SOUTH);
        }
    }

    private static BlockState rim(CityPlan.Context plan, int x, int z, int edge, boolean town) {
        if (town) {
            return edge >= 1 ? CURB : sidewalk(plan, x, z, false);
        }
        return edge == 0 ? GRASS : edge == 1 ? sidewalk(plan, x, z, true) : CURB;
    }

    private static void furnish(CityCanvas c, CityPlan.Context plan, CityPlan.Street s, Frame f) {
        int g = plan.ground() + 1;
        long k = s.key();
        boolean town = s.style() != CityPlan.Style.STREET && s.style() != CityPlan.Style.LANE;
        Direction in = f.across();
        Direction out = in.getOpposite();
        if (s.style() == CityPlan.Style.LANE) {
            c.decor(f.x(2, 18), g, f.z(2, 18), "street_lamp", in);
            tree(c, plan, f, 0, 7, 1);
            tree(c, plan, f, 12, 29, -1);
            if (CityPlan.random(k, 6, 0, 0) < 0.5) {
                tree(c, plan, f, 12, 12, -1);
            }
        } else if (town) {
            c.decor(f.x(0, 8), g, f.z(0, 8), "street_lamp", in);
            c.decor(f.x(12, 26), g, f.z(12, 26), "street_lamp", out);
            c.decor(f.x(0, 3), g, f.z(0, 3), "fire_hydrant", in);
            if (CityPlan.random(k, 1, 0, 0) < 0.5) {
                c.decor(f.x(12, 15), g, f.z(12, 15), "trash_bin", out);
            }
            boolean stop = s.style() == CityPlan.Style.AVENUE && CityPlan.random(k, 2, 0, 0) < 0.3;
            if (stop) {
                c.decor(f.x(1, 18), g, f.z(1, 18), "bus_stop", in);
            } else if (CityPlan.random(k, 3, 0, 0) < 0.4) {
                c.decor(f.x(0, 20), g, f.z(0, 20), "metal_bench", in);
            }
            if (CityPlan.random(k, 4, 0, 0) < 0.35) {
                c.decor(f.x(12, 31), g, f.z(12, 31), "newspaper_box", out);
            }
        } else {
            c.decor(f.x(1, 9), g, f.z(1, 9), "street_lamp", in);
            c.decor(f.x(11, 27), g, f.z(11, 27), "street_lamp", out);
            tree(c, plan, f, 0, 18, 1);
            tree(c, plan, f, 12, 4, -1);
            if (CityPlan.random(k, 5, 0, 0) < 0.5) {
                c.decor(f.x(1, 30), g, f.z(1, 30), "fire_hydrant", in);
            }
        }
        traffic(c, s, f, g);
        litter(c, s, f, g);
    }

    private static void tree(CityCanvas c, CityPlan.Context plan, Frame f, int u, int v, int lean) {
        int g = plan.ground();
        int height = 3 + (int) (CityPlan.random(plan.seed(), f.x(u, v), 9, f.z(u, v)) * 2);
        for (int y = 1; y <= height; y++) {
            int x = f.x(u, v);
            int z = f.z(u, v);
            if (c.writable(x, z)) {
                c.set(x, g + y, z, LOG);
            }
        }
        for (int du = 0; du <= 2; du++) {
            for (int dv = -1; dv <= 1; dv++) {
                for (int dy = height - 1; dy <= height + 1; dy++) {
                    int uu = u + du * lean;
                    if (du == 0 && dv == 0 && dy <= height) {
                        continue;
                    }
                    if (Math.abs(dv) + du + Math.max(0, dy - height) * 2 > 3) {
                        continue;
                    }
                    int x = f.x(uu, v + dv);
                    int z = f.z(uu, v + dv);
                    if (c.writable(x, z) && CityPlan.random(plan.seed(), x, g + dy, z) < 0.85) {
                        c.set(x, g + dy, z, LEAVES);
                    }
                }
            }
        }
    }

    private static void traffic(CityCanvas c, CityPlan.Street s, Frame f, int y) {
        long k = s.key();
        boolean town = s.style() != CityPlan.Style.STREET && s.style() != CityPlan.Style.LANE;
        int lane = town ? 4 : 3;
        int laneA = town ? 2 : 3;
        int laneB = town ? 7 : 7;
        if (s.style() == CityPlan.Style.LANE) {
            lane = 2;
            laneA = 4;
            laneB = 7;
        }
        if (s.style() == CityPlan.Style.HIGHWAY) {
            laneA = 1;
            laneB = 8;
        }
        int cars = (int) (CityPlan.random(k, 10, 0, 0) * (town ? 3 : s.style() == CityPlan.Style.LANE ? 1.4 : 2));
        int cursor = 2;
        for (int n = 0; n < cars; n++) {
            boolean bus = town && CityPlan.random(k, 11, n, 0) < 0.12;
            String[] pool = town ? TOWN_CARS : SUBURB_CARS;
            String id = bus ? BUSES[(int) (CityPlan.random(k, 12, n, 0) * BUSES.length)] : pool[(int) (CityPlan.random(k, 13, n, 0) * pool.length)];
            int[] size = VEHICLES.get(id);
            int start = cursor + (int) (CityPlan.random(k, 14, n, 0) * 6);
            if (start + size[1] > s.length() - 2) {
                break;
            }
            boolean sideA = CityPlan.random(k, 15, n, 0) < 0.5;
            int laneStart = sideA ? laneA : laneB;
            int u = laneStart + (lane - size[0]) / 2;
            Direction facing = (sideA ^ !s.alongX()) ? f.along().getOpposite() : f.along();
            vehicle(c, id, facing, f.x(u, start), f.z(u, start), size, y);
            cursor = start + size[1] + 2;
        }
    }

    private static void vehicle(CityCanvas c, String id, Direction facing, int minX, int minZ, int[] size, int y) {
        int w = size[0];
        int l = size[1];
        int x0 = minX;
        int z0 = minZ;
        int left = (w - 1) / 2;
        int ox;
        int oz;
        switch (facing) {
            case SOUTH -> {
                ox = x0 + w - 1 - left;
                oz = z0 + l - 1;
            }
            case EAST -> {
                ox = x0 + l - 1;
                oz = z0 + left;
            }
            case WEST -> {
                ox = x0;
                oz = z0 + w - 1 - left;
            }
            default -> {
                ox = x0 + left;
                oz = z0;
            }
        }
        c.decor(ox, y, oz, id, facing);
    }

    private static void litter(CityCanvas c, CityPlan.Street s, Frame f, int y) {
        long k = s.key();
        if (CityPlan.random(k, 20, 0, 0) < 0.3) {
            int v = 4 + (int) (CityPlan.random(k, 21, 0, 0) * (s.length() - 10));
            int u = s.style() == CityPlan.Style.AVENUE || s.style() == CityPlan.Style.HIGHWAY ? 3 : 4;
            String corpse = CORPSES[(int) (CityPlan.random(k, 22, 0, 0) * CORPSES.length)];
            c.decor(f.x(u, v), y, f.z(u, v), corpse, f.along().getOpposite());
            c.decor(f.x(u + 1, v + 2), y, f.z(u + 1, v + 2), "blood_pool", f.along());
        }
        if (CityPlan.random(k, 23, 0, 0) < 0.35) {
            int v = 3 + (int) (CityPlan.random(k, 24, 0, 0) * (s.length() - 8));
            int u = CityPlan.random(k, 25, 0, 0) < 0.5 ? 2 : 9;
            for (int du = 0; du < 3; du++) {
                for (int dv = 0; dv < 3; dv++) {
                    int x = f.x(u + du, v + dv);
                    int z = f.z(u + du, v + dv);
                    double r = CityPlan.random(k, x, 26, z);
                    if (c.writable(x, z) && r < 0.55) {
                        c.set(x, y, z, RUBBLE[(int) (r * 100) % RUBBLE.length]);
                        if (r < 0.15) {
                            c.set(x, y + 1, z, RUBBLE[(int) (r * 1000) % RUBBLE.length]);
                        }
                    }
                }
            }
        }
        if (s.style() == CityPlan.Style.AVENUE && CityPlan.random(k, 27, 0, 0) < 0.12) {
            int v = 10 + (int) (CityPlan.random(k, 28, 0, 0) * 14);
            Direction rail = f.alongX() ? Direction.SOUTH : Direction.EAST;
            for (int u = 2; u <= 10; u++) {
                if (u == 6) {
                    continue;
                }
                c.decor(f.x(u, v), y, f.z(u, v), "concrete_barrier", f.alongX() ? Direction.EAST : Direction.SOUTH);
            }
            c.decor(f.x(0, v - 1), y, f.z(0, v - 1), "sandbag", rail);
            c.decor(f.x(12, v - 1), y, f.z(12, v - 1), "sandbag", rail);
            vehicle(c, "police_car", f.along(), f.x(3, v + 3), f.z(3, v + 3), VEHICLES.get("police_car"), y);
        }
    }

    public static void span(CityCanvas c, CityPlan.Context plan, CityPlan.Span span) {
        CityPlan.Rect a = span.area();
        Frame f = new Frame(a.x0(), a.z0(), span.alongX());
        int length = span.alongX() ? a.x1() - a.x0() + 1 : a.z1() - a.z0() + 1;
        int deck = plan.deck();
        int g = plan.ground();
        if (span.kind() == CityPlan.SpanKind.RAMP) {
            ramp(c, plan, span, f, length);
            return;
        }
        long k = span.key();
        int gapStart = 9 + (int) (CityPlan.random(k, 1, 0, 0) * 3);
        int gapEnd = 26 - (int) (CityPlan.random(k, 2, 0, 0) * 3);
        for (int v = 0; v < length; v++) {
            for (int u = 0; u < CityPlan.BAND; u++) {
                int x = f.x(u, v);
                int z = f.z(u, v);
                if (!c.writable(x, z)) {
                    continue;
                }
                int jag = (int) (CityPlan.random(k, u, 3, 0) * 3) - 1;
                boolean gone = span.collapsed() && v >= gapStart + jag && v <= gapEnd - jag;
                if (gone) {
                    rubble(c, plan, k, x, z, u, v, (gapStart + gapEnd) / 2);
                    continue;
                }
                boolean brink = span.collapsed() && (v == gapStart + jag - 1 || v == gapEnd - jag + 1);
                if (brink && CityPlan.random(k, u, 4, v) < 0.5) {
                    int drop = 1 + (int) (CityPlan.random(k, u, 5, v) * 4);
                    for (int y = deck - 2; y >= deck - 1 - drop; y--) {
                        c.set(x, y, z, Blocks.CHAIN.defaultBlockState());
                    }
                }
                boolean edge = u == 0 || u == 12;
                c.set(x, deck - 1, z, CONCRETE);
                if (edge) {
                    c.set(x, deck, z, CONCRETE);
                    c.decor(x, deck + 1, z, "concrete_barrier", span.alongX() ? Direction.NORTH : Direction.EAST);
                } else {
                    BlockState paved = (u == 4 || u == 8) && v % 6 < 3 ? WHITE : deckSurface(plan, x, z);
                    BlockState top = span.boss() ? CityGrowth.crust(plan, x, z, paved) : CityGrowth.soil(plan, x, z, paved);
                    c.set(x, deck, z, top);
                    if (span.boss()) {
                        CityGrowth.film(c, plan, x, deck + 1, z);
                    } else {
                        CityGrowth.sprout(c, plan, x, deck + 1, z, top, u == 1 || u == 11);
                    }
                }
                boolean pillar = span.kind() == CityPlan.SpanKind.DECK && (v == 6 || v == 7 || v == 28 || v == 29);
                if (!pillar && !brink) {
                    CityGrowth.hang(c, k, x, deck - 2, z, edge || u == 1 || u == 11 ? 7 : 3, g + 5);
                }
                if (pillar) {
                    if (u >= 1 && u <= 11) {
                        c.set(x, deck - 2, z, CONCRETE);
                    }
                    if (u == 4 || u == 8) {
                        CityGrowth.cling(c, k, x, z, g + 1, deck - 3, u == 4 ? f.across() : f.across().getOpposite());
                    }
                    if (u >= 5 && u <= 7) {
                        for (int y = g + 1; y < deck - 2; y++) {
                            c.set(x, y, z, y < g + 3 ? WALL : CONCRETE);
                        }
                    }
                }
            }
        }
        if (span.kind() == CityPlan.SpanKind.DECK) {
            int y = deck + 1;
            int lampV = span.collapsed() ? (gapStart > length - gapEnd ? gapStart / 2 : (gapEnd + length) / 2) : 18;
            if (c.writable(f.x(1, lampV), f.z(1, lampV)) && c.get(f.x(1, lampV), deck, f.z(1, lampV)).isSolid()) {
                c.decor(f.x(1, lampV), y, f.z(1, lampV), "street_lamp", f.across());
            }
            int cars = (int) (CityPlan.random(k, 6, 0, 0) * 3);
            for (int n = 0; n < cars; n++) {
                int v = 2 + n * 12 + (int) (CityPlan.random(k, 7, n, 0) * 5);
                if (span.collapsed() && v + 4 >= gapStart - 1 && v <= gapEnd + 1) {
                    continue;
                }
                String id = CityPlan.random(k, 8, n, 0) < 0.1 ? "city_bus_wrecked"
                        : TOWN_CARS[(int) (CityPlan.random(k, 9, n, 0) * TOWN_CARS.length)];
                int[] size = VEHICLES.get(id);
                if (v + size[1] > length - 1) {
                    continue;
                }
                boolean sideA = CityPlan.random(k, 10, n, 0) < 0.5;
                int u = sideA ? 2 + (4 - size[0]) / 2 : 7 + (4 - size[0]) / 2;
                Direction facing = sideA ? f.along().getOpposite() : f.along();
                vehicle(c, id, facing, f.x(u, v), f.z(u, v), size, y);
            }
            if (span.sign()) {
                gantry(c, plan, f, length);
            }
        }
    }

    private static BlockState deckSurface(CityPlan.Context plan, int x, int z) {
        double r = chance(plan, x, 6, z, 7);
        if (r < 0.06) {
            return Blocks.COBBLED_DEEPSLATE.defaultBlockState();
        }
        if (r < 0.1) {
            return Blocks.CRACKED_DEEPSLATE_TILES.defaultBlockState();
        }
        return DECK;
    }

    private static void rubble(CityCanvas c, CityPlan.Context plan, long k, int x, int z, int u, int v, int middle) {
        int g = plan.ground();
        double noise = CityPlan.random(k, x, 11, z);
        int height = (int) Math.round(4.5 - Math.abs(v - middle) / 3.0 - Math.abs(u - 6) / 2.5 + noise * 1.6);
        for (int y = 1; y <= height; y++) {
            double r = CityPlan.random(k, x, g + y, z);
            BlockState state = RUBBLE[(int) (r * 1000) % RUBBLE.length];
            if (y == height && r < 0.4) {
                state = Blocks.STONE_BRICK_STAIRS.defaultBlockState().setValue(StairBlock.FACING, Direction.from2DDataValue((int) (r * 40) % 4));
            }
            c.set(x, g + y, z, state);
        }
    }

    private static void gantry(CityCanvas c, CityPlan.Context plan, Frame f, int length) {
        int deck = plan.deck();
        boolean west = f.x(0, 0) < plan.centerX();
        int v = west ? 12 : length - 12;
        int face = west ? v - 1 : v + 1;
        Direction facing = west ? f.along().getOpposite() : f.along();
        for (int u : new int[]{0, 12}) {
            int x = f.x(u, v);
            int z = f.z(u, v);
            if (c.writable(x, z)) {
                for (int y = deck + 1; y <= deck + 6; y++) {
                    c.set(x, y, z, POST);
                }
            }
        }
        for (int u = 0; u <= 12; u++) {
            int x = f.x(u, v);
            int z = f.z(u, v);
            if (c.writable(x, z)) {
                c.set(x, deck + 7, z, CONCRETE);
                if (u >= 5 && u <= 7) {
                    c.set(x, deck + 5, z, CONCRETE);
                    c.set(x, deck + 6, z, CONCRETE);
                }
            }
        }
        c.decor(f.x(6, face), deck + 5, f.z(6, face), "road_sign_downtown", facing);
    }

    private static void ramp(CityCanvas c, CityPlan.Context plan, CityPlan.Span span, Frame f, int length) {
        int deck = plan.deck();
        int g = plan.ground();
        for (int v = 0; v < length; v++) {
            int s = span.outward() > 0 ? v : length - 1 - v;
            int half = (int) Math.round(2 * (deck - (deck - g) * (s + 0.5) / length));
            int top = (half + 1) / 2;
            boolean slab = (half & 1) == 1;
            for (int u = 0; u < CityPlan.BAND; u++) {
                int x = f.x(u, v);
                int z = f.z(u, v);
                if (!c.writable(x, z)) {
                    continue;
                }
                boolean edge = u == 0 || u == 12;
                for (int y = g + 1; y < top; y++) {
                    c.set(x, y, z, edge ? WALL : STONE);
                }
                if (edge) {
                    c.set(x, top, z, WALL);
                    if (top > g + 1) {
                        c.decor(x, top + 1, z, "concrete_barrier", span.alongX() ? Direction.NORTH : Direction.EAST);
                    }
                } else if (slab) {
                    c.set(x, top, z, DECK_SLAB);
                } else {
                    c.set(x, top, z, u == 6 && v % 6 < 3 ? WHITE : deckSurface(plan, x, z));
                }
            }
        }
    }

    public static int blend(CityPlan.Context plan, List<CityPlan.Rect> near, int x, int z, int natural) {
        double best = CityPlan.BLEND_MAX + 1;
        for (CityPlan.Rect rect : near) {
            best = Math.min(best, rect.distance(x, z));
        }
        double reach = Math.max(CityPlan.BLEND, Math.min(CityPlan.BLEND_MAX, Math.abs(natural - plan.ground()) * 1.8));
        if (best > reach) {
            return natural;
        }
        best *= 1.0 + 0.7 * swell(plan, x, z);
        if (best > reach) {
            return natural;
        }
        return (int) Math.round(plan.ground() + (natural - plan.ground()) * smooth(best / reach));
    }

    private static double swell(CityPlan.Context plan, int x, int z) {
        int cx = Math.floorDiv(x, SWELL);
        int cz = Math.floorDiv(z, SWELL);
        double fx = smooth((x - cx * SWELL) / (double) SWELL);
        double fz = smooth((z - cz * SWELL) / (double) SWELL);
        double north = chance(plan, cx, 3, cz, 61) * (1 - fx) + chance(plan, cx + 1, 3, cz, 61) * fx;
        double south = chance(plan, cx, 3, cz + 1, 61) * (1 - fx) + chance(plan, cx + 1, 3, cz + 1, 61) * fx;
        return north * (1 - fz) + south * fz;
    }

    private static double smooth(double t) {
        return t * t * (3 - 2 * t);
    }

    private static BlockState scree(BlockState top, int x, int y, int z) {
        if (!top.is(Blocks.STONE)) {
            return top;
        }
        int roll = Math.floorMod(Mth.getSeed(x, y, z) >> 5, 20);
        return roll < 11 ? top : roll < 14 ? Blocks.ANDESITE.defaultBlockState() : roll < 17 ? GRAVEL : roll < 19 ? Blocks.COARSE_DIRT.defaultBlockState()
                : Blocks.COBBLESTONE.defaultBlockState();
    }

    private static void bank(CityCanvas c, CityPlan.Context plan, List<CityPlan.Rect> near, int x, int z) {
        int water = c.surface(x, z);
        int bottom = water;
        while (bottom > water - 24 && !c.get(x, bottom, z).getFluidState().isEmpty()) {
            bottom--;
        }
        int target = blend(plan, near, x, z, bottom);
        if (target <= bottom) {
            return;
        }
        for (int y = bottom + 1; y <= target; y++) {
            boolean dry = y > water;
            c.set(x, y, z, y == target ? (dry ? GRASS : GRAVEL) : dry ? DIRT : STONE);
        }
    }

    public static int ground(CityCanvas c, int x, int z) {
        int top = c.surface(x, z);
        for (int y = top; y > top - DEPTH; y--) {
            if (!loose(c.get(x, y, z))) {
                return y;
            }
        }
        return top;
    }

    private static int settle(CityCanvas c, int x, int z, int target, BlockState under) {
        int floor = target - 1;
        while (floor > target - DEPTH && loose(c.get(x, floor, z))) {
            floor--;
        }
        if (floor == target - 1) {
            return target;
        }
        if (floor <= target - DEPTH || !c.get(x, floor, z).getFluidState().isEmpty()) {
            for (int y = target - 1; y > Math.max(floor, target - 5); y--) {
                c.set(x, y, z, under);
            }
            return target;
        }
        for (int y = target; y > floor; y--) {
            c.set(x, y, z, AIR);
        }
        return floor;
    }

    private static boolean loose(BlockState state) {
        return state.isAir() || state.getFluidState().isEmpty() && (!state.blocksMotion() || tree(state));
    }

    private static boolean tree(BlockState state) {
        return state.is(BlockTags.LEAVES) || state.is(BlockTags.LOGS);
    }

    public static boolean levels(CityPlan.Context plan, List<CityPlan.Rect> near, List<CityPlan.Rect> trails, int x, int z, int natural) {
        for (CityPlan.Rect rect : near) {
            if (rect.distance(x, z) <= Clearings.CROWN) {
                return true;
            }
        }
        for (CityPlan.Rect rect : trails) {
            if (rect.distance(x, z) <= 2) {
                return true;
            }
        }
        return blend(plan, near, x, z, natural) != natural;
    }

    public static void shape(CityCanvas c, int x, int z, int natural, int target) {
        if (natural == target) {
            return;
        }
        for (int y = natural + 1, end = c.surface(x, z) + COVER; y <= end; y++) {
            BlockState above = c.get(x, y, z);
            if (!above.isAir() && !tree(above)) {
                c.set(x, y, z, AIR);
            }
        }
        BlockState top = c.get(x, natural, z);
        BlockState under = c.get(x, natural - 1, z);
        if (top.isAir() || !top.getFluidState().isEmpty()) {
            top = GRASS;
        }
        if (under.isAir() || !under.getFluidState().isEmpty() || under.is(Blocks.GRASS_BLOCK)) {
            under = DIRT;
        }
        top = scree(top, x, target, z);
        if (target < natural) {
            for (int y = target + 1; y <= natural; y++) {
                c.set(x, y, z, AIR);
            }
            c.set(x, settle(c, x, z, target, under), z, top);
        } else {
            for (int y = natural; y < target; y++) {
                c.set(x, y, z, under);
            }
            c.set(x, target, z, top);
        }
    }

    public static void edge(CityCanvas c, CityPlan.Context plan, CityPlan.Rect tile, List<CityPlan.Rect> near, List<CityPlan.Rect> trails) {
        for (int x = tile.x0(); x <= tile.x1(); x++) {
            for (int z = tile.z0(); z <= tile.z1(); z++) {
                if (!c.writable(x, z) || inside(near, x, z) || inside(trails, x, z)) {
                    continue;
                }
                if (c.wet(x, z)) {
                    bank(c, plan, near, x, z);
                    continue;
                }
                int natural = ground(c, x, z);
                shape(c, x, z, natural, blend(plan, near, x, z, natural));
            }
        }
    }

    private static boolean inside(List<CityPlan.Rect> rects, int x, int z) {
        for (CityPlan.Rect rect : rects) {
            if (rect.contains(x, z)) {
                return true;
            }
        }
        return false;
    }

    private static void trail(CityCanvas c, CityPlan.Context plan, CityPlan.Street s, List<CityPlan.Rect> near) {
        CityPlan.Rect a = s.area();
        Frame f = s.node() ? new Frame(a.x0(), a.z0(), true) : new Frame(a.x0(), a.z0(), s.alongX());
        int length = s.node() ? CityPlan.BAND : s.length();
        boolean track = s.style() == CityPlan.Style.TRACK;
        for (int v = 0; v < length; v++) {
            int far = s.node() ? 0 : s.outward() > 0 ? v : length - 1 - v;
            double keep = track ? 0.6 - 0.55 * far / length : 1.0 - 0.3 * far / length;
            for (int u = 0; u < CityPlan.BAND; u++) {
                int x = f.x(u, v);
                int z = f.z(u, v);
                if (!c.writable(x, z) || c.wet(x, z)) {
                    continue;
                }
                int natural = ground(c, x, z);
                int target = blend(plan, near, x, z, natural);
                shape(c, x, z, natural, target);
                boolean road = s.node() ? (u >= 3 && u <= 9) || (v >= 3 && v <= 9) : track ? u >= 4 && u <= 8 : u >= 3 && u <= 9;
                if (!road) {
                    continue;
                }
                double r = chance(plan, x, 7, z, 8);
                if (r >= keep) {
                    continue;
                }
                BlockState top;
                if (track) {
                    top = r < keep * 0.5 ? Blocks.DIRT_PATH.defaultBlockState() : r < keep * 0.8 ? Blocks.COARSE_DIRT.defaultBlockState() : GRAVEL;
                } else {
                    top = r < keep * 0.7 ? asphalt(plan, x, z, true) : r < keep * 0.85 ? GRAVEL : Blocks.COARSE_DIRT.defaultBlockState();
                    if (!s.node() && u == 6 && v % 5 < 2 && r < keep * 0.4) {
                        top = WHITE;
                    }
                }
                c.set(x, target, z, top);
            }
        }
    }
}
