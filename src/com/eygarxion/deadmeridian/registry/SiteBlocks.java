package com.eygarxion.deadmeridian.registry;

import com.eygarxion.deadmeridian.block.DecorBlock;
import com.eygarxion.deadmeridian.block.Footprint;
import com.eygarxion.deadmeridian.block.MultiDecorBlock;
import com.eygarxion.deadmeridian.block.SupplyDropBlock;
import com.eygarxion.deadmeridian.block.SupplyDropBlockEntity;
import com.eygarxion.deadmeridian.block.TallDecorBlock;
import com.eygarxion.deadmeridian.block.TransmitterBlock;
import com.eygarxion.deadmeridian.block.VehicleBlock;
import com.eygarxion.deadmeridian.block.VehicleType;
import com.eygarxion.deadmeridian.block.WallPanelBlock;
import com.eygarxion.deadmeridian.block.WallWritingBlock;
import com.eygarxion.deadmeridian.item.VehicleItem;
import net.minecraft.core.registries.Registries;
import net.minecraft.sounds.SoundEvent;
import net.minecraft.world.item.Item;
import net.minecraft.world.level.block.Block;
import net.minecraft.world.level.block.SoundType;
import net.minecraft.world.level.block.entity.BlockEntityType;
import net.minecraft.world.level.block.state.BlockBehaviour;
import net.minecraft.world.level.material.MapColor;
import net.minecraft.world.level.material.PushReaction;
import net.neoforged.neoforge.registries.DeferredBlock;
import net.neoforged.neoforge.registries.DeferredHolder;
import net.neoforged.neoforge.registries.DeferredRegister;

import java.util.ArrayList;
import java.util.List;
import java.util.function.Supplier;

public final class SiteBlocks {
    public static final DeferredRegister.Blocks BLOCKS = DeferredRegister.createBlocks(SiteSetup.ID);
    public static final DeferredRegister.Items ITEMS = DeferredRegister.createItems(SiteSetup.ID);
    public static final DeferredRegister<BlockEntityType<?>> ENTITIES = DeferredRegister.create(Registries.BLOCK_ENTITY_TYPE, SiteSetup.ID);
    public static final DeferredRegister<SoundEvent> SOUNDS = DeferredRegister.create(Registries.SOUND_EVENT, SiteSetup.ID);
    public static final DeferredHolder<SoundEvent, SoundEvent> RADIO_CALL = SOUNDS.register("radio_call", SoundEvent::createVariableRangeEvent);

    public static final DeferredBlock<TallDecorBlock> FUEL_PUMP = pump("fuel_pump");
    public static final DeferredBlock<TallDecorBlock> FUEL_PUMP_BROKEN = pump("fuel_pump_broken");
    public static final DeferredBlock<WallPanelBlock> SIGN_FUEL = panel("sign_fuel", MapColor.COLOR_RED, 1, 1, -15.5, 2, 14.5, 31.5, 14, 16);
    public static final DeferredBlock<WallPanelBlock> PRICE_BOARD = panel("price_board", MapColor.COLOR_BLACK, 2, 3, -31.5, 0.5, 15, 47.5, 47.5, 16);

    public static final DeferredBlock<TransmitterBlock> EMERGENCY_TRANSMITTER = block("emergency_transmitter",
            () -> new TransmitterBlock(BlockBehaviour.Properties.of().mapColor(MapColor.COLOR_GREEN).strength(5.0F, 1200.0F).sound(SoundType.METAL)
                    .noOcclusion().noLootTable().pushReaction(PushReaction.BLOCK)
                    .lightLevel(state -> state.getValue(TransmitterBlock.USED) ? 7 : 0)));
    public static final DeferredBlock<SupplyDropBlock> SUPPLY_DROP = block("supply_drop",
            () -> new SupplyDropBlock(BlockBehaviour.Properties.of().mapColor(MapColor.COLOR_GREEN).strength(2.0F, 1200.0F).sound(SoundType.WOOD)
                    .noOcclusion().noLootTable().pushReaction(PushReaction.BLOCK)));
    public static final DeferredHolder<BlockEntityType<?>, BlockEntityType<SupplyDropBlockEntity>> SUPPLY_DROP_ENTITY = ENTITIES.register("supply_drop",
            () -> BlockEntityType.Builder.of(SupplyDropBlockEntity::new, SUPPLY_DROP.get()).build(null));

