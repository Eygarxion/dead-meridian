package com.eygarxion.deadmeridian.world.town;

import com.eygarxion.deadmeridian.world.city.CityCanvas;
import com.eygarxion.deadmeridian.world.city.CityPainter;
import com.eygarxion.deadmeridian.world.city.CityPlan;
import net.minecraft.core.Direction;
import net.minecraft.world.level.block.Blocks;
import net.minecraft.world.level.block.SnowLayerBlock;
import net.minecraft.world.level.block.state.BlockState;

import java.util.List;
import java.util.Map;

final class TownPainter {
    private static final int LAST = TownPlan.BAND - 1;
    private static final int MIDDLE = TownPlan.BAND / 2;
    private static final int CURB = 2;
    private static final BlockState DIRT = Blocks.DIRT.defaultBlockState();
    private static final BlockState SAND = Blocks.SAND.defaultBlockState();
    private static final BlockState MOSS = Blocks.MOSS_BLOCK.defaultBlockState();
    private static final BlockState GRASS = Blocks.GRASS_BLOCK.defaultBlockState();
    private static final BlockState TUFT = Blocks.SHORT_GRASS.defaultBlockState();
    private static final BlockState FERN = Blocks.FERN.defaultBlockState();
    private static final BlockState CARPET = Blocks.MOSS_CARPET.defaultBlockState();
    private static final BlockState BUSH = Blocks.AZALEA.defaultBlockState();
    private static final BlockState SCRUB = Blocks.DEAD_BUSH.defaultBlockState();
    private static final BlockState[] RUBBLE = {Blocks.COBBLESTONE.defaultBlockState(), Blocks.ANDESITE.defaultBlockState(),
            Blocks.LIGHT_GRAY_CONCRETE.defaultBlockState(), Blocks.GRAVEL.defaultBlockState(), Blocks.STONE_BRICKS.defaultBlockState()};
    private static final String[] CORPSES = {"corpse_bitten", "corpse_legless", "corpse_torso", "corpse_skeleton", "body_bag", "corpse_axe"};
    private static final String[] LITTER = {"scattered_papers", "debris", "broken_glass", "dead_leaves", "dead_leaves", "blood_pool", "shell_casings"};
    private static final Map<String, int[]> WIDE = Map.of("ambulance", new int[]{2, 5}, "truck_cab", new int[]{3, 4}, "garbage_truck",
            new int[]{3, 7}, "city_bus", new int[]{3, 10}, "city_bus_wrecked", new int[]{3, 10}, "school_bus_burnt", new int[]{3, 10},
            "military_truck", new int[]{3, 7}, "military_jeep", new int[]{2, 4});
    private static final String[] BUSES = {"city_bus", "city_bus_wrecked", "school_bus_burnt"};

    private final CityCanvas canvas;
    private final CityPlan.Context context;
    private final TownPlan.Street street;
    private final TownStyle style;
    private final List<CityPlan.Rect> near;
    private final int ground;
    private final boolean[][] taken = new boolean[TownPlan.BAND][TownPlan.LOT];

    TownPainter(CityCanvas canvas, CityPlan.Context context, TownPlan.Street street, TownStyle style, List<CityPlan.Rect> near) {
        this.canvas = canvas;
        this.context = context;
        this.street = street;
        this.style = style;
        this.near = near;
        this.ground = context.ground();
    }

    void paint() {
        switch (street.kind()) {
            case NODE -> junction();
            case EXIT -> exit();
            default -> {
                segment();
                furnish();
            }
        }
    }

    private int x(int u, int v) {
        return street.area().x0() + (street.alongX() ? v : u);
    }

    private int z(int u, int v) {
        return street.area().z0() + (street.alongX() ? u : v);
    }

    private Direction across() {
        return street.alongX() ? Direction.SOUTH : Direction.EAST;
    }

    private Direction along() {
        return street.alongX() ? Direction.EAST : Direction.SOUTH;
    }

    private double roll(int x, int salt, int z) {
        return CityPlan.random(context.seed() + salt * 0x51ED27L, x, salt, z);
    }

    private double pick(int salt) {
        return CityPlan.random(street.key(), salt, 7, 0);
    }

