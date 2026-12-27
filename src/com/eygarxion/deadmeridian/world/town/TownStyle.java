package com.eygarxion.deadmeridian.world.town;

import net.minecraft.world.level.block.Block;
import net.minecraft.world.level.block.Blocks;
import net.minecraft.world.level.block.LeavesBlock;
import net.minecraft.world.level.block.state.BlockState;

import java.util.List;
import java.util.Map;

public record TownStyle(Mix road, Mix walk, Mix curb, Mix verge, BlockState paint, Tree tree, Cover cover, double coverShare, List<String> cars,
                        List<String> props) {
    public enum Tree { BROADLEAF, BIRCH, PALM, SPRUCE, DEAD, WILD }

    public enum Cover { NONE, SAND, SNOW, MOSS }

    public record Mix(BlockState[] states, double[] shares) {
        public static Mix of(Object... pairs) {
            BlockState[] states = new BlockState[pairs.length / 2];
            double[] shares = new double[states.length];
            double total = 0;
            for (int i = 0; i < states.length; i++) {
                states[i] = ((Block) pairs[i * 2]).defaultBlockState();
                total += ((Number) pairs[i * 2 + 1]).doubleValue();
                shares[i] = total;
            }
            for (int i = 0; i < shares.length; i++) {
                shares[i] /= total;
            }
            return new Mix(states, shares);
        }

        public BlockState at(double roll) {
            for (int i = 0; i < shares.length; i++) {
                if (roll < shares[i]) {
                    return states[i];
                }
            }
            return states[states.length - 1];
        }

        public BlockState worn(double wear, double roll) {
            return wear < shares[0] ? states[0] : at(shares[0] + roll * (1 - shares[0]));
        }
    }

    private static final Mix ASPHALT = Mix.of(Blocks.GRAY_CONCRETE, 78, Blocks.BLACK_CONCRETE, 5, Blocks.ANDESITE, 6, Blocks.COBBLESTONE, 3,
            Blocks.GRAY_CONCRETE_POWDER, 6, Blocks.GRAVEL, 2);
    private static final Mix PAVEMENT = Mix.of(Blocks.SMOOTH_STONE, 70, Blocks.STONE, 8, Blocks.ANDESITE, 9, Blocks.STONE_BRICKS, 6,
            Blocks.CRACKED_STONE_BRICKS, 4, Blocks.MOSS_BLOCK, 3);
    private static final Mix GREEN = Mix.of(Blocks.GRASS_BLOCK, 80, Blocks.COARSE_DIRT, 12, Blocks.MOSS_BLOCK, 5, Blocks.PODZOL, 3);
    private static final BlockState WHITE = Blocks.WHITE_CONCRETE.defaultBlockState();
    private static final BlockState YELLOW = Blocks.YELLOW_CONCRETE.defaultBlockState();
    private static final List<String> CARS = List.of("sedan_crashed", "sedan_burnt", "sedan_blue", "taxi", "hatchback_stripped", "suv_black",
            "suv_black_burnt", "hatchback_overgrown", "offroad_tan", "sedan_blue", "police_car", "sedan_crashed");
    private static final List<String> PROPS = List.of("trash_bin", "metal_bench", "newspaper_box", "mailbox", "fire_hydrant", "wooden_bench",
            "trash_bin", "traffic_cone");

    private static final Map<String, TownStyle> STYLES = Map.of(
            "brick", new TownStyle(ASPHALT, PAVEMENT, Mix.of(Blocks.POLISHED_ANDESITE, 8, Blocks.STONE_BRICKS, 2), GREEN, YELLOW, Tree.BROADLEAF,
                    Cover.MOSS, 0.27, CARS, PROPS),
            "estate", new TownStyle(ASPHALT, Mix.of(Blocks.LIGHT_GRAY_CONCRETE, 70, Blocks.SMOOTH_STONE, 14, Blocks.ANDESITE, 8, Blocks.GRAVEL, 4,
                    Blocks.MOSS_BLOCK, 4), Mix.of(Blocks.STONE, 7, Blocks.ANDESITE, 3), GREEN, WHITE, Tree.BIRCH, Cover.MOSS, 0.3,
                    List.of("sedan_burnt", "hatchback_stripped", "sedan_blue", "hatchback_stripped", "sedan_crashed", "hatchback_overgrown",
                            "garbage_truck", "suv_black_burnt", "sedan_blue", "ambulance"), PROPS),
            "desert", new TownStyle(Mix.of(Blocks.GRAY_CONCRETE, 72, Blocks.LIGHT_GRAY_CONCRETE, 6, Blocks.SMOOTH_SANDSTONE, 6, Blocks.GRAVEL, 6,
                    Blocks.ANDESITE, 6, Blocks.SANDSTONE, 4), Mix.of(Blocks.CUT_SANDSTONE, 56, Blocks.SMOOTH_SANDSTONE, 30, Blocks.SANDSTONE, 14),
                    Mix.of(Blocks.SMOOTH_SANDSTONE, 6, Blocks.CHISELED_SANDSTONE, 1), Mix.of(Blocks.SAND, 82, Blocks.COARSE_DIRT, 8,
                    Blocks.SANDSTONE, 10), WHITE, Tree.PALM, Cover.SAND, 0.34,
                    List.of("offroad_tan", "sedan_crashed", "hatchback_stripped", "offroad_flipped", "sedan_burnt", "offroad_tan", "truck_cab",
                            "sedan_blue"), List.of("trash_bin", "wooden_bench", "traffic_cone", "mailbox", "wooden_bench")),
            "winter", new TownStyle(Mix.of(Blocks.GRAY_CONCRETE, 72, Blocks.ANDESITE, 9, Blocks.COBBLESTONE, 8, Blocks.STONE, 6, Blocks.GRAVEL, 5),
                    Mix.of(Blocks.STONE_BRICKS, 64, Blocks.COBBLESTONE, 12, Blocks.ANDESITE, 12, Blocks.CRACKED_STONE_BRICKS, 12),
                    Mix.of(Blocks.POLISHED_ANDESITE, 1), Mix.of(Blocks.GRASS_BLOCK, 70, Blocks.PODZOL, 18, Blocks.COARSE_DIRT, 12), WHITE,
                    Tree.SPRUCE, Cover.SNOW, 0.5,
                    List.of("suv_black", "offroad_tan", "sedan_burnt", "suv_black_burnt", "hatchback_stripped", "sedan_blue", "truck_cab"),
                    List.of("wooden_bench", "trash_bin", "mailbox", "wooden_bench", "fire_hydrant")),
            "ruins", new TownStyle(Mix.of(Blocks.GRAY_CONCRETE, 62, Blocks.ANDESITE, 9, Blocks.COBBLESTONE, 7, Blocks.MOSSY_COBBLESTONE, 8,
                    Blocks.GRAVEL, 7, Blocks.COARSE_DIRT, 7), Mix.of(Blocks.SMOOTH_STONE, 58, Blocks.MOSSY_STONE_BRICKS, 14,
                    Blocks.CRACKED_STONE_BRICKS, 9, Blocks.STONE, 8, Blocks.MOSS_BLOCK, 11), Mix.of(Blocks.STONE_BRICKS, 5,
                    Blocks.MOSSY_STONE_BRICKS, 5), Mix.of(Blocks.GRASS_BLOCK, 68, Blocks.MOSS_BLOCK, 20, Blocks.PODZOL, 12), WHITE, Tree.WILD,
                    Cover.MOSS, 0.42, List.of("hatchback_overgrown", "sedan_burnt", "hatchback_overgrown", "suv_black_burnt", "sedan_crashed",
                    "hatchback_stripped", "offroad_flipped"), List.of("trash_bin", "metal_bench", "traffic_cone", "fire_hydrant")));

    public static TownStyle of(String theme) {
        return STYLES.getOrDefault(theme, STYLES.get("brick"));
    }

    public BlockState log() {
        return switch (tree) {
            case BIRCH -> Blocks.BIRCH_LOG.defaultBlockState();
            case PALM, WILD -> Blocks.JUNGLE_LOG.defaultBlockState();
            case SPRUCE -> Blocks.SPRUCE_LOG.defaultBlockState();
            default -> Blocks.OAK_LOG.defaultBlockState();
        };
    }

    public BlockState leaves() {
        Block block = switch (tree) {
            case BIRCH -> Blocks.BIRCH_LEAVES;
            case PALM, WILD -> Blocks.JUNGLE_LEAVES;
            case SPRUCE -> Blocks.SPRUCE_LEAVES;
            default -> Blocks.OAK_LEAVES;
        };
        return block.defaultBlockState().setValue(LeavesBlock.PERSISTENT, true);
    }
}