    public static final DeferredBlock<MultiDecorBlock> PLANE_WRECK = wreck("plane_wreck", new double[][]{
            {0, 3, -30, 16, 19, -14}, {-3, 3, -14, 19, 28, 38}, {0, 6, 38, 16, 25, 52}, {3, 9, 52, 13, 23, 86}, {7, 20, 60, 9, 42, 84},
            {-14, 17, 72, 22, 19, 84}, {-62, 28, -4, 40, 31, 18}}, new int[][]{
            {0, 0, 0}, {-4, 1, -1}, {-4, 1, 0}, {-4, 1, 1}, {-3, 1, -1}, {-3, 1, 0}, {-3, 1, 1}, {-2, 1, -1}, {-2, 1, 0}, {-2, 1, 1}, {-1, 0, -1},
            {-1, 0, 0}, {-1, 0, 1}, {-1, 0, 2}, {-1, 1, -1}, {-1, 1, 0}, {-1, 1, 1}, {-1, 1, 2}, {-1, 1, 4}, {-1, 1, 5}, {0, 0, -2}, {0, 0, -1},
            {0, 0, 1}, {0, 0, 2}, {0, 0, 3}, {0, 0, 4}, {0, 0, 5}, {0, 1, -2}, {0, 1, -1}, {0, 1, 0}, {0, 1, 1}, {0, 1, 2}, {0, 1, 3}, {0, 1, 4},
            {0, 1, 5}, {0, 2, 3}, {0, 2, 4}, {0, 2, 5}, {1, 0, -1}, {1, 0, 0}, {1, 0, 1}, {1, 0, 2}, {1, 0, 4}, {1, 1, -1}, {1, 1, 0}, {1, 1, 1},
            {1, 1, 2}, {1, 1, 4}, {1, 1, 5}, {2, 1, -1}, {2, 1, 0}, {2, 1, 1}});
    public static final DeferredBlock<MultiDecorBlock> PLANE_WING = wreck("plane_wing", new double[][]{
            {-30, 0, 4, 40, 4, 28}}, new int[][]{
            {0, 0, 0}, {-2, 0, 0}, {-2, 0, 1}, {-1, 0, 0}, {-1, 0, 1}, {0, 0, 1}, {1, 0, 0}, {1, 0, 1}, {2, 0, 0}, {2, 0, 1}});

    public static final DeferredBlock<DecorBlock> BROKEN_LCD_TV = block("broken_lcd_tv",
            () -> new DecorBlock(BlockBehaviour.Properties.of().mapColor(MapColor.COLOR_BLACK).strength(1.0F).sound(SoundType.METAL).noOcclusion()
                    .noLootTable().lightLevel(state -> 4), true, new double[]{0, 0, 6, 16, 15.5, 11}));
    public static final DeferredBlock<DecorBlock> SCHOOL_DESK = block("school_desk",
            () -> new DecorBlock(BlockBehaviour.Properties.of().mapColor(MapColor.WOOD).strength(1.5F).sound(SoundType.WOOD).noOcclusion(), true,
                    new double[]{1, 0, 1, 15, 12, 9}, new double[]{2, 0, 9.5, 14, 8, 15}, new double[]{2, 8, 14, 14, 15, 15.2}));
    public static final DeferredBlock<MultiDecorBlock> BATHTUB = block("bathtub",
            () -> new MultiDecorBlock(BlockBehaviour.Properties.of().mapColor(MapColor.QUARTZ).strength(2.0F).sound(SoundType.STONE).noOcclusion()
                    .pushReaction(PushReaction.BLOCK), new Footprint(new double[][]{{1, 0, -15, 15, 11.6, 15}}, new int[]{0, 0, 0},
                            new int[]{0, 0, -1}), true));
    public static final DeferredBlock<MultiDecorBlock> CORPSE_INMATE = corpse("corpse_inmate", new int[]{0, 1, 0}, 0, 0, 0, 16, 22.5, 16.5);
    public static final DeferredBlock<MultiDecorBlock> DEAD_PIG = corpse("dead_pig", new int[]{0, 0, -1}, 4, 0, -13, 19, 10, 12);
    public static final DeferredBlock<MultiDecorBlock> DEAD_FOX_TORN = corpse("dead_fox_torn", new int[]{0, 0, -1}, 3, 0, -11.5, 16, 7, 16);
    public static final List<DeferredBlock<MultiDecorBlock>> CORPSES = List.of(CORPSE_INMATE, DEAD_PIG, DEAD_FOX_TORN);
    public static final DeferredBlock<WallWritingBlock> WRITING_HELP = writing("blood_writing_help", "help");
    public static final DeferredBlock<WallWritingBlock> WRITING_EVACUATED = writing("blood_writing_evacuated", "evacuated");
    public static final DeferredBlock<VehicleBlock> HELICOPTER_WRECK = vehicle("helicopter_wreck", VehicleType.HELICOPTER);
    public static final DeferredBlock<VehicleBlock> PRISON_BUS = vehicle("prison_bus", VehicleType.PRISON_BUS);