    private double patch(int x, int z, int cell, int salt) {
        int a = Math.floorDiv(x, cell);
        int b = Math.floorDiv(z, cell);
        double fx = Math.floorMod(x, cell) / (double) cell;
        double fz = Math.floorMod(z, cell) / (double) cell;
        fx = fx * fx * (3 - 2 * fx);
        fz = fz * fz * (3 - 2 * fz);
        double top = roll(a, salt, b) * (1 - fx) + roll(a + 1, salt, b) * fx;
        double low = roll(a, salt, b + 1) * (1 - fx) + roll(a + 1, salt, b + 1) * fx;
        return top * (1 - fz) + low * fz;
    }

    private double wear(int x, int z, int salt) {
        double mixed = patch(x, z, 5, salt) * 0.72 + roll(x, salt + 40, z) * 0.28;
        return 0.5 + (mixed - 0.5) * 1.4;
    }

    private BlockState road(int x, int z) {
        return style.road().worn(wear(x, z, 71), roll(x, 3, z));
    }

    private BlockState walk(int x, int z) {
        return style.walk().worn(wear(x, z, 72), roll(x, 4, z));
    }

    private void lay(int x, int z, BlockState top, boolean road) {
        double depth = patch(x, z, 7, 61) * 0.7 + patch(x, z, 3, 62) * 0.3;
        boolean covered = depth < style.coverShare();
        BlockState cover = top;
        if (covered) {
            cover = switch (style.cover()) {
                case SAND -> SAND;
                case MOSS -> roll(x, 63, z) < 0.6 ? MOSS : GRASS;
                default -> top;
            };
        }
        canvas.set(x, ground, z, cover);
        boolean soft = cover.is(Blocks.GRASS_BLOCK) || cover.is(Blocks.MOSS_BLOCK) || cover.is(Blocks.PODZOL);
        if (covered && style.cover() == TownStyle.Cover.SNOW) {
            int layers = 1 + (int) Math.min(3, (style.coverShare() - depth) * (road ? 9 : 14));
            canvas.set(x, ground + 1, z, Blocks.SNOW.defaultBlockState().setValue(SnowLayerBlock.LAYERS, layers));
        } else if (soft && roll(x, 64, z) < (style.cover() == TownStyle.Cover.MOSS ? 0.5 : 0.3)) {
            double plant = roll(x, 65, z);
            canvas.set(x, ground + 1, z, plant < 0.68 ? TUFT : plant < 0.84 ? FERN : plant < 0.97 || road ? CARPET : BUSH);
        } else if (cover.is(Blocks.SAND) && roll(x, 64, z) < 0.03) {
            canvas.set(x, ground + 1, z, SCRUB);
        }
    }

    private void segment() {
        int length = street.length();
        boolean ring = street.kind() == TownPlan.Kind.RING;
        for (int u = 0; u <= LAST; u++) {
            for (int v = 0; v < length; v++) {
                int x = x(u, v);
                int z = z(u, v);
                if (!canvas.writable(x, z)) {
                    continue;
                }
                CityPainter.prepare(canvas, x, z, ground, DIRT);
                boolean open = ring && (street.outward() > 0 ? u <= CURB : u >= LAST - CURB);
                boolean road = u > CURB && u < LAST - CURB;
                BlockState top;
                if (open) {
                    top = style.verge().at(roll(x, 1, z));
                } else if (road) {
                    boolean line = u == MIDDLE && v % 6 < 3 && roll(x, 2, z) > 0.25;
                    top = line ? style.paint() : road(x, z);
                } else {
                    top = u == CURB || u == LAST - CURB ? style.curb().at(roll(x, 4, z)) : walk(x, z);
                }
                lay(x, z, top, road);
            }
        }
    }