    private SiteBlocks() {
    }

    private static DeferredBlock<TallDecorBlock> pump(String name) {
        return block(name, () -> new TallDecorBlock(BlockBehaviour.Properties.of().mapColor(MapColor.COLOR_RED).strength(2.0F).sound(SoundType.METAL)
                .noOcclusion().pushReaction(PushReaction.DESTROY), new double[]{1, 0, 2.5, 15, 1.6, 13.5},
                new double[]{1.6, 1.6, 3.6, 14.4, 31, 12.4}));
    }

    private static DeferredBlock<WallPanelBlock> panel(String name, MapColor color, int reach, int height, double... box) {
        return block(name, () -> new WallPanelBlock(BlockBehaviour.Properties.of().mapColor(color).strength(1.0F).sound(SoundType.METAL)
                .noCollission().noOcclusion().pushReaction(PushReaction.DESTROY), new Footprint(new double[][]{box}, cells(reach, height))));
    }

    private static DeferredBlock<MultiDecorBlock> wreck(String name, double[][] boxes, int[][] cells) {
        return block(name, () -> new MultiDecorBlock(BlockBehaviour.Properties.of().mapColor(MapColor.METAL).strength(3.0F, 8.0F)
                .sound(SoundType.METAL).noOcclusion().pushReaction(PushReaction.BLOCK).isSuffocating((state, level, pos) -> false)
                .isViewBlocking((state, level, pos) -> false), new Footprint(boxes, cells), true));
    }

    private static DeferredBlock<MultiDecorBlock> corpse(String name, int[] other, double... box) {
        return block(name, () -> new MultiDecorBlock(BlockBehaviour.Properties.of().mapColor(MapColor.TERRACOTTA_WHITE).strength(0.8F)
                .sound(SoundType.MUD).noOcclusion().pushReaction(PushReaction.DESTROY),
                new Footprint(new double[][]{box}, new int[]{0, 0, 0}, other), false));
    }

    private static DeferredBlock<WallWritingBlock> writing(String name, String text) {
        return block(name, () -> new WallWritingBlock(BlockBehaviour.Properties.of().mapColor(MapColor.COLOR_RED).strength(0.2F)
                .sound(SoundType.SLIME_BLOCK).noCollission().noOcclusion().noLootTable().pushReaction(PushReaction.DESTROY), text));
    }

    private static DeferredBlock<VehicleBlock> vehicle(String name, VehicleType type) {
        DeferredBlock<VehicleBlock> block = BLOCKS.register(name, () -> new VehicleBlock(BlockBehaviour.Properties.of().mapColor(MapColor.METAL)
                .strength(3.0F, 8.0F).sound(SoundType.METAL).noOcclusion().pushReaction(PushReaction.BLOCK)
                .isSuffocating((state, level, pos) -> false).isViewBlocking((state, level, pos) -> false), type));
        ITEMS.register(name, () -> new VehicleItem(block.get(), new Item.Properties().stacksTo(1)));
        return block;
    }

    private static int[][] cells(int reach, int height) {
        List<int[]> cells = new ArrayList<>();
        cells.add(new int[]{0, 0, 0});
        for (int y = 0; y < height; y++) {
            for (int x = -reach; x <= reach; x++) {
                if (x != 0 || y != 0) {
                    cells.add(new int[]{x, y, 0});
                }
            }
        }
        return cells.toArray(int[][]::new);
    }

    private static <B extends Block> DeferredBlock<B> block(String name, Supplier<B> factory) {
        DeferredBlock<B> block = BLOCKS.register(name, factory);
        ITEMS.registerSimpleBlockItem(block);
        return block;
    }
}