    private void junction() {
        int sides = street.sides();
        for (int i = 0; i <= LAST; i++) {
            for (int j = 0; j <= LAST; j++) {
                int x = street.area().x0() + i;
                int z = street.area().z0() + j;
                if (!canvas.writable(x, z)) {
                    continue;
                }
                CityPainter.prepare(canvas, x, z, ground, DIRT);
                boolean inI = i > CURB && i < LAST - CURB;
                boolean inJ = j > CURB && j < LAST - CURB;
                boolean north = inI && j <= CURB && (sides & 1) != 0;
                boolean east = inJ && i >= LAST - CURB && (sides & 2) != 0;
                boolean south = inI && j >= LAST - CURB && (sides & 4) != 0;
                boolean west = inJ && i <= CURB && (sides & 8) != 0;
                boolean road = inI && inJ || north || east || south || west;
                BlockState top;
                if (road) {
                    boolean zebra = (north || south) && i % 2 == 0 && j % LAST != 0 || (east || west) && j % 2 == 0 && i % LAST != 0;
                    top = zebra && roll(x, 2, z) > 0.22 ? Blocks.WHITE_CONCRETE.defaultBlockState() : road(x, z);
                } else {
                    int edge = Math.min(Math.min(i, LAST - i), Math.min(j, LAST - j));
                    boolean rim = inI || inJ ? edge == CURB : Math.max(edgeOf(i), edgeOf(j)) == CURB;
                    top = rim ? style.curb().at(roll(x, 4, z)) : walk(x, z);
                }
                lay(x, z, top, road);
            }
        }
        int y = ground + 1;
        CityPlan.Rect a = street.area();
        if (Integer.bitCount(sides) >= 3 && pick(1) < 0.75) {
            canvas.decor(a.x0() + 1, y, a.z0() + 1, "traffic_light", Direction.EAST);
            canvas.decor(a.x1() - 1, y, a.z1() - 1, "traffic_light", Direction.WEST);
        } else {
            canvas.decor(a.x0() + 1, y, a.z0() + 1, "stop_sign", Direction.SOUTH);
        }
        if (pick(2) < 0.18) {
            car("sedan_crashed", street.alongX() ? along() : along().getOpposite(), a.x0() + 5, a.z0() + 5);
        }
    }

    private static int edgeOf(int i) {
        return Math.min(i, LAST - i);
    }

    private void exit() {
        int length = street.length();
        for (int v = 0; v < length; v++) {
            int far = street.outward() > 0 ? v : length - 1 - v;
            double keep = 1.0 - (double) far / length;
            for (int u = 0; u <= LAST; u++) {
                int x = x(u, v);
                int z = z(u, v);
                if (!canvas.writable(x, z) || canvas.wet(x, z)) {
                    continue;
                }
                int natural = CityPainter.ground(canvas, x, z);
                int target = CityPainter.blend(context, near, x, z, natural);
                CityPainter.shape(canvas, x, z, natural, target);
                if (u <= CURB || u >= LAST - CURB) {
                    continue;
                }
                double roll = roll(x, 7, z);
                double worn = patch(x, z, 4, 8) * 0.6 + roll * 0.4;
                if (worn < keep * 0.95) {
                    canvas.set(x, target, z, roll < keep ? u == MIDDLE && v % 6 < 3 ? style.paint() : road(x, z)
                            : style.cover() == TownStyle.Cover.SAND ? Blocks.SANDSTONE.defaultBlockState() : Blocks.GRAVEL.defaultBlockState());
                } else if (worn < keep * 0.95 + 0.12) {
                    canvas.set(x, target, z, Blocks.COARSE_DIRT.defaultBlockState());
                }
            }
        }
    }

    private boolean claim(int u, int v, int width, int length) {
        for (int pass = 0; pass < 2; pass++) {
            for (int du = 0; du < width; du++) {
                for (int dv = 0; dv < length; dv++) {
                    if (u + du < 0 || v + dv < 0 || u + du > LAST || v + dv >= street.length() || pass == 0 && taken[u + du][v + dv]) {
                        return false;
                    }
                    taken[u + du][v + dv] |= pass == 1;
                }
            }
        }
        return true;
    }

    private void prop(String id, int u, int v, Direction facing) {
        canvas.decor(x(u, v), ground + 1, z(u, v), id, facing);
    }

    private void furnish() {
        boolean ring = street.kind() == TownPlan.Kind.RING;
        boolean left = !ring || street.outward() < 0;
        boolean right = !ring || street.outward() > 0;
        Direction in = across();
        if (left && claim(1, 9, 1, 1)) {
            prop("street_lamp", 1, 9, in);
        }
        if (right && claim(LAST - 1, 26, 1, 1)) {
            prop("street_lamp", LAST - 1, 26, in.getOpposite());
        }
        for (int n = 0; n < 4; n++) {
            boolean near = n % 2 == 0;
            int v = 4 + n * 8 + (int) (pick(30 + n) * 3);
            if (pick(20 + n) < (ring && (near ? !left : !right) ? 0.85 : 0.55) && claim(near ? 0 : LAST - 1, v - 1, 2, 3)) {
                tree(near ? 0 : LAST, v, near ? 1 : -1, n);
            }
        }
        for (int n = 0; n < 5; n++) {
            boolean near = pick(40 + n) < 0.5;
            int v = 2 + n * 7 + (int) (pick(50 + n) * 4);
            int u = near ? 0 : LAST;
            if ((near ? left : right) && pick(60 + n) < 0.6 && claim(u, v, 1, 1)) {
                prop(style.props().get((int) (pick(70 + n) * style.props().size())), u, v, near ? in : in.getOpposite());
            }
        }
        event();
        litter();
    }

    private void event() {
        double kind = pick(80);
        boolean main = street.kind() == TownPlan.Kind.STREET;
        if (main && kind < 0.12) {
            blockade(8 + (int) (pick(81) * 16));
        } else if (main && kind < 0.24) {
            int u = 3 + (int) (pick(85) * 4);
            int v = 4 + (int) (pick(83) * 18);
            if (claim(u, v, 3, 10)) {
                car(BUSES[(int) (pick(82) * BUSES.length)], pick(84) < 0.5 ? along() : along().getOpposite(), x(u, v), z(u, v));
            }
        }
        if (kind > 0.8) {
            heap(4 + (int) (pick(86) * 24), pick(87) < 0.5 ? 2 : 8);
        }
        traffic(main && kind < 0.24 ? 0.15 : 0.42);
    }

    private static int[] size(String id) {
        return WIDE.getOrDefault(id, id.startsWith("suv") || id.startsWith("offroad") ? new int[]{2, 4} : new int[]{2, 3});
    }

    private void traffic(double share) {
        for (int side = 0; side < 2; side++) {
            int cursor = 1 + (int) (pick(90 + side) * 7);
            for (int n = 0; n < 4; n++) {
                String id = style.cars().get((int) (pick(100 + side * 10 + n) * style.cars().size()));
                int[] size = size(id);
                int u = side == 0 ? CURB + 1 : LAST - CURB - size[0];
                if (pick(120 + side * 10 + n) < share && claim(u, cursor, size[0], size[1])) {
                    car(id, side == 0 ^ street.alongX() ? along() : along().getOpposite(), x(u, cursor), z(u, cursor));
                }
                cursor += size[1] + 2 + (int) (pick(140 + side * 10 + n) * 6);
            }
        }
    }

    private void blockade(int v) {
        for (int u = 0; u <= LAST; u++) {
            boolean kerb = u < CURB || u > LAST - CURB;
            if (u != MIDDLE + 1 && claim(u, v, 1, 1)) {
                prop(kerb ? "czech_hedgehog" : "concrete_barrier", u, v, along());
            }
            if (!kerb && u % 3 == 0 && claim(u, v - 1, 1, 1)) {
                prop("sandbag", u, v - 1, along());
            }
        }
        String id = pick(88) < 0.5 ? "military_jeep" : "police_car";
        if (claim(3, v + 3, size(id)[0], size(id)[1])) {
            car(id, along(), x(3, v + 3), z(3, v + 3));
        }
        if (claim(8, v + 2, 1, 2)) {
            prop("corpse_soldier", 8, v + 3, along().getOpposite());
        }
        if (claim(9, v + 5, 1, 1)) {
            prop("ammo_crate", 9, v + 5, across());
        }
    }

    private void heap(int v, int u) {
        if (!claim(u, v, 4, 5)) {
            return;
        }
        for (int du = 0; du < 4; du++) {
            for (int dv = 0; dv < 5; dv++) {
                int x = x(u + du, v + dv);
                int z = z(u + du, v + dv);
                double roll = roll(x, 9, z);
                double core = 1 - (Math.abs(du - 1.5) / 2.5 + Math.abs(dv - 2) / 3.5);
                if (!canvas.writable(x, z) || roll > core + 0.25) {
                    continue;
                }
                canvas.set(x, ground + 1, z, RUBBLE[(int) (roll * 1000) % RUBBLE.length]);
                if (core > 0.55 && roll < 0.45) {
                    canvas.set(x, ground + 2, z, RUBBLE[(int) (roll * 7000) % RUBBLE.length]);
                }
            }
        }
    }

    private void litter() {
        if (pick(190) < 0.3) {
            int u = 4 + (int) (pick(191) * 5);
            int v = 5 + (int) (pick(192) * (street.length() - 12));
            if (claim(u, v, 1, 2)) {
                prop(CORPSES[(int) (pick(193) * CORPSES.length)], u, v + 1, along().getOpposite());
            }
        }
        for (int n = 0; n < 8; n++) {
            int u = (int) (pick(160 + n) * TownPlan.BAND);
            int v = 1 + (int) (pick(170 + n) * (street.length() - 2));
            if (claim(u, v, 1, 1)) {
                prop(LITTER[(int) (pick(180 + n) * LITTER.length)], u, v, n % 2 == 0 ? along() : across());
            }
        }
    }

    private void car(String id, Direction facing, int minX, int minZ) {
        int[] size = size(id);
        int width = size[0];
        int length = size[1];
        int left = (width - 1) / 2;
        int x = switch (facing) {
            case SOUTH -> minX + width - 1 - left;
            case EAST -> minX + length - 1;
            case WEST -> minX;
            default -> minX + left;
        };
        int z = switch (facing) {
            case SOUTH -> minZ + length - 1;
            case EAST -> minZ + left;
            case WEST -> minZ + width - 1 - left;
            default -> minZ;
        };
        canvas.decor(x, ground + 1, z, id, facing);
    }

    private void tree(int u, int v, int lean, int salt) {
        BlockState log = style.log();
        BlockState leaves = style.leaves();
        double r = pick(200 + salt);
        int height = switch (style.tree()) {
            case PALM -> 6 + (int) (r * 3);
            case SPRUCE -> 6 + (int) (r * 4);
            case WILD -> 6 + (int) (r * 5);
            default -> 4 + (int) (r * 3);
        };
        for (int y = 1; y <= height; y++) {
            put(u, y, v, log);
        }
        soil(u, v);
        switch (style.tree()) {
            case PALM -> {
                put(u, height + 1, v, leaves);
                for (Direction side : Direction.Plane.HORIZONTAL) {
                    int du = side.getStepX();
                    int dv = side.getStepZ();
                    put(u + du, height + 1, v + dv, leaves);
                    put(u + du * 2, height + 1, v + dv * 2, leaves);
                    put(u + du * 3, height, v + dv * 3, leaves);
                }
            }
            case SPRUCE -> {
                put(u, height + 1, v, leaves);
                for (int y = 2; y <= height; y++) {
                    crown(u, y, v, (height - y) % 2 == 0 ? 1.2 : Math.min(2.6, 1.6 + (height - y) / 4.0), leaves);
                }
            }
            default -> {
                double reach = style.tree() == TownStyle.Tree.WILD ? 3.1 : 2.4;
                int middle = u + lean * (int) (reach - 1);
                for (int dy = -1; dy <= reach + 0.5; dy++) {
                    double lift = dy < 0 ? 1.1 : dy * dy * 0.36;
                    crown(middle, height + dy, v, Math.max(0.8, reach + 0.4 - lift), leaves);
                }
            }
        }
    }

    private void soil(int u, int v) {
        for (int du = -1; du <= 1; du++) {
            for (int dv = -1; dv <= 1; dv++) {
                int x = x(u + du, v + dv);
                int z = z(u + du, v + dv);
                if (u + du >= 0 && u + du <= LAST && canvas.writable(x, z)) {
                    canvas.set(x, ground, z, style.verge().at(roll(x, 11, z)));
                }
            }
        }
    }

    private void crown(int u, int y, int v, double radius, BlockState leaves) {
        int reach = (int) Math.ceil(radius);
        for (int du = -reach; du <= reach; du++) {
            for (int dv = -reach; dv <= reach; dv++) {
                double edge = radius - roll(x(u + du, v + dv), 12 + y, z(u + du, v + dv)) * 0.6;
                if (du * du + dv * dv <= edge * edge) {
                    put(u + du, y, v + dv, leaves);
                }
            }
        }
    }

    private void put(int u, int y, int v, BlockState state) {
        int x = x(u, v);
        int z = z(u, v);
        if (canvas.writable(x, z) && (canvas.get(x, ground + y, z).isAir() || !state.is(style.leaves().getBlock()))) {
            canvas.set(x, ground + y, z, state);
        }
    }
}
