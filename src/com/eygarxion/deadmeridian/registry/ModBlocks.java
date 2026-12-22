package com.eygarxion.deadmeridian.registry;

import com.eygarxion.deadmeridian.DeadMeridian;
import com.eygarxion.deadmeridian.block.BackpackBlock;
import com.eygarxion.deadmeridian.block.BarbedWireBlock;
import com.eygarxion.deadmeridian.block.BearTrapBlock;
import com.eygarxion.deadmeridian.block.BroodEggBlock;
import com.eygarxion.deadmeridian.block.CeilingLampBlock;
import com.eygarxion.deadmeridian.block.ConcreteBarrierBlock;
import com.eygarxion.deadmeridian.block.ContainerBlock;
import com.eygarxion.deadmeridian.block.DecorBlock;
import com.eygarxion.deadmeridian.block.FlickeringLampBlock;
import com.eygarxion.deadmeridian.block.FloorDecalBlock;
import com.eygarxion.deadmeridian.block.Footprint;
import com.eygarxion.deadmeridian.block.GreenhouseGlassBlock;
import com.eygarxion.deadmeridian.block.KeycardReaderBlock;
import com.eygarxion.deadmeridian.block.LockerBlock;
import com.eygarxion.deadmeridian.block.MonitorBlock;
import com.eygarxion.deadmeridian.block.MultiDecorBlock;
import com.eygarxion.deadmeridian.block.PipeBlock;
import com.eygarxion.deadmeridian.block.SandbagBlock;
import com.eygarxion.deadmeridian.block.ScreenBlock;
import com.eygarxion.deadmeridian.block.SearchlightBlock;
import com.eygarxion.deadmeridian.block.SeatBlock;
import com.eygarxion.deadmeridian.block.SeatMultiBlock;
import com.eygarxion.deadmeridian.block.SofaBlock;
import com.eygarxion.deadmeridian.block.SpikedBarrelBlock;
import com.eygarxion.deadmeridian.block.SporeBlock;
import com.eygarxion.deadmeridian.block.StorageDecorBlock;
import com.eygarxion.deadmeridian.block.StorageMultiBlock;
import com.eygarxion.deadmeridian.block.StretcherBlock;
import com.eygarxion.deadmeridian.block.TableBlock;
import com.eygarxion.deadmeridian.block.TallDecorBlock;
import com.eygarxion.deadmeridian.block.TrafficConeBlock;
import com.eygarxion.deadmeridian.block.TurretBlock;
import com.eygarxion.deadmeridian.block.TurretBlockEntity;
import com.eygarxion.deadmeridian.block.VehicleBlock;
import com.eygarxion.deadmeridian.block.VehicleType;
import com.eygarxion.deadmeridian.block.WallDecalBlock;
import com.eygarxion.deadmeridian.block.WallPanelBlock;
import com.eygarxion.deadmeridian.block.WallWritingBlock;
import com.eygarxion.deadmeridian.block.WheelchairBlock;
import com.eygarxion.deadmeridian.block.WoodenBarricadeBlock;
import com.eygarxion.deadmeridian.block.WorkbenchBlock;
import com.eygarxion.deadmeridian.item.VehicleItem;
import com.eygarxion.deadmeridian.power.GeneratorBlock;
import java.util.ArrayList;
import java.util.List;
import java.util.function.Function;
import net.minecraft.sounds.SoundEvent;
import net.minecraft.sounds.SoundEvents;
import net.minecraft.world.item.Item;
import net.minecraft.world.level.block.Block;
import net.minecraft.world.level.block.RotatedPillarBlock;
import net.minecraft.world.level.block.SoundType;
import net.minecraft.world.level.block.state.BlockBehaviour;
import net.minecraft.world.level.block.state.properties.BlockStateProperties;
import net.minecraft.world.level.material.MapColor;
import net.minecraft.world.level.material.PushReaction;
import net.neoforged.neoforge.registries.DeferredBlock;
import net.neoforged.neoforge.registries.DeferredRegister;


public final class ModBlocks {
    private static final int[] HERE = {0, 0, 0};
    private static final int[] AHEAD = {0, 0, -1};
    private static final int[] ABOVE = {0, 1, 0};
    private static final int[] SIDE = {1, 0, 0};
    private static final double[] SMALL = {3, 0, 3, 13, 5, 13};
    private static final Footprint MISSILE_FOOTPRINT = new Footprint(new double[][]{{-8, 0, -8, 24, 228, 24}, {-15, 10, -15, 31, 40, 31}}, grid(-1, 1, 0, 14, -1, 1));
    private static final Footprint HOOP = new Footprint(new double[][]{{3, 0, 3, 13, 3, 13}, {6.5, 0, 6.5, 9.5, 54, 9.5}, {6.5, 50, -4, 9.5, 53, 6.5},
            {-16, 32, -6, 32, 64, -4}, {3, 38, -15, 13, 40, -4}, {4.5, 32, -14, 11.5, 38, -6}},
            HERE, new int[]{0, 1, 0}, new int[]{0, 2, 0}, new int[]{0, 3, 0}, new int[]{-1, 2, -1}, new int[]{0, 2, -1}, new int[]{1, 2, -1},
            new int[]{-1, 3, -1}, new int[]{0, 3, -1}, new int[]{1, 3, -1});
    public static final DeferredRegister.Blocks BLOCKS = DeferredRegister.createBlocks(DeadMeridian.MOD_ID);
    public static final DeferredRegister.Items ITEMS = DeferredRegister.createItems(DeadMeridian.MOD_ID);
    public static final List<DeferredBlock<? extends Block>> CORPSES = new ArrayList<>();
    public static final List<DeferredBlock<VehicleBlock>> VEHICLES = new ArrayList<>();

    public static final DeferredBlock<BarbedWireBlock> BARBED_WIRE = block("barbed_wire", BarbedWireBlock::new,
            BlockBehaviour.Properties.of().mapColor(MapColor.METAL).strength(2.0F, 6.0F).sound(SoundType.CHAIN).noCollission().noOcclusion().pushReaction(PushReaction.DESTROY));
    public static final DeferredBlock<WoodenBarricadeBlock> WOODEN_BARRICADE = block("wooden_barricade", WoodenBarricadeBlock::new,
            BlockBehaviour.Properties.of().mapColor(MapColor.WOOD).strength(2.5F, 4.0F).sound(SoundType.WOOD).noOcclusion().ignitedByLava().pushReaction(PushReaction.DESTROY));
    public static final DeferredBlock<BearTrapBlock> BEAR_TRAP = block("bear_trap", BearTrapBlock::new,
            BlockBehaviour.Properties.of().mapColor(MapColor.METAL).strength(3.0F, 6.0F).sound(SoundType.METAL).noCollission().noOcclusion().pushReaction(PushReaction.DESTROY));
    public static final DeferredBlock<SandbagBlock> SANDBAG = block("sandbag", SandbagBlock::new,
            BlockBehaviour.Properties.of().mapColor(MapColor.SAND).strength(1.5F, 8.0F).sound(SoundType.WOOL).noOcclusion());
    public static final DeferredBlock<SpikedBarrelBlock> SPIKED_BARREL = block("spiked_barrel", SpikedBarrelBlock::new,
            BlockBehaviour.Properties.of().mapColor(MapColor.TERRACOTTA_RED).strength(3.5F, 8.0F).sound(SoundType.METAL).noOcclusion());
    public static final DeferredBlock<TrafficConeBlock> TRAFFIC_CONE = block("traffic_cone", TrafficConeBlock::new,
            BlockBehaviour.Properties.of().mapColor(MapColor.COLOR_ORANGE).strength(0.6F).sound(SoundType.WOOL).noOcclusion());
    public static final DeferredBlock<ConcreteBarrierBlock> CONCRETE_BARRIER = block("concrete_barrier", ConcreteBarrierBlock::new,
            BlockBehaviour.Properties.of().mapColor(MapColor.STONE).strength(3.0F, 9.0F).sound(SoundType.STONE).requiresCorrectToolForDrops().noOcclusion());

    public static final DeferredBlock<CeilingLampBlock> CEILING_LAMP = block("ceiling_lamp", CeilingLampBlock::new,
            BlockBehaviour.Properties.of().mapColor(MapColor.SNOW).strength(0.6F).sound(SoundType.GLASS).noOcclusion().lightLevel(state -> state.getValue(BlockStateProperties.LIT) ? 15 : 0));
    public static final DeferredBlock<FlickeringLampBlock> FLICKERING_LAMP = block("flickering_lamp", FlickeringLampBlock::new,
            BlockBehaviour.Properties.of().mapColor(MapColor.SNOW).strength(0.6F).sound(SoundType.GLASS).noOcclusion().noLootTable().randomTicks()
                    .lightLevel(state -> state.getValue(BlockStateProperties.LIT) ? 13 : 0));
    public static final DeferredBlock<StretcherBlock> STRETCHER = block("stretcher", StretcherBlock::new,
            BlockBehaviour.Properties.of().mapColor(MapColor.METAL).strength(1.0F).sound(SoundType.METAL).noOcclusion().pushReaction(PushReaction.DESTROY));
    public static final DeferredBlock<DecorBlock> CASH_REGISTER = block("cash_register", p -> new DecorBlock(p, true, new double[]{1.5, 0, 2, 14.5, 12.5, 14}),
            BlockBehaviour.Properties.of().mapColor(MapColor.COLOR_GRAY).strength(1.5F).sound(SoundType.METAL).noOcclusion());
    public static final DeferredBlock<ScreenBlock> LCD_TV = block("lcd_tv", p -> new ScreenBlock(p, new double[]{0, 0, 6, 16, 15.5, 11}),
            BlockBehaviour.Properties.of().mapColor(MapColor.COLOR_BLACK).strength(1.0F).sound(SoundType.METAL).noOcclusion()
                    .lightLevel(state -> state.getValue(BlockStateProperties.LIT) ? 7 : 0));
    public static final DeferredBlock<MonitorBlock> COMPUTER_MONITOR = block("computer_monitor", p -> new MonitorBlock(p, new double[]{2.5, 0, 2.5, 13.5, 13.5, 13}),
            BlockBehaviour.Properties.of().mapColor(MapColor.COLOR_BLACK).strength(1.0F).sound(SoundType.METAL).noOcclusion()
                    .lightLevel(state -> state.getValue(BlockStateProperties.LIT) ? 6 : 0));
    public static final DeferredBlock<DecorBlock> IV_STAND = block("iv_stand", p -> new DecorBlock(p, true, new double[]{7, 0, 7, 9, 16, 9}, new double[]{3, 0, 3, 13, 2, 13}),
            BlockBehaviour.Properties.of().mapColor(MapColor.METAL).strength(1.0F).sound(SoundType.METAL).noOcclusion());
    public static final DeferredBlock<SeatBlock> WHEELCHAIR = block("wheelchair", p -> new WheelchairBlock(p, 7, new double[]{1, 0, 1, 15, 10, 16}),
            BlockBehaviour.Properties.of().mapColor(MapColor.METAL).strength(1.0F).sound(SoundType.METAL).noOcclusion());
    public static final DeferredBlock<FloorDecalBlock> SCATTERED_PAPERS = block("scattered_papers", FloorDecalBlock::new, decal(MapColor.SNOW, SoundType.WOOL));
    public static final DeferredBlock<FloorDecalBlock> BROKEN_GLASS = block("broken_glass", FloorDecalBlock::new, decal(MapColor.NONE, SoundType.GLASS).noLootTable());
    public static final DeferredBlock<FloorDecalBlock> SHELL_CASINGS = block("shell_casings", FloorDecalBlock::new, decal(MapColor.GOLD, SoundType.CHAIN).noLootTable());
    public static final DeferredBlock<FloorDecalBlock> DEBRIS = block("debris", FloorDecalBlock::new, decal(MapColor.STONE, SoundType.GRAVEL).noLootTable());
    public static final DeferredBlock<FloorDecalBlock> DEAD_LEAVES = block("dead_leaves", FloorDecalBlock::new, decal(MapColor.COLOR_BROWN, SoundType.AZALEA_LEAVES).noLootTable());
    public static final DeferredBlock<FloorDecalBlock> BLOOD_POOL = block("blood_pool", FloorDecalBlock::new, decal(MapColor.COLOR_RED, SoundType.SLIME_BLOCK).noLootTable());
    public static final DeferredBlock<WallDecalBlock> BLOOD_SPLATTER = block("blood_splatter", WallDecalBlock::new, decal(MapColor.COLOR_RED, SoundType.SLIME_BLOCK).noLootTable());
    public static final DeferredBlock<MultiDecorBlock> CORPSE_PATIENT = corpse("corpse_patient", new double[]{0, 0, -14, 16, 8.5, 16}, AHEAD);
    public static final DeferredBlock<MultiDecorBlock> CORPSE_DOCTOR = corpse("corpse_doctor", new double[]{0, 0, -16, 16, 8.5, 16}, AHEAD);
    public static final DeferredBlock<MultiDecorBlock> CORPSE_SITTING = corpse("corpse_sitting", new double[]{0, 0, 0, 16, 30, 16.5}, ABOVE);
    public static final DeferredBlock<MultiDecorBlock> CORPSE_SLUMPED_DOCTOR = corpse("corpse_slumped_doctor", new double[]{0, 0, 0, 16, 22.5, 16.5}, ABOVE);
    public static final DeferredBlock<MultiDecorBlock> CORPSE_LEGLESS = corpse("corpse_legless", new double[]{0, 0, -16, 16, 8.5, 16}, AHEAD);
    public static final DeferredBlock<MultiDecorBlock> CORPSE_TORSO = corpse("corpse_torso", new double[]{0.5, 0, -14, 16, 8.5, 5}, AHEAD);
    public static final DeferredBlock<MultiDecorBlock> CORPSE_AXE = corpse("corpse_axe", new double[]{0, 0, -16, 16, 21, 16}, AHEAD);
    public static final DeferredBlock<MultiDecorBlock> BODY_BAG = corpse("body_bag", new double[]{3, 0, -16, 15, 6.5, 16}, AHEAD);
    public static final DeferredBlock<MultiDecorBlock> CORPSE_SKELETON = corpse("corpse_skeleton", new double[]{0, 0, -14, 16, 8.5, 16}, AHEAD);
    public static final DeferredBlock<WallWritingBlock> WRITING_STAY_AWAY = writing("blood_writing_stay_away", "stay_away");
    public static final DeferredBlock<WallWritingBlock> WRITING_INFECTED = writing("blood_writing_infected", "infected");
    public static final DeferredBlock<WallWritingBlock> WRITING_DO_NOT_OPEN = writing("blood_writing_do_not_open", "do_not_open");
    public static final DeferredBlock<MultiDecorBlock> CORPSE_RUBBLE = corpse("corpse_rubble", new double[]{-1, 0, -16, 16, 14, 16}, AHEAD);
    public static final DeferredBlock<MultiDecorBlock> CORPSE_REBAR = corpse("corpse_rebar", new double[]{0, 0, -16, 16, 17, 16}, AHEAD);
    public static final DeferredBlock<MultiDecorBlock> CORPSE_BITTEN = corpse("corpse_bitten", new double[]{0, 0, -14, 16, 8.5, 16}, AHEAD);
    public static final DeferredBlock<MultiDecorBlock> DEAD_COW = corpse("dead_cow", new double[]{2, 0, -12, 25, 12, 14}, SIDE, AHEAD);
    public static final DeferredBlock<MultiDecorBlock> DEAD_COW_TORN = corpse("dead_cow_torn", new double[]{2, 0, -12, 25, 12, 14}, SIDE, AHEAD);
    public static final DeferredBlock<MultiDecorBlock> DEAD_PIG_TORN = corpse("dead_pig_torn", new double[]{4, 0, -13, 19, 10, 12}, AHEAD);
    public static final DeferredBlock<MultiDecorBlock> DEAD_SHEEP = corpse("dead_sheep", new double[]{1.5, 0, -12, 26, 11, 14}, SIDE, AHEAD);
    public static final DeferredBlock<MultiDecorBlock> DEAD_SHEEP_TORN = corpse("dead_sheep_torn", new double[]{1.5, 0, -12, 26, 11, 14}, SIDE, AHEAD);
    public static final DeferredBlock<DecorBlock> DEAD_CHICKEN = smallCorpse("dead_chicken", SMALL);
    public static final DeferredBlock<DecorBlock> DEAD_CHICKEN_TORN = smallCorpse("dead_chicken_torn", SMALL);
    public static final DeferredBlock<MultiDecorBlock> DEAD_FOX = corpse("dead_fox", new double[]{3, 0, -11.5, 16, 7, 16}, AHEAD);
    public static final DeferredBlock<StretcherBlock> BUNK_BED = block("bunk_bed", p -> new StretcherBlock(p, new double[]{1.5, 0, 0, 14.5, 16, 16}),
            BlockBehaviour.Properties.of().mapColor(MapColor.METAL).strength(1.5F).sound(SoundType.METAL).noOcclusion().pushReaction(PushReaction.DESTROY));
    public static final DeferredBlock<SeatBlock> STEEL_TOILET = block("steel_toilet", p -> new SeatBlock(p, 7.6, new double[]{2.5, 0, 4, 13.5, 14, 16}),
            BlockBehaviour.Properties.of().mapColor(MapColor.METAL).strength(2.0F).sound(SoundType.METAL).noOcclusion());
    public static final DeferredBlock<WallDecalBlock> SECURITY_CAMERA = block("security_camera", p -> new WallDecalBlock(p, new double[]{5, 7, 2, 11, 13, 16}),
            BlockBehaviour.Properties.of().mapColor(MapColor.SNOW).strength(1.0F).sound(SoundType.METAL).noOcclusion().noCollission());
    public static final DeferredBlock<SearchlightBlock> SEARCHLIGHT = block("searchlight", p -> new SearchlightBlock(p, new double[]{3, 0, 3, 13, 14, 13}),
            BlockBehaviour.Properties.of().mapColor(MapColor.METAL).strength(1.5F).sound(SoundType.METAL).noOcclusion()
                    .lightLevel(state -> state.getValue(BlockStateProperties.LIT) ? 15 : 0));
    public static final DeferredBlock<WallDecalBlock> TALLY_MARKS = block("tally_marks", WallDecalBlock::new, decal(MapColor.STONE, SoundType.STONE).noLootTable());
    public static final DeferredBlock<MultiDecorBlock> CORPSE_GUARD = corpse("corpse_guard", new double[]{0, 0, -16, 16, 8.5, 16}, AHEAD);
    public static final DeferredBlock<SeatBlock> WOODEN_CHAIR = seat("wooden_chair", true, 8.5, new double[]{2, 0, 2, 14, 8.5, 14}, new double[]{2, 8.5, 12.5, 14, 16, 14});
    public static final DeferredBlock<SeatBlock> METAL_CHAIR = seat("metal_chair", false, 8.2, new double[]{2.5, 0, 2.5, 13.5, 8.2, 13.5}, new double[]{2.5, 8.2, 12.5, 13.5, 16, 13.5});
    public static final DeferredBlock<SeatBlock> STOOL = seat("stool", true, 10.5, new double[]{3, 0, 3, 13, 10.5, 13});
    public static final DeferredBlock<SeatBlock> WOODEN_BENCH = seat("wooden_bench", true, 8.2, new double[]{0, 0, 3, 16, 8.2, 13.8}, new double[]{0, 8.2, 12, 16, 16, 14});
    public static final DeferredBlock<SeatBlock> METAL_BENCH = seat("metal_bench", false, 8.4, new double[]{0, 0, 4, 16, 8.4, 12});
    public static final DeferredBlock<TableBlock> METAL_TABLE = block("metal_table", p -> new TableBlock(p, 14, 15, true), furnitureProperties(false));
    public static final DeferredBlock<TableBlock> WOODEN_TABLE = block("wooden_table", p -> new TableBlock(p, 14, 15.5, false), furnitureProperties(true));
    public static final DeferredBlock<SeatBlock> ARMCHAIR = seat("armchair", true, 9.5, new double[]{1, 0, 1, 15, 12.5, 15}, new double[]{1, 12.5, 12.5, 15, 16, 15.5});
    public static final DeferredBlock<SeatBlock> OFFICE_CHAIR = seat("office_chair", false, 10, new double[]{3, 0, 3, 13, 10, 13}, new double[]{3.5, 10, 11.5, 12.5, 16, 13.5});

    public static final DeferredBlock<LockerBlock> LOCKER = block("locker", p -> new LockerBlock(p, SoundEvents.IRON_TRAPDOOR_OPEN, new double[]{1, 0, 3.5, 15, 32, 16}),
            BlockBehaviour.Properties.of().mapColor(MapColor.COLOR_CYAN).strength(2.0F).sound(SoundType.METAL).noOcclusion().pushReaction(PushReaction.BLOCK));
    public static final DeferredBlock<LockerBlock> FRIDGE = block("fridge", p -> new LockerBlock(p, SoundEvents.IRON_DOOR_OPEN, new double[]{1, 0, 2, 15, 31.5, 15.5}),
            BlockBehaviour.Properties.of().mapColor(MapColor.TERRACOTTA_WHITE).strength(2.0F).sound(SoundType.METAL).noOcclusion().pushReaction(PushReaction.BLOCK));
    public static final DeferredBlock<LockerBlock> WARDROBE = block("wardrobe", p -> new LockerBlock(p, SoundEvents.WOODEN_DOOR_OPEN, new double[]{0, 0, 1.5, 16, 32, 16}),
            BlockBehaviour.Properties.of().mapColor(MapColor.WOOD).strength(2.0F).sound(SoundType.WOOD).noOcclusion().pushReaction(PushReaction.BLOCK).ignitedByLava());
    public static final DeferredBlock<SofaBlock> SOFA = block("sofa", p -> new SofaBlock(p, 9.5, new double[]{0, 0, 1, 16, 9.5, 15}, new double[]{0, 9.5, 12.5, 16, 16, 15.5}),
            furnitureProperties(true));
    public static final DeferredBlock<SeatBlock> TOILET = block("toilet", p -> new SeatBlock(p, 10, new double[]{3, 0, 2.5, 13, 10.5, 12.5}, new double[]{3, 0, 12.5, 13, 18.5, 16}), BlockBehaviour.Properties.of().mapColor(MapColor.QUARTZ).strength(1.5F).sound(SoundType.STONE).noOcclusion());
    public static final DeferredBlock<StorageDecorBlock> KITCHEN_COUNTER = storage("kitchen_counter", MapColor.SAND, SoundType.WOOD, 1, SoundEvents.BARREL_OPEN, new double[]{0, 0, 0.5, 16, 16, 16});
    public static final DeferredBlock<StorageDecorBlock> KITCHEN_SINK = storage("kitchen_sink", MapColor.SAND, SoundType.WOOD, 1, SoundEvents.BARREL_OPEN, new double[]{0, 0, 0.5, 16, 16, 16});
    public static final DeferredBlock<StorageDecorBlock> STOVE = storage("stove", MapColor.TERRACOTTA_WHITE, SoundType.METAL, 1, SoundEvents.IRON_TRAPDOOR_OPEN, new double[]{0.5, 0, 1.5, 15.5, 15.6, 15.5});
    public static final DeferredBlock<TallDecorBlock> SERVER_RACK = tall("server_rack", MapColor.COLOR_BLACK, SoundType.METAL, 4, new double[]{1, 0, 0.5, 15, 32, 15});
    public static final DeferredBlock<TallDecorBlock> SPECIMEN_TANK = tall("specimen_tank", MapColor.COLOR_GREEN, SoundType.GLASS, 9, new double[]{1.5, 0, 1.5, 14.5, 32, 14.5});
    public static final DeferredBlock<TallDecorBlock> SPECIMEN_TANK_BROKEN = tall("specimen_tank_broken", MapColor.METAL, SoundType.GLASS, 0, new double[]{1.5, 0, 1.5, 14.5, 32, 14.5});
    public static final DeferredBlock<TallDecorBlock> RADIO_RACK = tall("radio_rack", MapColor.COLOR_GRAY, SoundType.METAL, 3, new double[]{1, 0, 3, 15, 32, 16});
    public static final DeferredBlock<TallDecorBlock> WEAPON_RACK = tall("weapon_rack", MapColor.COLOR_GREEN, SoundType.WOOD, 0, new double[]{0.5, 0, 11, 15.5, 28, 16});
    public static final DeferredBlock<MultiDecorBlock> BASKETBALL_HOOP = block("basketball_hoop", p -> new MultiDecorBlock(p, HOOP, true),
            BlockBehaviour.Properties.of().mapColor(MapColor.COLOR_GRAY).strength(2.0F).sound(SoundType.METAL).noOcclusion().pushReaction(PushReaction.BLOCK));
    public static final DeferredBlock<BackpackBlock> BACKPACK = block("backpack", p -> new BackpackBlock(p, new double[]{4.5, 0, 4.8, 11.5, 9.8, 11.2}),
            BlockBehaviour.Properties.of().mapColor(MapColor.COLOR_BLUE).strength(0.5F).sound(SoundType.WOOL).noOcclusion().pushReaction(PushReaction.BLOCK));
    public static final DeferredBlock<StorageDecorBlock> AMMO_CRATE = storage("ammo_crate", MapColor.COLOR_GREEN, SoundType.WOOD, 1, SoundEvents.CHEST_OPEN, new double[]{1.2, 0, 3.2, 14.8, 8.6, 12.8});
    public static final DeferredBlock<StretcherBlock> MILITARY_COT = block("military_cot", p -> new StretcherBlock(p, new double[]{1.5, 0, 0, 14.5, 7, 16}),
            BlockBehaviour.Properties.of().mapColor(MapColor.COLOR_GREEN).strength(1.0F).sound(SoundType.WOOL).noOcclusion().pushReaction(PushReaction.DESTROY));
    public static final DeferredBlock<DecorBlock> RADIO_STATION = solid("radio_station", MapColor.COLOR_GREEN, SoundType.METAL, new double[]{0.5, 0, 4, 14.5, 8.4, 12});
    public static final DeferredBlock<DecorBlock> MAP_TABLE = solid("map_table", MapColor.WOOD, SoundType.WOOD, new double[]{0, 14, 0, 16, 15.7, 16}, new double[]{1, 0, 1, 15, 14, 15});
    public static final DeferredBlock<DecorBlock> OIL_DRUM = solid("oil_drum", MapColor.COLOR_BLUE, SoundType.METAL, new double[]{2.5, 0, 2.5, 13.5, 16, 13.5});
    public static final DeferredBlock<DecorBlock> HAZARD_BARREL = solid("hazard_barrel", MapColor.COLOR_YELLOW, SoundType.METAL, new double[]{2.5, 0, 2.5, 13.5, 16, 13.5});
    public static final DeferredBlock<DecorBlock> JERRY_CAN = solid("jerry_can", MapColor.COLOR_GREEN, SoundType.METAL, new double[]{5, 0, 3, 11, 13.3, 13});
    public static final DeferredBlock<DecorBlock> CZECH_HEDGEHOG = solid("czech_hedgehog", MapColor.METAL, SoundType.METAL, new double[]{1, 0, 1, 15, 15, 15});
    public static final DeferredBlock<DecorBlock> SATELLITE_DISH = solid("satellite_dish", MapColor.SNOW, SoundType.METAL, new double[]{1, 0, 2, 15, 19, 12});
    public static final DeferredBlock<DecorBlock> WASTE_DRUM = block("waste_drum", p -> new DecorBlock(p, true, new double[]{2.5, 0, 2.5, 13.5, 16, 13.5}),
            BlockBehaviour.Properties.of().mapColor(MapColor.COLOR_YELLOW).strength(1.5F).sound(SoundType.METAL).noOcclusion().lightLevel(state -> 5));
    public static final DeferredBlock<DecorBlock> CONTROL_PANEL = block("control_panel", p -> new DecorBlock(p, true, new double[]{0, 0, 4, 16, 11, 16}, new double[]{0, 11, 13, 16, 22, 16}),
            BlockBehaviour.Properties.of().mapColor(MapColor.COLOR_GRAY).strength(1.5F).sound(SoundType.METAL).noOcclusion().lightLevel(state -> 4));
    public static final DeferredBlock<DecorBlock> FUEL_ROD_RACK = block("fuel_rod_rack", p -> new DecorBlock(p, true, new double[]{1, 0, 1, 15, 16, 15}),
            BlockBehaviour.Properties.of().mapColor(MapColor.METAL).strength(1.5F).sound(SoundType.METAL).noOcclusion().lightLevel(state -> 7));
    public static final DeferredBlock<MultiDecorBlock> MISSILE = block("missile", p -> new MultiDecorBlock(p, MISSILE_FOOTPRINT, true),
            BlockBehaviour.Properties.of().mapColor(MapColor.SNOW).strength(8.0F, 1200.0F).sound(SoundType.METAL).noOcclusion().noLootTable());
    public static final DeferredBlock<GeneratorBlock> GENERATOR = block("generator", p -> new GeneratorBlock(p, new double[]{0.5, 0, 1.5, 15.5, 16, 14.5}), BlockBehaviour.Properties.of().mapColor(MapColor.COLOR_YELLOW).strength(1.5F).sound(SoundType.METAL).noOcclusion());
    public static final DeferredBlock<DecorBlock> LAB_BENCH = solid("lab_bench", MapColor.SNOW, SoundType.METAL, new double[]{0, 0, 0.5, 16, 14.5, 16});
    public static final DeferredBlock<DecorBlock> CHEMICAL_FLASKS = loose("chemical_flasks", MapColor.COLOR_LIGHT_GREEN, SoundType.GLASS, new double[]{2, 0, 2, 14, 6, 12});
    public static final DeferredBlock<WallDecalBlock> BIOHAZARD_SIGN = block("biohazard_sign", p -> new WallDecalBlock(p, new double[]{3, 4, 15, 13, 14, 16}),
            BlockBehaviour.Properties.of().mapColor(MapColor.COLOR_YELLOW).strength(0.8F).sound(SoundType.METAL).noCollission().noOcclusion());
    public static final DeferredBlock<WallDecalBlock> RADIATION_SIGN = block("radiation_sign", p -> new WallDecalBlock(p, new double[]{3, 4, 15, 13, 14, 16}),
            BlockBehaviour.Properties.of().mapColor(MapColor.COLOR_YELLOW).strength(0.8F).sound(SoundType.METAL).noCollission().noOcclusion());
    public static final DeferredBlock<KeycardReaderBlock> KEYCARD_READER = block("keycard_reader", p -> new KeycardReaderBlock(p, new double[]{5.5, 4, 14.5, 10.5, 11.5, 16}),
            BlockBehaviour.Properties.of().mapColor(MapColor.COLOR_GRAY).strength(1.0F).sound(SoundType.METAL).noCollission().noOcclusion().lightLevel(state -> 2));
    public static final DeferredBlock<WallWritingBlock> CHALKBOARD = block("chalkboard", p -> new WallWritingBlock(p, "chalkboard"),
            BlockBehaviour.Properties.of().mapColor(MapColor.WOOD).strength(1.0F).sound(SoundType.WOOD).noCollission().noOcclusion().pushReaction(PushReaction.DESTROY));
    public static final DeferredBlock<WallWritingBlock> WRITING_NO_WAY_OUT = writing("blood_writing_no_way_out", "no_way_out");
    public static final DeferredBlock<WallWritingBlock> WRITING_RUN = writing("blood_writing_run", "run");
    public static final DeferredBlock<WallWritingBlock> WRITING_DONT_SLEEP = writing("blood_writing_dont_sleep", "dont_sleep");
    public static final DeferredBlock<WallWritingBlock> WRITING_STILL_ALIVE = writing("blood_writing_still_alive", "still_alive");
    public static final DeferredBlock<WallWritingBlock> WRITING_IT_THINKS = writing("blood_writing_it_thinks", "it_thinks");
    public static final DeferredBlock<WallWritingBlock> WRITING_IT_MELTS = writing("blood_writing_it_melts", "it_melts");
    public static final DeferredBlock<WallWritingBlock> WRITING_DEAD_MOVE = writing("blood_writing_dead_move", "dead_move");
    public static final DeferredBlock<MultiDecorBlock> CORPSE_SCIENTIST = corpse("corpse_scientist", new double[]{0, 0, -15.5, 16, 8.5, 16}, AHEAD);
    public static final DeferredBlock<MultiDecorBlock> CORPSE_HAZMAT = corpse("corpse_hazmat", new double[]{0, 0, 0, 16, 28, 16.5}, ABOVE);
    public static final DeferredBlock<MultiDecorBlock> CORPSE_IRRADIATED = corpse("corpse_irradiated", new double[]{0, 0, -15, 16, 8.5, 16}, AHEAD);
    public static final DeferredBlock<MultiDecorBlock> CORPSE_SOLDIER = corpse("corpse_soldier", new double[]{0, 0, -14, 16, 8.5, 16}, AHEAD);
    public static final DeferredBlock<MultiDecorBlock> CORPSE_SOLDIER_SITTING = corpse("corpse_soldier_sitting", new double[]{0, 0, 0, 16, 26, 16.5}, ABOVE);
    public static final DeferredBlock<VehicleBlock> SEDAN_BLUE = vehicle("sedan_blue", VehicleType.SEDAN);
    public static final DeferredBlock<VehicleBlock> SEDAN_BURNT = vehicle("sedan_burnt", VehicleType.SEDAN);
    public static final DeferredBlock<VehicleBlock> SEDAN_CRASHED = vehicle("sedan_crashed", VehicleType.SEDAN);
    public static final DeferredBlock<VehicleBlock> POLICE_CAR = vehicle("police_car", VehicleType.SEDAN);
    public static final DeferredBlock<VehicleBlock> TAXI = vehicle("taxi", VehicleType.SEDAN);
    public static final DeferredBlock<VehicleBlock> HATCHBACK_STRIPPED = vehicle("hatchback_stripped", VehicleType.SEDAN);
    public static final DeferredBlock<VehicleBlock> HATCHBACK_OVERGROWN = vehicle("hatchback_overgrown", VehicleType.SEDAN);
    public static final DeferredBlock<VehicleBlock> SUV_BLACK = vehicle("suv_black", VehicleType.SUV);
    public static final DeferredBlock<VehicleBlock> SUV_BLACK_BURNT = vehicle("suv_black_burnt", VehicleType.SUV);
    public static final DeferredBlock<VehicleBlock> OFFROAD_TAN = vehicle("offroad_tan", VehicleType.OFFROAD);
    public static final DeferredBlock<VehicleBlock> OFFROAD_FLIPPED = vehicle("offroad_flipped", VehicleType.SUV_FLIPPED);
    public static final DeferredBlock<VehicleBlock> AMBULANCE = vehicle("ambulance", VehicleType.VAN);
    public static final DeferredBlock<VehicleBlock> TRUCK_CAB = vehicle("truck_cab", VehicleType.TRUCK);
    public static final DeferredBlock<VehicleBlock> SCHOOL_BUS = vehicle("school_bus", VehicleType.SCHOOL_BUS);
    public static final DeferredBlock<VehicleBlock> SCHOOL_BUS_BURNT = vehicle("school_bus_burnt", VehicleType.SCHOOL_BUS);
    public static final DeferredBlock<VehicleBlock> CITY_BUS = vehicle("city_bus", VehicleType.CITY_BUS);
    public static final DeferredBlock<VehicleBlock> CITY_BUS_WRECKED = vehicle("city_bus_wrecked", VehicleType.CITY_BUS);
    public static final DeferredBlock<VehicleBlock> MILITARY_TRUCK = vehicle("military_truck", VehicleType.MILITARY_TRUCK);
    public static final DeferredBlock<VehicleBlock> MILITARY_JEEP = vehicle("military_jeep", VehicleType.OFFROAD);
    public static final DeferredBlock<VehicleBlock> GARBAGE_TRUCK = vehicle("garbage_truck", VehicleType.MILITARY_TRUCK);
    public static final DeferredBlock<VehicleBlock> WHEEL_LOADER = vehicle("wheel_loader", VehicleType.LOADER);
    public static final DeferredBlock<MultiDecorBlock> STREET_LAMP = fixture("street_lamp", MapColor.COLOR_GRAY, column(5, new int[]{0, 4, -1}),
            new double[]{4, 0, 4, 12, 4, 12}, new double[]{6.8, 4, 6.8, 9.2, 76, 9.2}, new double[]{7, 72, -7, 9, 74, 7}, new double[]{3, 68.5, -13, 13, 73, -3});
    public static final DeferredBlock<MultiDecorBlock> TRAFFIC_LIGHT = fixture("traffic_light", MapColor.COLOR_GRAY,
            column(4, new int[]{0, 3, -1}, new int[]{0, 3, -2}, new int[]{0, 2, -2}),
            new double[]{4.5, 0, 4.5, 11.5, 2, 11.5}, new double[]{7, 2, 7, 9, 62, 9}, new double[]{7, 60, -27, 9, 62, 7}, new double[]{4.5, 41, -29, 11.5, 59, -22});
    public static final DeferredBlock<MultiDecorBlock> STOP_SIGN = fixture("stop_sign", MapColor.COLOR_RED, column(2),
            new double[]{6.8, 0, 7.4, 9.2, 30, 8.6}, new double[]{0.6, 16.6, 6.2, 15.4, 31.4, 6.8});
    public static final DeferredBlock<MultiDecorBlock> STATUE = fixture("statue", MapColor.TERRACOTTA_BROWN, column(4, new int[]{1, 3, 0}),
            new double[]{1, 0, 1, 15, 6, 15}, new double[]{2.5, 6, 3.5, 13.5, 51.6, 11}, new double[]{13, 6, 0.4, 16, 64, 3.6}, new double[]{15.4, 49, 1.7, 28, 62, 2.3});
    public static final DeferredBlock<MultiDecorBlock> BUS_STOP = seatFixture("bus_stop", MapColor.COLOR_GRAY, grid(-1, 1, 0, 2, 0, 1),
            9.5, 0.09, new int[]{3, 4, 5}, new double[]{-15, 0, 1, -13.5, 38, 2.5}, new double[]{-15, 0, 30, -13.5, 38, 31.5}, new double[]{30, 0, 1, 31.5, 38, 2.5},
            new double[]{30, 0, 30, 31.5, 38, 31.5}, new double[]{-16, 38, 0, 32, 40, 32}, new double[]{-13.5, 6, 29.5, 29.5, 36, 30},
            new double[]{-14.8, 6, 3, -14.3, 36, 29.5}, new double[]{30.3, 4, 3, 30.8, 36, 29.5}, new double[]{-10, 8, 23, 26, 9.5, 28});
    public static final DeferredBlock<StorageMultiBlock> DUMPSTER = block("dumpster", p -> new StorageMultiBlock(p,
                    new Footprint(new double[][]{{0.5, 0, 1.5, 31.5, 15.4, 15.5}}, grid(0, 1, 0, 0, 0, 0)), 3, SoundEvents.IRON_TRAPDOOR_OPEN),
            BlockBehaviour.Properties.of().mapColor(MapColor.COLOR_GREEN).strength(2.5F, 6.0F).sound(SoundType.METAL).noOcclusion().pushReaction(PushReaction.BLOCK));
    public static final DeferredBlock<WallPanelBlock> ROAD_SIGN_DOWNTOWN = panel("road_sign_downtown", MapColor.COLOR_GREEN, SoundType.METAL,
            grid(-1, 1, 0, 1, 0, 0), -15.5, 2, 14.5, 31.5, 30, 16);
    public static final DeferredBlock<WallPanelBlock> SIGN_PHARMACY = shopSign("sign_pharmacy");
    public static final DeferredBlock<WallPanelBlock> SIGN_MARKET = shopSign("sign_market");
    public static final DeferredBlock<WallPanelBlock> SIGN_DINER = shopSign("sign_diner");
    public static final DeferredBlock<WallPanelBlock> SIGN_HARDWARE = shopSign("sign_hardware");
    public static final DeferredBlock<WallPanelBlock> SIGN_CAFE = shopSign("sign_cafe");
    public static final DeferredBlock<WallPanelBlock> SIGN_POLICE = shopSign("sign_police");
    public static final DeferredBlock<WallPanelBlock> SIGN_HOTEL = shopSign("sign_hotel");
    public static final DeferredBlock<WallPanelBlock> SIGN_BANK = shopSign("sign_bank");
    public static final DeferredBlock<WallPanelBlock> SIGN_LAUNDRY = shopSign("sign_laundry");
    public static final DeferredBlock<WallPanelBlock> SIGN_LIQUOR = shopSign("sign_liquor");
    public static final DeferredBlock<WallPanelBlock> BANNER_BIOHAZARD = panel("banner_biohazard", MapColor.COLOR_RED, SoundType.WOOL,
            grid(-1, 1, 0, 4, 0, 0), -16, 1, 14.4, 32, 79, 16);
    public static final DeferredBlock<WallPanelBlock> BANNER_QUARANTINE = panel("banner_quarantine", MapColor.COLOR_YELLOW, SoundType.WOOL,
            grid(-1, 1, 0, 4, 0, 0), -16, 1, 14.4, 32, 79, 16);
    public static final DeferredBlock<WallPanelBlock> POSTER_HELCAR = poster("poster_helcar");
    public static final DeferredBlock<WallPanelBlock> POSTER_EVACUATE = poster("poster_evacuate");
    public static final DeferredBlock<WallPanelBlock> POSTER_COLA = poster("poster_cola");
    public static final DeferredBlock<WallPanelBlock> POSTER_INSURANCE = poster("poster_insurance");
    public static final DeferredBlock<DecorBlock> FIRE_HYDRANT = solid("fire_hydrant", MapColor.COLOR_RED, SoundType.METAL, new double[]{4, 0, 4.4, 12, 12.5, 11.6});
    public static final DeferredBlock<StorageDecorBlock> TRASH_BIN = storage("trash_bin", MapColor.COLOR_GREEN, SoundType.METAL, 1, SoundEvents.IRON_TRAPDOOR_OPEN, new double[]{3.5, 0, 3.5, 12.5, 15.2, 12.5});
    public static final DeferredBlock<StorageDecorBlock> NEWSPAPER_BOX = storage("newspaper_box", MapColor.COLOR_BLUE, SoundType.METAL, 1, SoundEvents.IRON_TRAPDOOR_OPEN, new double[]{3.5, 0, 4.6, 12.5, 15, 12});
    public static final DeferredBlock<DecorBlock> SHOPPING_CART = loose("shopping_cart", MapColor.METAL, SoundType.CHAIN, new double[]{2, 0, 2, 14, 12, 15});
    public static final DeferredBlock<StorageDecorBlock> MAILBOX = storage("mailbox", MapColor.COLOR_BLUE, SoundType.METAL, 1, SoundEvents.IRON_TRAPDOOR_OPEN, new double[]{7, 0, 7, 9, 11, 9}, new double[]{5, 11, 3, 11, 16, 13});
    public static final DeferredBlock<StorageDecorBlock> FILING_CABINET = storage("filing_cabinet", MapColor.COLOR_GRAY, SoundType.METAL, 1, SoundEvents.IRON_TRAPDOOR_OPEN, new double[]{3, 0, 3, 13, 14, 15});
    public static final DeferredBlock<DecorBlock> AC_UNIT = solid("ac_unit", MapColor.SNOW, SoundType.METAL, new double[]{1, 0, 2, 15, 11.8, 14});
    public static final DeferredBlock<LockerBlock> VENDING_MACHINE = block("vending_machine", p -> new LockerBlock(p, SoundEvents.IRON_DOOR_OPEN, new double[]{1, 0, 2.4, 15, 31, 16}),
            BlockBehaviour.Properties.of().mapColor(MapColor.COLOR_RED).strength(2.0F).sound(SoundType.METAL).noOcclusion().pushReaction(PushReaction.DESTROY));
    public static final DeferredBlock<TallDecorBlock> STORE_SHELF = tall("store_shelf", MapColor.METAL, SoundType.METAL, 0, new double[]{1, 0, 4, 15, 31, 15});

    private ModBlocks() {
    }

    private static BlockBehaviour.Properties decal(MapColor color, SoundType sound) {
        return BlockBehaviour.Properties.of().mapColor(color).strength(0.2F).sound(sound).noCollission().noOcclusion().pushReaction(PushReaction.DESTROY);
    }

    private static int[][] grid(int x0, int x1, int y0, int y1, int z0, int z1) {
        List<int[]> cells = new ArrayList<>();
        cells.add(HERE);
        for (int y = y0; y <= y1; y++) {
            for (int z = z0; z <= z1; z++) {
                for (int x = x0; x <= x1; x++) {
                    if (x != 0 || y != 0 || z != 0) {
                        cells.add(new int[]{x, y, z});
                    }
                }
            }
        }
        return cells.toArray(int[][]::new);
    }

    private static int[][] column(int height, int[]... extra) {
        int[][] cells = new int[height + extra.length][];
        for (int y = 0; y < height; y++) {
            cells[y] = new int[]{0, y, 0};
        }
        System.arraycopy(extra, 0, cells, height, extra.length);
        return cells;
    }

    private static DeferredBlock<MultiDecorBlock> fixture(String name, MapColor color, int[][] cells, double[]... boxes) {
        Footprint footprint = new Footprint(boxes, cells);
        return block(name, p -> new MultiDecorBlock(p, footprint, true), BlockBehaviour.Properties.of().mapColor(color).strength(2.5F, 6.0F)
                .sound(SoundType.METAL).noOcclusion().pushReaction(PushReaction.BLOCK));
    }

    private static DeferredBlock<MultiDecorBlock> seatFixture(String name, MapColor color, int[][] cells, double height, double back, int[] parts, double[]... boxes) {
        Footprint footprint = new Footprint(boxes, cells);
        return block(name, p -> new SeatMultiBlock(p, footprint, height, back, parts), BlockBehaviour.Properties.of().mapColor(color).strength(2.5F, 6.0F)
                .sound(SoundType.METAL).noOcclusion().pushReaction(PushReaction.BLOCK));
    }

    private static DeferredBlock<MultiDecorBlock> litFixture(String name, MapColor color, int light, int[][] cells, double[]... boxes) {
        Footprint footprint = new Footprint(boxes, cells);
        return block(name, p -> new MultiDecorBlock(p, footprint, true), BlockBehaviour.Properties.of().mapColor(color).strength(2.5F, 6.0F)
                .sound(SoundType.METAL).noOcclusion().pushReaction(PushReaction.BLOCK).lightLevel(state -> light));
    }

    private static DeferredBlock<WallPanelBlock> panel(String name, MapColor color, SoundType sound, int[][] cells, double... box) {
        Footprint footprint = new Footprint(new double[][]{box}, cells);
        return block(name, p -> new WallPanelBlock(p, footprint), BlockBehaviour.Properties.of().mapColor(color).strength(1.0F).sound(sound)
                .noCollission().noOcclusion().pushReaction(PushReaction.DESTROY));
    }

    private static DeferredBlock<WallPanelBlock> shopSign(String name) {
        return panel(name, MapColor.METAL, SoundType.METAL, grid(-1, 1, 0, 0, 0, 0), -15.5, 2, 14.5, 31.5, 14, 16);
    }

    private static DeferredBlock<WallPanelBlock> poster(String name) {
        return panel(name, MapColor.WOOD, SoundType.WOOD, grid(-2, 2, 0, 2, 0, 0), -31.5, 0.5, 15, 47.5, 47.5, 16);
    }

    private static BlockBehaviour.Properties corpseProperties() {
        return BlockBehaviour.Properties.of().mapColor(MapColor.TERRACOTTA_WHITE).strength(0.8F).sound(SoundType.MUD).noOcclusion().pushReaction(PushReaction.DESTROY);
    }

    private static DeferredBlock<MultiDecorBlock> corpse(String name, double[] box, int[]... others) {
        int[][] cells = new int[others.length + 1][];
        cells[0] = HERE;
        System.arraycopy(others, 0, cells, 1, others.length);
        Footprint footprint = new Footprint(new double[][]{box}, cells);
        DeferredBlock<MultiDecorBlock> block = block(name, p -> new MultiDecorBlock(p, footprint, false), corpseProperties());
        CORPSES.add(block);
        return block;
    }

    private static DeferredBlock<DecorBlock> smallCorpse(String name, double[] shape) {
        DeferredBlock<DecorBlock> block = block(name, p -> new DecorBlock(p, false, shape), corpseProperties());
        CORPSES.add(block);
        return block;
    }

    private static DeferredBlock<TallDecorBlock> tall(String name, MapColor color, SoundType sound, int light, double[]... shape) {
        return block(name, p -> new TallDecorBlock(p, shape), BlockBehaviour.Properties.of().mapColor(color).strength(2.0F).sound(sound)
                .noOcclusion().pushReaction(PushReaction.DESTROY).lightLevel(state -> light));
    }

    private static DeferredBlock<StorageDecorBlock> storage(String name, MapColor color, SoundType sound, int rows, SoundEvent open, double[]... shape) {
        return block(name, p -> new StorageDecorBlock(p, rows, open, shape), BlockBehaviour.Properties.of().mapColor(color).strength(1.5F).sound(sound).noOcclusion());
    }

    private static DeferredBlock<DecorBlock> solid(String name, MapColor color, SoundType sound, double[]... shape) {
        return block(name, p -> new DecorBlock(p, true, shape), BlockBehaviour.Properties.of().mapColor(color).strength(1.5F).sound(sound).noOcclusion());
    }

    private static DeferredBlock<DecorBlock> loose(String name, MapColor color, SoundType sound, double[]... shape) {
        return block(name, p -> new DecorBlock(p, false, shape), BlockBehaviour.Properties.of().mapColor(color).strength(0.5F).sound(sound).noOcclusion()
                .pushReaction(PushReaction.DESTROY));
    }

    private static DeferredBlock<SeatBlock> seat(String name, boolean wooden, double height, double[]... shape) {
        return block(name, p -> new SeatBlock(p, height, shape), furnitureProperties(wooden));
    }

    private static BlockBehaviour.Properties furnitureProperties(boolean wooden) {
        return BlockBehaviour.Properties.of().mapColor(wooden ? MapColor.WOOD : MapColor.METAL).strength(1.5F)
                .sound(wooden ? SoundType.WOOD : SoundType.METAL).noOcclusion();
    }

    private static DeferredBlock<VehicleBlock> vehicle(String name, VehicleType type) {
        DeferredBlock<VehicleBlock> block = BLOCKS.register(name, () -> new VehicleBlock(BlockBehaviour.Properties.of().mapColor(MapColor.METAL)
                .strength(3.0F, 8.0F).sound(SoundType.METAL).noOcclusion().pushReaction(PushReaction.BLOCK)
                .isSuffocating((state, level, pos) -> false).isViewBlocking((state, level, pos) -> false), type));
        ITEMS.register(name, () -> new VehicleItem(block.get(), new Item.Properties().stacksTo(1)));
        VEHICLES.add(block);
        return block;
    }

    private static DeferredBlock<WallWritingBlock> writing(String name, String text) {
        return block(name, p -> new WallWritingBlock(p, text), decal(MapColor.COLOR_RED, SoundType.SLIME_BLOCK).noLootTable());
    }

    public static final DeferredBlock<WorkbenchBlock> MILITARY_WORKBENCH = block("military_workbench", p -> new WorkbenchBlock(p,
                    new double[]{0, 12, 0, 16, 15, 16}, new double[]{1, 0, 1, 15, 12, 15}),
            BlockBehaviour.Properties.of().mapColor(MapColor.METAL).strength(3.5F, 8.0F).sound(SoundType.METAL).noOcclusion().requiresCorrectToolForDrops());
    public static final DeferredBlock<TurretBlock> HMG_TURRET = block("hmg_turret", p -> new TurretBlock(p, TurretBlockEntity.Kind.HMG, 9.0,
                    new double[]{2, 0, 2, 14, 10, 14}),
            BlockBehaviour.Properties.of().mapColor(MapColor.METAL).strength(5.0F, 12.0F).sound(SoundType.METAL).noOcclusion().requiresCorrectToolForDrops());
    public static final DeferredBlock<TurretBlock> AA_GUN = block("aa_gun", p -> new TurretBlock(p, TurretBlockEntity.Kind.AA, 10.0,
                    new double[]{0, 0, 0, 16, 11, 16}),
            BlockBehaviour.Properties.of().mapColor(MapColor.COLOR_GREEN).strength(6.0F, 14.0F).sound(SoundType.METAL).noOcclusion().requiresCorrectToolForDrops());
    public static final DeferredBlock<Block> CONTAINER_RED = container("container_red", MapColor.COLOR_RED);
    public static final DeferredBlock<Block> CONTAINER_BLUE = container("container_blue", MapColor.COLOR_BLUE);
    public static final DeferredBlock<Block> CONTAINER_GREEN = container("container_green", MapColor.COLOR_GREEN);
    public static final DeferredBlock<Block> CONTAINER_ORANGE = container("container_orange", MapColor.COLOR_ORANGE);
    public static final DeferredBlock<Block> CONTAINER_GRAY = container("container_gray", MapColor.COLOR_GRAY);
    public static final DeferredBlock<Block> CONTAINER_DOOR = container("container_door", MapColor.COLOR_GRAY);
    public static final DeferredBlock<Block> PREFAB_PANEL = block("prefab_panel", Block::new,
            BlockBehaviour.Properties.of().mapColor(MapColor.SNOW).strength(2.5F, 6.0F).sound(SoundType.METAL));

    public static final DeferredBlock<Block> METAL_PANEL = plating("metal_panel", MapColor.METAL);
    public static final DeferredBlock<Block> RUSTED_PANEL = plating("rusted_panel", MapColor.TERRACOTTA_GRAY);
    public static final DeferredBlock<Block> BLAST_DOOR = plating("blast_door", MapColor.COLOR_GRAY);
    public static final DeferredBlock<Block> VENT_DUCT = plating("vent_duct", MapColor.METAL);
    public static final DeferredBlock<Block> REACTOR_CASING = block("reactor_casing", Block::new,
            BlockBehaviour.Properties.of().mapColor(MapColor.COLOR_GREEN).strength(4.0F, 9.0F).sound(SoundType.METAL).requiresCorrectToolForDrops().lightLevel(state -> 7));
    public static final DeferredBlock<Block> METAL_GRATE = block("metal_grate", Block::new,
            BlockBehaviour.Properties.of().mapColor(MapColor.METAL).strength(3.0F, 6.0F).sound(SoundType.METAL).requiresCorrectToolForDrops().noOcclusion()
                    .isSuffocating((state, level, pos) -> false).isViewBlocking((state, level, pos) -> false));
    public static final DeferredBlock<PipeBlock> INDUSTRIAL_PIPE = block("industrial_pipe", PipeBlock::new,
            BlockBehaviour.Properties.of().mapColor(MapColor.COLOR_GREEN).strength(2.0F, 6.0F).sound(SoundType.METAL).noOcclusion());
    public static final DeferredBlock<DecorBlock> PIPE_JOINT = solid("pipe_joint", MapColor.COLOR_GREEN, SoundType.METAL, new double[]{3, 3, 3, 13, 13, 13});
    public static final DeferredBlock<WallDecalBlock> EMERGENCY_LAMP = block("emergency_lamp", p -> new WallDecalBlock(p, new double[]{5, 5, 11, 11, 11, 16}),
            BlockBehaviour.Properties.of().mapColor(MapColor.COLOR_RED).strength(0.8F).sound(SoundType.METAL).noCollission().noOcclusion().lightLevel(state -> 8));
    public static final DeferredBlock<WallDecalBlock> WALL_LIGHT = block("wall_light", p -> new WallDecalBlock(p, new double[]{2.5, 8, 13, 13.5, 13, 16}),
            BlockBehaviour.Properties.of().mapColor(MapColor.SNOW).strength(0.8F).sound(SoundType.METAL).noCollission().noOcclusion().lightLevel(state -> 13));
    public static final DeferredBlock<WallDecalBlock> LEVEL_SIGN_1 = levelSign("level_sign_1", MapColor.COLOR_YELLOW);
    public static final DeferredBlock<WallDecalBlock> LEVEL_SIGN_2 = levelSign("level_sign_2", MapColor.COLOR_ORANGE);
    public static final DeferredBlock<WallDecalBlock> LEVEL_SIGN_3 = levelSign("level_sign_3", MapColor.COLOR_LIGHT_GREEN);
    public static final DeferredBlock<DecorBlock> BROKEN_CONTROL_PANEL = solid("broken_control_panel", MapColor.COLOR_GRAY, SoundType.METAL,
            new double[]{0, 0, 4, 16, 11, 16}, new double[]{0, 11, 13, 16, 22, 16});

    public static final DeferredBlock<Block> CORRUGATED_PANEL = plating("corrugated_panel", MapColor.TERRACOTTA_BROWN);
    public static final DeferredBlock<Block> SCRAP_BALE = plating("scrap_bale", MapColor.TERRACOTTA_GRAY);
    public static final DeferredBlock<Block> HAZARD_BLOCK = plating("hazard_block", MapColor.COLOR_YELLOW);
    public static final DeferredBlock<Block> SOOTY_CONCRETE = block("sooty_concrete", Block::new,
            BlockBehaviour.Properties.of().mapColor(MapColor.COLOR_GRAY).strength(1.8F, 6.0F).sound(SoundType.STONE).requiresCorrectToolForDrops());
    public static final DeferredBlock<Block> ASH_BLOCK = block("ash_block", Block::new,
            BlockBehaviour.Properties.of().mapColor(MapColor.COLOR_LIGHT_GRAY).strength(0.5F).sound(SoundType.SAND));
    public static final DeferredBlock<DecorBlock> CONVEYOR_BELT = solid("conveyor_belt", MapColor.COLOR_ORANGE, SoundType.METAL, new double[]{0, 0, 0, 16, 11, 16});
    public static final DeferredBlock<DecorBlock> CRANE_HOOK = solid("crane_hook", MapColor.COLOR_YELLOW, SoundType.METAL, new double[]{3, 0, 5, 12, 16, 11});
    public static final DeferredBlock<WallDecalBlock> INDUSTRIAL_FAN = block("industrial_fan", p -> new WallDecalBlock(p, new double[]{1, 1, 12.5, 15, 15, 16}),
            BlockBehaviour.Properties.of().mapColor(MapColor.METAL).strength(1.5F).sound(SoundType.METAL).noCollission().noOcclusion());
    public static final DeferredBlock<WallDecalBlock> HAZARD_SIGN = levelSign("hazard_sign", MapColor.COLOR_YELLOW);

    public static final DeferredBlock<Block> STRIPED_CANVAS_RED = block("striped_canvas_red", Block::new, BlockBehaviour.Properties.of().mapColor(MapColor.WOOL).strength(0.8F).sound(SoundType.WOOL).ignitedByLava());
    public static final DeferredBlock<Block> STRIPED_CANVAS_TEAL = block("striped_canvas_teal", Block::new, BlockBehaviour.Properties.of().mapColor(MapColor.WOOL).strength(0.8F).sound(SoundType.WOOL).ignitedByLava());
    public static final DeferredBlock<Block> STRIPED_CANVAS_PURPLE = block("striped_canvas_purple", Block::new, BlockBehaviour.Properties.of().mapColor(MapColor.WOOL).strength(0.8F).sound(SoundType.WOOL).ignitedByLava());
    public static final DeferredBlock<Block> TORN_CANVAS_RED = block("torn_canvas_red", Block::new, BlockBehaviour.Properties.of().mapColor(MapColor.WOOL).strength(0.6F).sound(SoundType.WOOL).noOcclusion().ignitedByLava().isViewBlocking((state, level, pos) -> false).isSuffocating((state, level, pos) -> false));
    public static final DeferredBlock<Block> TORN_CANVAS_TEAL = block("torn_canvas_teal", Block::new, BlockBehaviour.Properties.of().mapColor(MapColor.WOOL).strength(0.6F).sound(SoundType.WOOL).noOcclusion().ignitedByLava().isViewBlocking((state, level, pos) -> false).isSuffocating((state, level, pos) -> false));
    public static final DeferredBlock<Block> PAINTED_PLANKS_RED = block("painted_planks_red", Block::new, BlockBehaviour.Properties.of().mapColor(MapColor.WOOD).strength(2.0F, 3.0F).sound(SoundType.WOOD).ignitedByLava());
    public static final DeferredBlock<Block> PAINTED_PLANKS_TEAL = block("painted_planks_teal", Block::new, BlockBehaviour.Properties.of().mapColor(MapColor.WOOD).strength(2.0F, 3.0F).sound(SoundType.WOOD).ignitedByLava());
    public static final DeferredBlock<Block> PAINTED_PLANKS_YELLOW = block("painted_planks_yellow", Block::new, BlockBehaviour.Properties.of().mapColor(MapColor.WOOD).strength(2.0F, 3.0F).sound(SoundType.WOOD).ignitedByLava());
    public static final DeferredBlock<Block> PAINTED_PLANKS_CREAM = block("painted_planks_cream", Block::new, BlockBehaviour.Properties.of().mapColor(MapColor.WOOD).strength(2.0F, 3.0F).sound(SoundType.WOOD).ignitedByLava());
    public static final DeferredBlock<Block> PAINTED_PLANKS_PURPLE = block("painted_planks_purple", Block::new, BlockBehaviour.Properties.of().mapColor(MapColor.WOOD).strength(2.0F, 3.0F).sound(SoundType.WOOD).ignitedByLava());
    public static final DeferredBlock<Block> STEEL_TRUSS = block("steel_truss", Block::new, BlockBehaviour.Properties.of().mapColor(MapColor.METAL).strength(4.0F, 9.0F).sound(SoundType.METAL).requiresCorrectToolForDrops().noOcclusion().isViewBlocking((state, level, pos) -> false).isSuffocating((state, level, pos) -> false));
    public static final DeferredBlock<Block> RIDE_BEAM_WHITE = plating("ride_beam_white", MapColor.METAL);
    public static final DeferredBlock<Block> RIDE_BEAM_RED = plating("ride_beam_red", MapColor.METAL);
    public static final DeferredBlock<Block> RIDE_BEAM_TEAL = plating("ride_beam_teal", MapColor.METAL);
    public static final DeferredBlock<Block> VELVET_CURTAIN = block("velvet_curtain", Block::new, BlockBehaviour.Properties.of().mapColor(MapColor.WOOL).strength(0.8F).sound(SoundType.WOOL).ignitedByLava());
    public static final DeferredBlock<DecorBlock> COTTON_CANDY_MACHINE = solid("cotton_candy_machine", MapColor.METAL, SoundType.METAL, new double[]{1, 0, 3, 15, 23, 13});
    public static final DeferredBlock<DecorBlock> TURNSTILE = solid("turnstile", MapColor.METAL, SoundType.METAL, new double[]{10, 0, 4, 16, 16, 12}, new double[]{0, 0, 6.8, 2, 13, 9.2}, new double[]{2, 9, 7, 10.5, 11, 9});
    public static final DeferredBlock<DecorBlock> PLUSH_BEAR = loose("plush_bear", MapColor.WOOL, SoundType.WOOL, new double[]{4, 0, 5, 12, 11, 11});
    public static final DeferredBlock<DecorBlock> PLUSH_RABBIT = loose("plush_rabbit", MapColor.WOOL, SoundType.WOOL, new double[]{4, 0, 5, 12, 14, 11});
    public static final DeferredBlock<StorageDecorBlock> TOY_BOX = storage("toy_box", MapColor.WOOD, SoundType.WOOD, 1, SoundEvents.CHEST_OPEN, new double[]{2, 0, 3, 14, 9, 13});
    public static final DeferredBlock<DecorBlock> RING_TOSS = solid("ring_toss", MapColor.WOOD, SoundType.WOOD, new double[]{0, 0, 0, 16, 9.2, 16});
    public static final DeferredBlock<DecorBlock> CAN_PYRAMID = solid("can_pyramid", MapColor.WOOD, SoundType.WOOD, new double[]{0, 0, 4, 16, 8.2, 12}, new double[]{3, 8.2, 6.5, 13, 16, 9.5});
    public static final DeferredBlock<DecorBlock> GIFT_BOXES = loose("gift_boxes", MapColor.WOOL, SoundType.WOOL, new double[]{1, 0, 2, 15, 6.5, 14});
    public static final DeferredBlock<SeatBlock> BUMPER_CAR_RED = block("bumper_car_red", p -> new SeatBlock(p, 6.5, new double[]{0, 0, 0, 16, 9, 16}), BlockBehaviour.Properties.of().mapColor(MapColor.METAL).strength(1.5F).sound(SoundType.METAL).noOcclusion());
    public static final DeferredBlock<SeatBlock> BUMPER_CAR_TEAL = block("bumper_car_teal", p -> new SeatBlock(p, 6.5, new double[]{0, 0, 0, 16, 9, 16}), BlockBehaviour.Properties.of().mapColor(MapColor.METAL).strength(1.5F).sound(SoundType.METAL).noOcclusion());
    public static final DeferredBlock<SeatBlock> BUMPER_CAR_YELLOW = block("bumper_car_yellow", p -> new SeatBlock(p, 6.5, new double[]{0, 0, 0, 16, 9, 16}), BlockBehaviour.Properties.of().mapColor(MapColor.METAL).strength(1.5F).sound(SoundType.METAL).noOcclusion());
    public static final DeferredBlock<SeatBlock> BUMPER_CAR_PURPLE = block("bumper_car_purple", p -> new SeatBlock(p, 6.5, new double[]{0, 0, 0, 16, 9, 16}), BlockBehaviour.Properties.of().mapColor(MapColor.METAL).strength(1.5F).sound(SoundType.METAL).noOcclusion());
    public static final DeferredBlock<SeatBlock> TEACUP_RED = block("teacup_red", p -> new SeatBlock(p, 4, 0.28, new double[]{0, 0, 0, 16, 3, 16}, new double[]{0, 3, 14.4, 16, 11, 16}, new double[]{14.4, 3, 0, 16, 11, 16}, new double[]{0, 3, 0, 16, 11, 1.6}), BlockBehaviour.Properties.of().mapColor(MapColor.METAL).strength(1.5F).sound(SoundType.METAL).noOcclusion());
    public static final DeferredBlock<SeatBlock> TEACUP_TEAL = block("teacup_teal", p -> new SeatBlock(p, 4, 0.28, new double[]{0, 0, 0, 16, 3, 16}, new double[]{0, 3, 14.4, 16, 11, 16}, new double[]{14.4, 3, 0, 16, 11, 16}, new double[]{0, 3, 0, 16, 11, 1.6}), BlockBehaviour.Properties.of().mapColor(MapColor.METAL).strength(1.5F).sound(SoundType.METAL).noOcclusion());
    public static final DeferredBlock<SeatBlock> TEACUP_YELLOW = block("teacup_yellow", p -> new SeatBlock(p, 4, 0.28, new double[]{0, 0, 0, 16, 3, 16}, new double[]{0, 3, 14.4, 16, 11, 16}, new double[]{14.4, 3, 0, 16, 11, 16}, new double[]{0, 3, 0, 16, 11, 1.6}), BlockBehaviour.Properties.of().mapColor(MapColor.METAL).strength(1.5F).sound(SoundType.METAL).noOcclusion());
    public static final DeferredBlock<DecorBlock> KIDDIE_TRAIN_ENGINE = solid("kiddie_train_engine", MapColor.METAL, SoundType.METAL, new double[]{2.5, 0, 0, 13.5, 15, 16});
    public static final DeferredBlock<SeatBlock> KIDDIE_TRAIN_WAGON = block("kiddie_train_wagon", p -> new SeatBlock(p, 5.4, new double[]{2.5, 0, 0, 13.5, 9.4, 16}), BlockBehaviour.Properties.of().mapColor(MapColor.METAL).strength(1.5F).sound(SoundType.METAL).noOcclusion());
    public static final DeferredBlock<DecorBlock> RIDE_CONSOLE = solid("ride_console", MapColor.METAL, SoundType.METAL, new double[]{2, 0, 3.5, 14, 13, 13.5});
    public static final DeferredBlock<DecorBlock> QUEUE_BARRIER = solid("queue_barrier", MapColor.METAL, SoundType.METAL, new double[]{0, 0, 6.5, 16, 15, 9.5});
    public static final DeferredBlock<WallDecalBlock> MASK_WALL = block("mask_wall", p -> new WallDecalBlock(p, new double[]{0.5, 2, 14, 15.5, 14.5, 16}), BlockBehaviour.Properties.of().mapColor(MapColor.WOOL).strength(0.4F).sound(SoundType.WOOL).noCollission().noOcclusion());
    public static final DeferredBlock<StorageDecorBlock> SHOW_TRUNK = storage("show_trunk", MapColor.WOOD, SoundType.WOOD, 1, SoundEvents.CHEST_OPEN, new double[]{1, 0, 3, 15, 12, 13});
    public static final DeferredBlock<SearchlightBlock> STAGE_LIGHT = block("stage_light", p -> new SearchlightBlock(p, new double[]{2.5, 0, 3.4, 13.5, 16, 12.6}),
            BlockBehaviour.Properties.of().mapColor(MapColor.METAL).strength(1.5F).sound(SoundType.METAL).noOcclusion()
                    .lightLevel(state -> state.getValue(BlockStateProperties.LIT) ? 15 : 0));
    public static final DeferredBlock<WallDecalBlock> BULB_STRING = block("bulb_string", p -> new WallDecalBlock(p, new double[]{0, 9, 14.4, 16, 13.4, 16}), BlockBehaviour.Properties.of().mapColor(MapColor.WOOL).strength(0.4F).sound(SoundType.WOOL).noCollission().noOcclusion().lightLevel(state -> 9));
    public static final DeferredBlock<WallDecalBlock> BULB_STRING_DEAD = block("bulb_string_dead", p -> new WallDecalBlock(p, new double[]{0, 9, 14.4, 16, 13.4, 16}), BlockBehaviour.Properties.of().mapColor(MapColor.WOOL).strength(0.4F).sound(SoundType.WOOL).noCollission().noOcclusion());
    public static final DeferredBlock<WallDecalBlock> BUNTING = block("bunting", p -> new WallDecalBlock(p, new double[]{0, 8.5, 15, 16, 14, 16}), BlockBehaviour.Properties.of().mapColor(MapColor.WOOL).strength(0.4F).sound(SoundType.WOOL).noCollission().noOcclusion());
    public static final DeferredBlock<DecorBlock> FOOD_COUNTER = solid("food_counter", MapColor.METAL, SoundType.METAL, new double[]{0, 0, 2.4, 16, 14.2, 14.6});
    public static final DeferredBlock<SeatBlock> SWING_SEAT = block("swing_seat", p -> new SeatBlock(p, 3.2, new double[]{3, 2, 4, 13, 9, 12}), BlockBehaviour.Properties.of().mapColor(MapColor.METAL).strength(1.5F).sound(SoundType.METAL).noOcclusion());
    public static final DeferredBlock<DecorBlock> COASTER_TRACK = solid("coaster_track", MapColor.METAL, SoundType.METAL, new double[]{2, 0, 0, 14, 6.5, 16});
    public static final DeferredBlock<DecorBlock> COASTER_TRACK_CORNER = solid("coaster_track_corner", MapColor.METAL, SoundType.METAL, new double[]{2, 0, 2, 16, 6.5, 16});
    public static final DeferredBlock<DecorBlock> COASTER_TRACK_SLOPE = solid("coaster_track_slope", MapColor.METAL, SoundType.METAL, new double[]{2, 0, 8, 14, 7.5, 16}, new double[]{2, 5.5, 0, 14, 15.5, 8});
    public static final DeferredBlock<MultiDecorBlock> POPCORN_CART = fixture("popcorn_cart", MapColor.METAL, new int[][]{{0, 0, 0}, {0, 1, 0}}, new double[]{0.4, 0, 2, 15.6, 14.6, 16}, new double[]{1.2, 14.6, 2, 14.8, 29, 14});
    public static final DeferredBlock<MultiDecorBlock> ICE_CREAM_CART = fixture("ice_cream_cart", MapColor.METAL, new int[][]{{0, 0, 0}, {0, 1, 0}}, new double[]{0.6, 0, 1.6, 15.4, 15, 15.8}, new double[]{7.5, 15, 7.5, 8.5, 27, 8.5}, new double[]{0, 27, 0, 16, 31, 16});
    public static final DeferredBlock<MultiDecorBlock> BALLOON_CLUSTER = fixture("balloon_cluster", MapColor.METAL, new int[][]{{0, 0, 0}, {0, 1, 0}, {0, 2, 0}}, new double[]{6, 0, 6, 10, 2, 10});
    public static final DeferredBlock<MultiDecorBlock> PARK_MAP_BOARD = fixture("park_map_board", MapColor.METAL, new int[][]{{0, 0, 0}, {-1, 0, 0}, {1, 0, 0}, {-1, 1, 0}, {0, 1, 0}, {1, 1, 0}, {-1, 2, 0}, {0, 2, 0}, {1, 2, 0}}, new double[]{-15, 0, 7, 31, 34, 9.5});
    public static final DeferredBlock<MultiDecorBlock> PRIZE_SHELF = fixture("prize_shelf", MapColor.METAL, new int[][]{{0, 0, 0}, {0, 1, 0}}, new double[]{0.5, 0, 5, 15.5, 31.5, 15});
    public static final DeferredBlock<MultiDecorBlock> FERRIS_GONDOLA_RED = seatFixture("ferris_gondola_red", MapColor.METAL, new int[][]{{0, 0, 0}, {0, 1, 0}}, 11.6, 0, new int[]{0}, new double[]{0.5, 2, 1.5, 15.5, 24, 14.5});
    public static final DeferredBlock<MultiDecorBlock> FERRIS_GONDOLA_YELLOW = seatFixture("ferris_gondola_yellow", MapColor.METAL, new int[][]{{0, 0, 0}, {0, 1, 0}}, 11.6, 0, new int[]{0}, new double[]{0.5, 2, 1.5, 15.5, 24, 14.5});
    public static final DeferredBlock<MultiDecorBlock> FERRIS_GONDOLA_TEAL = seatFixture("ferris_gondola_teal", MapColor.METAL, new int[][]{{0, 0, 0}, {0, 1, 0}}, 11.6, 0, new int[]{0}, new double[]{0.5, 2, 1.5, 15.5, 24, 14.5});
    public static final DeferredBlock<MultiDecorBlock> FERRIS_GONDOLA_PURPLE = seatFixture("ferris_gondola_purple", MapColor.METAL, new int[][]{{0, 0, 0}, {0, 1, 0}}, 11.6, 0, new int[]{0}, new double[]{0.5, 2, 1.5, 15.5, 24, 14.5});
    public static final DeferredBlock<MultiDecorBlock> FERRIS_GONDOLA_WRECKED = fixture("ferris_gondola_wrecked", MapColor.METAL, new int[][]{{0, 0, 0}, {0, 1, 0}}, new double[]{0.5, 2, 1.5, 15.5, 24, 14.5});
    public static final DeferredBlock<MultiDecorBlock> COASTER_CAR_RED = seatFixture("coaster_car_red", MapColor.METAL, new int[][]{{0, 0, 0}, {0, 0, 1}}, -4, 0, new int[]{0, 1}, new double[]{0, 0, 0.3, 16, 3, 31.2});
    public static final DeferredBlock<MultiDecorBlock> COASTER_CAR_TEAL = seatFixture("coaster_car_teal", MapColor.METAL, new int[][]{{0, 0, 0}, {0, 0, 1}}, -4, 0, new int[]{0, 1}, new double[]{0, 0, 0.3, 16, 3, 31.2});
    public static final DeferredBlock<MultiDecorBlock> CAROUSEL_HORSE_WHITE = seatFixture("carousel_horse_white", MapColor.METAL, new int[][]{{0, 0, 0}, {0, 1, 0}, {0, 0, -1}, {0, 1, -1}}, 16, 0, new int[]{0}, new double[]{7.3, 0, 7.8, 8.7, 32, 9.2}, new double[]{4.6, 9, -8, 11.4, 24, 15});
    public static final DeferredBlock<MultiDecorBlock> CAROUSEL_HORSE_BLACK = seatFixture("carousel_horse_black", MapColor.METAL, new int[][]{{0, 0, 0}, {0, 1, 0}, {0, 0, -1}, {0, 1, -1}}, 16, 0, new int[]{0}, new double[]{7.3, 0, 7.8, 8.7, 32, 9.2}, new double[]{4.6, 9, -8, 11.4, 24, 15});
    public static final DeferredBlock<MultiDecorBlock> CAROUSEL_HORSE_BROWN = seatFixture("carousel_horse_brown", MapColor.METAL, new int[][]{{0, 0, 0}, {0, 1, 0}, {0, 0, -1}, {0, 1, -1}}, 16, 0, new int[]{0}, new double[]{7.3, 0, 7.8, 8.7, 32, 9.2}, new double[]{4.6, 9, -8, 11.4, 24, 15});
    public static final DeferredBlock<MultiDecorBlock> SCARE_FIGURE_GHOUL = fixture("scare_figure_ghoul", MapColor.METAL, new int[][]{{0, 0, 0}, {0, 1, 0}}, new double[]{3, 0, 5, 13, 29, 15});
    public static final DeferredBlock<MultiDecorBlock> SCARE_FIGURE_CLOWN = fixture("scare_figure_clown", MapColor.METAL, new int[][]{{0, 0, 0}, {0, 1, 0}}, new double[]{3, 0, 3, 13, 31, 15});
    public static final DeferredBlock<MultiDecorBlock> MANNEQUIN = fixture("mannequin", MapColor.METAL, new int[][]{{0, 0, 0}, {0, 1, 0}}, new double[]{3.6, 0, 4.5, 12.4, 32, 11.5});
    public static final DeferredBlock<MultiDecorBlock> COSTUME_RACK = fixture("costume_rack", MapColor.METAL, new int[][]{{0, 0, 0}, {0, 1, 0}}, new double[]{0.5, 0, 5, 15.5, 28.2, 11});
    public static final DeferredBlock<MultiDecorBlock> MIRROR_PANEL = fixture("mirror_panel", MapColor.METAL, new int[][]{{0, 0, 0}, {0, 1, 0}}, new double[]{0, 0, 13.4, 16, 32, 16});
    public static final DeferredBlock<MultiDecorBlock> MIRROR_PANEL_BROKEN = fixture("mirror_panel_broken", MapColor.METAL, new int[][]{{0, 0, 0}, {0, 1, 0}}, new double[]{0, 0, 13.4, 16, 32, 16});
    public static final DeferredBlock<MultiDecorBlock> MASCOT_STATUE = fixture("mascot_statue", MapColor.METAL, new int[][]{{0, 0, 0}, {-1, 0, -1}, {0, 0, -1}, {1, 0, -1}, {-1, 0, 0}, {1, 0, 0}, {-1, 0, 1}, {0, 0, 1}, {1, 0, 1}, {-1, 1, -1}, {0, 1, -1}, {1, 1, -1}, {-1, 1, 0}, {0, 1, 0}, {1, 1, 0}, {-1, 1, 1}, {0, 1, 1}, {1, 1, 1}, {-1, 2, -1}, {0, 2, -1}, {1, 2, -1}, {-1, 2, 0}, {0, 2, 0}, {1, 2, 0}, {-1, 2, 1}, {0, 2, 1}, {1, 2, 1}, {-1, 3, -1}, {0, 3, -1}, {1, 3, -1}, {-1, 3, 0}, {0, 3, 0}, {1, 3, 0}, {-1, 3, 1}, {0, 3, 1}, {1, 3, 1}}, new double[]{-6, 0, -6, 22, 4, 22}, new double[]{-3, 4, 0, 19, 52, 15}, new double[]{-5, 34, 6, 21, 56, 17});
    public static final DeferredBlock<MultiDecorBlock> DIRECTION_SIGN = fixture("direction_sign", MapColor.METAL, new int[][]{{0, 0, 0}, {-1, 0, 0}, {1, 0, 0}, {-1, 1, 0}, {0, 1, 0}, {1, 1, 0}}, new double[]{7, 0, 7, 9, 31, 9}, new double[]{-2, 7.5, 6.1, 18, 28.4, 7});
    public static final DeferredBlock<MultiDecorBlock> ARCADE_CABINET_RED = fixture("arcade_cabinet_red", MapColor.METAL, new int[][]{{0, 0, 0}, {0, 1, 0}}, new double[]{1, 0, 2.5, 15, 31, 15});
    public static final DeferredBlock<MultiDecorBlock> ARCADE_CABINET_TEAL = fixture("arcade_cabinet_teal", MapColor.METAL, new int[][]{{0, 0, 0}, {0, 1, 0}}, new double[]{1, 0, 2.5, 15, 31, 15});
    public static final DeferredBlock<MultiDecorBlock> ARCADE_CABINET_YELLOW = fixture("arcade_cabinet_yellow", MapColor.METAL, new int[][]{{0, 0, 0}, {0, 1, 0}}, new double[]{1, 0, 2.5, 15, 31, 15});
    public static final DeferredBlock<MultiDecorBlock> CLAW_MACHINE = fixture("claw_machine", MapColor.METAL, new int[][]{{0, 0, 0}, {0, 1, 0}}, new double[]{0.5, 0, 0.5, 15.5, 31.5, 15.5});
    public static final DeferredBlock<WallPanelBlock> SIGN_TICKETS = shopSign("sign_tickets");
    public static final DeferredBlock<WallPanelBlock> SIGN_SNACKS = shopSign("sign_snacks");
    public static final DeferredBlock<WallPanelBlock> SIGN_PRIZES = shopSign("sign_prizes");
    public static final DeferredBlock<WallPanelBlock> SIGN_ARCADE = shopSign("sign_arcade");
    public static final DeferredBlock<WallPanelBlock> SIGN_FERRIS = shopSign("sign_ferris");
    public static final DeferredBlock<WallPanelBlock> SIGN_COASTER = shopSign("sign_coaster");
    public static final DeferredBlock<WallPanelBlock> SIGN_CAROUSEL = shopSign("sign_carousel");
    public static final DeferredBlock<WallPanelBlock> SIGN_BUMPER = shopSign("sign_bumper");
    public static final DeferredBlock<WallPanelBlock> SIGN_HAUNTED = shopSign("sign_haunted");
    public static final DeferredBlock<WallPanelBlock> SIGN_MIRRORS = shopSign("sign_mirrors");
    public static final DeferredBlock<WallPanelBlock> SIGN_STAFF = shopSign("sign_staff");
    public static final DeferredBlock<WallPanelBlock> SIGN_CIRCUS = shopSign("sign_circus");
    public static final DeferredBlock<WallPanelBlock> SIGN_GIFTS = shopSign("sign_gifts");
    public static final DeferredBlock<WallPanelBlock> SIGN_ICE_CREAM = shopSign("sign_ice_cream");
    public static final DeferredBlock<WallPanelBlock> POSTER_FUNFAIR = poster("poster_funfair");
    public static final DeferredBlock<WallPanelBlock> POSTER_CIRCUS = poster("poster_circus");
    public static final DeferredBlock<FloorDecalBlock> SCATTERED_TICKETS = block("scattered_tickets", FloorDecalBlock::new, decal(MapColor.COLOR_YELLOW, SoundType.WOOL).noLootTable());
    public static final DeferredBlock<Block> CONCRETE_PANEL = block("concrete_panel", Block::new, BlockBehaviour.Properties.of().mapColor(MapColor.STONE).strength(2.2F, 6.0F).sound(SoundType.STONE).requiresCorrectToolForDrops());
    public static final DeferredBlock<Block> CONCRETE_PANEL_STAINED = block("concrete_panel_stained", Block::new, BlockBehaviour.Properties.of().mapColor(MapColor.STONE).strength(2.2F, 6.0F).sound(SoundType.STONE).requiresCorrectToolForDrops());
    public static final DeferredBlock<Block> CONCRETE_PANEL_CRACKED = block("concrete_panel_cracked", Block::new, BlockBehaviour.Properties.of().mapColor(MapColor.STONE).strength(2.2F, 6.0F).sound(SoundType.STONE).requiresCorrectToolForDrops());
    public static final DeferredBlock<Block> CONCRETE_PANEL_HAZARD = block("concrete_panel_hazard", Block::new, BlockBehaviour.Properties.of().mapColor(MapColor.STONE).strength(2.2F, 6.0F).sound(SoundType.STONE).requiresCorrectToolForDrops());
    public static final DeferredBlock<Block> CONCRETE_PANEL_MOSSY = block("concrete_panel_mossy", Block::new, BlockBehaviour.Properties.of().mapColor(MapColor.STONE).strength(2.2F, 6.0F).sound(SoundType.STONE).requiresCorrectToolForDrops());
    public static final DeferredBlock<Block> TENT_CANVAS_OLIVE = block("tent_canvas_olive", Block::new, BlockBehaviour.Properties.of().mapColor(MapColor.WOOL).strength(0.8F).sound(SoundType.WOOL).ignitedByLava());
    public static final DeferredBlock<Block> TENT_CANVAS_WHITE = block("tent_canvas_white", Block::new, BlockBehaviour.Properties.of().mapColor(MapColor.WOOL).strength(0.8F).sound(SoundType.WOOL).ignitedByLava());
    public static final DeferredBlock<Block> TENT_CANVAS_TAN = block("tent_canvas_tan", Block::new, BlockBehaviour.Properties.of().mapColor(MapColor.WOOL).strength(0.8F).sound(SoundType.WOOL).ignitedByLava());
    public static final DeferredBlock<Block> TENT_CANVAS_BLUE = block("tent_canvas_blue", Block::new, BlockBehaviour.Properties.of().mapColor(MapColor.WOOL).strength(0.8F).sound(SoundType.WOOL).ignitedByLava());
    public static final DeferredBlock<Block> TORN_TENT_CANVAS_OLIVE = block("torn_tent_canvas_olive", Block::new, BlockBehaviour.Properties.of().mapColor(MapColor.WOOL).strength(0.6F).sound(SoundType.WOOL).noOcclusion().ignitedByLava().isViewBlocking((state, level, pos) -> false).isSuffocating((state, level, pos) -> false));
    public static final DeferredBlock<Block> TORN_TENT_CANVAS_WHITE = block("torn_tent_canvas_white", Block::new, BlockBehaviour.Properties.of().mapColor(MapColor.WOOL).strength(0.6F).sound(SoundType.WOOL).noOcclusion().ignitedByLava().isViewBlocking((state, level, pos) -> false).isSuffocating((state, level, pos) -> false));
    public static final DeferredBlock<SeatBlock> FOLDING_CHAIR = block("folding_chair", p -> new SeatBlock(p, 8, new double[]{3, 0, 3, 13, 8, 13}, new double[]{3, 8, 12, 13, 16, 13}), BlockBehaviour.Properties.of().mapColor(MapColor.METAL).strength(1.5F).sound(SoundType.METAL).noOcclusion());
    public static final DeferredBlock<DecorBlock> FOLDING_TABLE = solid("folding_table", MapColor.WOOD, SoundType.WOOD, new double[]{0, 0, 2, 16, 12.8, 14});
    public static final DeferredBlock<DecorBlock> BLANKET_PILE = loose("blanket_pile", MapColor.WOOL, SoundType.WOOL, new double[]{2, 0, 3, 14, 8, 13});
    public static final DeferredBlock<StorageDecorBlock> SUITCASE = storage("suitcase", MapColor.WOOL, SoundType.WOOL, 1, SoundEvents.ARMOR_EQUIP_LEATHER.value(), new double[]{2, 0, 1, 14, 9, 10.5});
    public static final DeferredBlock<StorageDecorBlock> DUFFEL_BAG = storage("duffel_bag", MapColor.WOOL, SoundType.WOOL, 1, SoundEvents.ARMOR_EQUIP_LEATHER.value(), new double[]{1, 0, 5, 15, 6.6, 11});
    public static final DeferredBlock<DecorBlock> WATER_JUGS = loose("water_jugs", MapColor.METAL, SoundType.METAL, new double[]{1, 0, 2, 15, 11, 14.5});
    public static final DeferredBlock<DecorBlock> PORTABLE_SINK = solid("portable_sink", MapColor.METAL, SoundType.METAL, new double[]{1, 0, 3, 15, 12.6, 14});
    public static final DeferredBlock<StorageDecorBlock> MEDICAL_CART = storage("medical_cart", MapColor.METAL, SoundType.METAL, 1, SoundEvents.IRON_TRAPDOOR_OPEN, new double[]{1.5, 0, 3, 14.5, 15, 13});
    public static final DeferredBlock<StorageDecorBlock> MEDICAL_CRATE = storage("medical_crate", MapColor.METAL, SoundType.METAL, 1, SoundEvents.IRON_TRAPDOOR_OPEN, new double[]{0.6, 0, 1.6, 15.4, 13, 14.4});
    public static final DeferredBlock<StorageDecorBlock> RELIEF_BOXES = storage("relief_boxes", MapColor.WOOD, SoundType.WOOD, 1, SoundEvents.BUNDLE_DROP_CONTENTS, new double[]{0.5, 0, 1, 15.5, 7, 15}, new double[]{3, 7, 2.5, 11, 13, 10});
    public static final DeferredBlock<StorageDecorBlock> SUPPLY_CRATE_GREEN = storage("supply_crate_green", MapColor.WOOD, SoundType.WOOD, 1, SoundEvents.BARREL_OPEN, new double[]{0, 0, 0, 16, 15.4, 16});
    public static final DeferredBlock<StorageDecorBlock> SUPPLY_CRATE_BLUE = storage("supply_crate_blue", MapColor.WOOD, SoundType.WOOD, 1, SoundEvents.BARREL_OPEN, new double[]{0, 0, 0, 16, 15.4, 16});
    public static final DeferredBlock<DecorBlock> RELIEF_PALLET = solid("relief_pallet", MapColor.WOOD, SoundType.WOOD, new double[]{0, 0, 0, 16, 13.5, 16});
    public static final DeferredBlock<DecorBlock> IBC_TANK = solid("ibc_tank", MapColor.METAL, SoundType.METAL, new double[]{0, 0, 0, 16, 16, 16});
    public static final DeferredBlock<DecorBlock> FIELD_KITCHEN = solid("field_kitchen", MapColor.METAL, SoundType.METAL, new double[]{0, 0, 2.6, 16, 12, 13.4}, new double[]{1.5, 12, 4.5, 14.5, 16, 10.5});
    public static final DeferredBlock<DecorBlock> FOOD_CONTAINERS = solid("food_containers", MapColor.METAL, SoundType.METAL, new double[]{1.6, 0, 2.6, 14.4, 14.2, 13.4});
    public static final DeferredBlock<WallDecalBlock> CLAW_MARKS = block("claw_marks", WallDecalBlock::new, decal(MapColor.STONE, SoundType.STONE).noLootTable());
    public static final DeferredBlock<MultiDecorBlock> CAMP_COT_OLIVE = fixture("camp_cot_olive", MapColor.WOOL, new int[][]{{0, 0, 0}, {0, 0, 1}}, new double[]{1, 0, 0, 15, 7.6, 32});
    public static final DeferredBlock<MultiDecorBlock> CAMP_COT_BLUE = fixture("camp_cot_blue", MapColor.WOOL, new int[][]{{0, 0, 0}, {0, 0, 1}}, new double[]{1, 0, 0, 15, 7.6, 32});
    public static final DeferredBlock<MultiDecorBlock> FIELD_BED = fixture("field_bed", MapColor.METAL, new int[][]{{0, 0, 0}, {0, 0, 1}}, new double[]{0.5, 0, 0.5, 15.5, 10.4, 31.5});
    public static final DeferredBlock<MultiDecorBlock> FIELD_BED_BLOODY = fixture("field_bed_bloody", MapColor.METAL, new int[][]{{0, 0, 0}, {0, 0, 1}}, new double[]{0.5, 0, 0.5, 15.5, 10.4, 31.5});
    public static final DeferredBlock<MultiDecorBlock> EXAM_TABLE = fixture("exam_table", MapColor.METAL, new int[][]{{0, 0, 0}, {0, 0, 1}}, new double[]{1.5, 0, 1, 14.5, 12, 31});
    public static final DeferredBlock<MultiDecorBlock> PRIVACY_SCREEN = fixture("privacy_screen", MapColor.METAL, new int[][]{{0, 0, 0}, {0, 1, 0}}, new double[]{0, 0, 7, 16, 31, 9});
    public static final DeferredBlock<MultiDecorBlock> PRIVACY_SCREEN_STAINED = fixture("privacy_screen_stained", MapColor.METAL, new int[][]{{0, 0, 0}, {0, 1, 0}}, new double[]{0, 0, 7, 16, 31, 9});
    public static final DeferredBlock<MultiDecorBlock> PATIENT_MONITOR = fixture("patient_monitor", MapColor.METAL, new int[][]{{0, 0, 0}, {0, 1, 0}}, new double[]{6, 0, 6, 10, 20, 10}, new double[]{3, 20, 5.5, 13, 29, 10.5});
    public static final DeferredBlock<MultiDecorBlock> PORTABLE_TOILET = fixture("portable_toilet", MapColor.METAL, new int[][]{{0, 0, 0}, {0, 1, 0}}, new double[]{0, 0, 0, 16, 32, 16});
    public static final DeferredBlock<MultiDecorBlock> PORTABLE_FLOODLIGHT = fixture("portable_floodlight", MapColor.METAL, new int[][]{{0, 0, 0}, {0, 1, 0}, {0, 2, 0}}, new double[]{4, 0, 4, 12, 6, 12}, new double[]{7, 6, 7, 9, 40, 9}, new double[]{1, 36, 5.5, 15, 44, 9});
    public static final DeferredBlock<MultiDecorBlock> LOUDSPEAKER_POLE = fixture("loudspeaker_pole", MapColor.METAL, new int[][]{{0, 0, 0}, {0, 1, 0}, {0, 2, 0}}, new double[]{6.5, 0, 6.5, 9.5, 46, 9.5});
    public static final DeferredBlock<MultiDecorBlock> NOTICE_BOARD = fixture("notice_board", MapColor.METAL, new int[][]{{0, 0, 0}, {-1, 0, 0}, {1, 0, 0}, {-1, 1, 0}, {0, 1, 0}, {1, 1, 0}}, new double[]{-15, 0, 5.5, 31, 31, 10.5});
    public static final DeferredBlock<MultiDecorBlock> CAMP_TENT_OLIVE = fixture("camp_tent_olive", MapColor.WOOL, new int[][]{{0, 0, 0}, {-1, 0, -1}, {0, 0, -1}, {1, 0, -1}, {-1, 0, 0}, {1, 0, 0}, {-1, 0, 1}, {0, 0, 1}, {1, 0, 1}, {-1, 1, -1}, {0, 1, -1}, {1, 1, -1}, {-1, 1, 0}, {0, 1, 0}, {1, 1, 0}, {-1, 1, 1}, {0, 1, 1}, {1, 1, 1}}, new double[]{-14, 0, -13, 30, 12, 29}, new double[]{-7, 12, -13, 23, 22, 29});
    public static final DeferredBlock<MultiDecorBlock> CAMP_TENT_BLUE = fixture("camp_tent_blue", MapColor.WOOL, new int[][]{{0, 0, 0}, {-1, 0, -1}, {0, 0, -1}, {1, 0, -1}, {-1, 0, 0}, {1, 0, 0}, {-1, 0, 1}, {0, 0, 1}, {1, 0, 1}, {-1, 1, -1}, {0, 1, -1}, {1, 1, -1}, {-1, 1, 0}, {0, 1, 0}, {1, 1, 0}, {-1, 1, 1}, {0, 1, 1}, {1, 1, 1}}, new double[]{-14, 0, -13, 30, 12, 29}, new double[]{-7, 12, -13, 23, 22, 29});
    public static final DeferredBlock<MultiDecorBlock> CAMP_TENT_ORANGE = fixture("camp_tent_orange", MapColor.WOOL, new int[][]{{0, 0, 0}, {-1, 0, -1}, {0, 0, -1}, {1, 0, -1}, {-1, 0, 0}, {1, 0, 0}, {-1, 0, 1}, {0, 0, 1}, {1, 0, 1}, {-1, 1, -1}, {0, 1, -1}, {1, 1, -1}, {-1, 1, 0}, {0, 1, 0}, {1, 1, 0}, {-1, 1, 1}, {0, 1, 1}, {1, 1, 1}}, new double[]{-14, 0, -13, 30, 12, 29}, new double[]{-7, 12, -13, 23, 22, 29});
    public static final DeferredBlock<WallPanelBlock> SIGN_QUARANTINE = shopSign("sign_quarantine");
    public static final DeferredBlock<WallPanelBlock> SIGN_CHECKPOINT = shopSign("sign_checkpoint");
    public static final DeferredBlock<WallPanelBlock> SIGN_TRIAGE = shopSign("sign_triage");
    public static final DeferredBlock<WallPanelBlock> SIGN_FIELD_HOSPITAL = shopSign("sign_field_hospital");
    public static final DeferredBlock<WallPanelBlock> SIGN_DISTRIBUTION = shopSign("sign_distribution");
    public static final DeferredBlock<WallPanelBlock> SIGN_REGISTRATION = shopSign("sign_registration");
    public static final DeferredBlock<WallPanelBlock> SIGN_DECON = shopSign("sign_decon");
    public static final DeferredBlock<WallPanelBlock> SIGN_HOUSING = shopSign("sign_housing");
    public static final DeferredBlock<WallPanelBlock> POSTER_CURFEW = poster("poster_curfew");
    public static final DeferredBlock<WallPanelBlock> POSTER_ZONE_MAP = poster("poster_zone_map");
    public static final DeferredBlock<FloorDecalBlock> SCATTERED_ID_CARDS = block("scattered_id_cards", FloorDecalBlock::new, decal(MapColor.SNOW, SoundType.WOOL).noLootTable());



    public static final DeferredBlock<Block> INFECTED_SOIL = block("infected_soil", Block::new, BlockBehaviour.Properties.of().mapColor(MapColor.TERRACOTTA_GRAY).strength(0.6F).sound(SoundType.ROOTED_DIRT));
    public static final DeferredBlock<Block> INFECTED_GRASS = block("infected_grass", Block::new, BlockBehaviour.Properties.of().mapColor(MapColor.TERRACOTTA_PINK).strength(0.6F).sound(SoundType.NYLIUM));
    public static final DeferredBlock<Block> BLIGHTED_GRASS = block("blighted_grass", Block::new, BlockBehaviour.Properties.of().mapColor(MapColor.GRASS).strength(0.6F).sound(SoundType.GRASS));
    public static final DeferredBlock<Block> BROOD_MASS = block("brood_mass", Block::new, BlockBehaviour.Properties.of().mapColor(MapColor.TERRACOTTA_PURPLE).strength(0.8F).sound(SoundType.SLIME_BLOCK));
    public static final DeferredBlock<Block> BROOD_MEMBRANE = block("brood_membrane", Block::new, BlockBehaviour.Properties.of().mapColor(MapColor.TERRACOTTA_MAGENTA).strength(0.6F).sound(SoundType.SLIME_BLOCK));
    public static final DeferredBlock<Block> INFECTED_STONE = block("infected_stone", Block::new, BlockBehaviour.Properties.of().mapColor(MapColor.STONE).strength(1.5F, 6.0F).sound(SoundType.STONE).requiresCorrectToolForDrops());
    public static final DeferredBlock<Block> INFECTED_CONCRETE = block("infected_concrete", Block::new, BlockBehaviour.Properties.of().mapColor(MapColor.STONE).strength(1.8F, 6.0F).sound(SoundType.STONE).requiresCorrectToolForDrops());
    public static final DeferredBlock<Block> GLOWING_BROOD_MASS = block("glowing_brood_mass", Block::new, BlockBehaviour.Properties.of().mapColor(MapColor.TERRACOTTA_PURPLE).strength(0.8F).sound(SoundType.SLIME_BLOCK).lightLevel(state -> 7));
    public static final DeferredBlock<RotatedPillarBlock> INFECTED_LOG = block("infected_log", RotatedPillarBlock::new, BlockBehaviour.Properties.of().mapColor(MapColor.TERRACOTTA_LIGHT_GRAY).strength(2.0F).sound(SoundType.STEM).ignitedByLava());
    public static final DeferredBlock<RotatedPillarBlock> BULGING_INFECTED_LOG = block("bulging_infected_log", RotatedPillarBlock::new, BlockBehaviour.Properties.of().mapColor(MapColor.TERRACOTTA_LIGHT_GRAY).strength(2.0F).sound(SoundType.STEM).ignitedByLava().lightLevel(state -> 3));
    public static final DeferredBlock<Block> INFECTED_LEAVES = block("infected_leaves", Block::new, BlockBehaviour.Properties.of().mapColor(MapColor.TERRACOTTA_PINK).strength(0.2F).sound(SoundType.AZALEA_LEAVES).noOcclusion().ignitedByLava().isSuffocating((state, level, pos) -> false).isViewBlocking((state, level, pos) -> false));
    public static final DeferredBlock<Block> WITHERED_LEAVES = block("withered_leaves", Block::new, BlockBehaviour.Properties.of().mapColor(MapColor.TERRACOTTA_BROWN).strength(0.2F).sound(SoundType.AZALEA_LEAVES).noOcclusion().ignitedByLava().isSuffocating((state, level, pos) -> false).isViewBlocking((state, level, pos) -> false));
    public static final DeferredBlock<GreenhouseGlassBlock> GREENHOUSE_GLASS = block("greenhouse_glass", GreenhouseGlassBlock::new, BlockBehaviour.Properties.of().mapColor(MapColor.NONE).strength(0.4F).sound(SoundType.GLASS).noOcclusion().isSuffocating((state, level, pos) -> false).isViewBlocking((state, level, pos) -> false));
    public static final DeferredBlock<GreenhouseGlassBlock> OVERGROWN_GREENHOUSE_GLASS = block("overgrown_greenhouse_glass", GreenhouseGlassBlock::new, BlockBehaviour.Properties.of().mapColor(MapColor.NONE).strength(0.4F).sound(SoundType.GLASS).noOcclusion().isSuffocating((state, level, pos) -> false).isViewBlocking((state, level, pos) -> false));
    public static final DeferredBlock<Block> GREENHOUSE_FRAME = plating("greenhouse_frame", MapColor.SNOW);
    public static final DeferredBlock<DecorBlock> INFECTED_ROOTS = block("infected_roots", p -> new DecorBlock(p, false, new double[]{1, 0, 0.5, 15, 4, 15.5}), BlockBehaviour.Properties.of().mapColor(MapColor.TERRACOTTA_PURPLE).strength(0.4F).sound(SoundType.SLIME_BLOCK).noOcclusion().pushReaction(PushReaction.DESTROY));
    public static final DeferredBlock<DecorBlock> ROOT_KNOT = block("root_knot", p -> new DecorBlock(p, true, new double[]{0, 0, 5, 16, 9.5, 11}), BlockBehaviour.Properties.of().mapColor(MapColor.TERRACOTTA_PURPLE).strength(1.2F).sound(SoundType.SLIME_BLOCK).noOcclusion());
    public static final DeferredBlock<DecorBlock> INFECTION_NODULE = block("infection_nodule", p -> new DecorBlock(p, false, new double[]{2, 0, 2, 14, 8, 14}), BlockBehaviour.Properties.of().mapColor(MapColor.TERRACOTTA_PURPLE).strength(0.4F).sound(SoundType.SLIME_BLOCK).noOcclusion().pushReaction(PushReaction.DESTROY));
    public static final DeferredBlock<SporeBlock> GLOWING_NODULE = block("glowing_nodule", p -> new SporeBlock(p, new double[]{2, 0, 2, 14, 9, 14}), BlockBehaviour.Properties.of().mapColor(MapColor.TERRACOTTA_PURPLE).strength(0.4F).sound(SoundType.SLIME_BLOCK).noOcclusion().pushReaction(PushReaction.DESTROY).lightLevel(state -> 7));
    public static final DeferredBlock<WallDecalBlock> WALL_GROWTH = block("wall_growth", p -> new WallDecalBlock(p, new double[]{0, 0, 13, 16, 16, 16}), decal(MapColor.TERRACOTTA_PURPLE, SoundType.SLIME_BLOCK).lightLevel(state -> 3).noLootTable());
    public static final DeferredBlock<DecorBlock> CEILING_GROWTH = block("ceiling_growth", p -> new DecorBlock(p, false, new double[]{0, 8, 0, 16, 16, 16}), BlockBehaviour.Properties.of().mapColor(MapColor.TERRACOTTA_PURPLE).strength(0.4F).sound(SoundType.SLIME_BLOCK).noOcclusion().pushReaction(PushReaction.DESTROY).lightLevel(state -> 3).noLootTable());
    public static final DeferredBlock<DecorBlock> HANGING_TENDRILS = block("hanging_tendrils", p -> new DecorBlock(p, false, new double[]{2, 0, 2, 14, 16, 14}), BlockBehaviour.Properties.of().mapColor(MapColor.TERRACOTTA_PURPLE).strength(0.4F).sound(SoundType.SLIME_BLOCK).noOcclusion().pushReaction(PushReaction.DESTROY).noLootTable());
    public static final DeferredBlock<DecorBlock> ORGANIC_PILLAR = block("organic_pillar", p -> new DecorBlock(p, true, new double[]{1.6, 0, 1.6, 14.4, 16, 14.4}), BlockBehaviour.Properties.of().mapColor(MapColor.TERRACOTTA_PURPLE).strength(1.2F).sound(SoundType.SLIME_BLOCK).noOcclusion().lightLevel(state -> 3));
    public static final DeferredBlock<DecorBlock> INFECTED_SPROUTS = block("infected_sprouts", p -> new DecorBlock(p, false, new double[]{2, 0, 2, 14, 10, 14}), BlockBehaviour.Properties.of().mapColor(MapColor.TERRACOTTA_PURPLE).strength(0.4F).sound(SoundType.SLIME_BLOCK).noOcclusion().pushReaction(PushReaction.DESTROY));
    public static final DeferredBlock<SporeBlock> SPORE_STALK = block("spore_stalk", p -> new SporeBlock(p, new double[]{3, 0, 3, 13, 16, 13}), BlockBehaviour.Properties.of().mapColor(MapColor.TERRACOTTA_PURPLE).strength(0.4F).sound(SoundType.SLIME_BLOCK).noOcclusion().pushReaction(PushReaction.DESTROY).lightLevel(state -> 6));
    public static final DeferredBlock<DecorBlock> INFECTED_BUSH = block("infected_bush", p -> new DecorBlock(p, false, new double[]{2, 0, 2, 14, 14, 14}), BlockBehaviour.Properties.of().mapColor(MapColor.TERRACOTTA_PURPLE).strength(0.4F).sound(SoundType.SLIME_BLOCK).noOcclusion().pushReaction(PushReaction.DESTROY));
    public static final DeferredBlock<DecorBlock> BROOD_EGG_SMALL = block("brood_egg_small", p -> new DecorBlock(p, false, new double[]{1.5, 0, 2, 14.5, 7, 14}), BlockBehaviour.Properties.of().mapColor(MapColor.TERRACOTTA_PURPLE).strength(0.4F).sound(SoundType.SLIME_BLOCK).noOcclusion().pushReaction(PushReaction.DESTROY).lightLevel(state -> 2));
    public static final DeferredBlock<DecorBlock> BROOD_EGG_CLUSTER = block("brood_egg_cluster", p -> new DecorBlock(p, true, new double[]{0.5, 0, 0.5, 15.5, 1, 15.5}, new double[]{2, 1, 2, 14, 10, 14}), BlockBehaviour.Properties.of().mapColor(MapColor.TERRACOTTA_PURPLE).strength(1.2F).sound(SoundType.SLIME_BLOCK).noOcclusion().lightLevel(state -> 4));
    public static final DeferredBlock<DecorBlock> BROOD_EGG = block("brood_egg", p -> new DecorBlock(p, true, new double[]{1, 0, 1, 15, 1, 15}, new double[]{2, 1, 2, 14, 16, 14}), BlockBehaviour.Properties.of().mapColor(MapColor.TERRACOTTA_PURPLE).strength(1.2F).sound(SoundType.SLIME_BLOCK).noOcclusion().lightLevel(state -> 4));
    public static final DeferredBlock<BroodEggBlock> ACTIVE_BROOD_EGG = block("active_brood_egg", p -> new BroodEggBlock(p, new double[]{1, 0, 1, 15, 1, 15}, new double[]{2, 1, 2, 14, 16, 14}), BlockBehaviour.Properties.of().mapColor(MapColor.TERRACOTTA_PURPLE).strength(1.2F).sound(SoundType.SLIME_BLOCK).noOcclusion().lightLevel(state -> 8).noLootTable());
    public static final DeferredBlock<DecorBlock> HATCHED_BROOD_EGG = block("hatched_brood_egg", p -> new DecorBlock(p, true, new double[]{1, 0, 1, 15, 1, 15}, new double[]{2, 1, 2, 14, 8, 14}), BlockBehaviour.Properties.of().mapColor(MapColor.TERRACOTTA_PURPLE).strength(1.2F).sound(SoundType.SLIME_BLOCK).noOcclusion().noLootTable());
    public static final DeferredBlock<DecorBlock> BROOD_EGG_HUSKS = block("brood_egg_husks", p -> new DecorBlock(p, true, new double[]{0.5, 0, 0.5, 15.5, 1, 15.5}, new double[]{2, 1, 2, 14, 7, 14}), BlockBehaviour.Properties.of().mapColor(MapColor.TERRACOTTA_PURPLE).strength(1.2F).sound(SoundType.SLIME_BLOCK).noOcclusion().noLootTable());
    public static final DeferredBlock<WallDecalBlock> WALL_BROOD_EGGS = block("wall_brood_eggs", p -> new WallDecalBlock(p, new double[]{0, 1, 9, 16, 15, 16}), decal(MapColor.TERRACOTTA_PURPLE, SoundType.SLIME_BLOCK).lightLevel(state -> 4));
    public static final DeferredBlock<DecorBlock> HANGING_BROOD_SAC = block("hanging_brood_sac", p -> new DecorBlock(p, false, new double[]{3, 0, 3, 13, 16, 13}), BlockBehaviour.Properties.of().mapColor(MapColor.TERRACOTTA_PURPLE).strength(0.4F).sound(SoundType.SLIME_BLOCK).noOcclusion().pushReaction(PushReaction.DESTROY).lightLevel(state -> 5));
    public static final DeferredBlock<DecorBlock> POTTING_BENCH = block("potting_bench", p -> new DecorBlock(p, true, new double[]{0, 0, 1.5, 16, 12.4, 14.5}), BlockBehaviour.Properties.of().mapColor(MapColor.WOOD).strength(1.2F).sound(SoundType.WOOD).noOcclusion());
    public static final DeferredBlock<DecorBlock> INFECTED_POTTING_BENCH = block("infected_potting_bench", p -> new DecorBlock(p, true, new double[]{0, 0, 1.5, 16, 12.4, 14.5}), BlockBehaviour.Properties.of().mapColor(MapColor.WOOD).strength(1.2F).sound(SoundType.WOOD).noOcclusion().lightLevel(state -> 3));
    public static final DeferredBlock<DecorBlock> SEED_TRAYS = block("seed_trays", p -> new DecorBlock(p, true, new double[]{0.8, 0, 2, 15.2, 15.4, 14}), BlockBehaviour.Properties.of().mapColor(MapColor.METAL).strength(1.2F).sound(SoundType.METAL).noOcclusion());
    public static final DeferredBlock<DecorBlock> PLANT_POTS = block("plant_pots", p -> new DecorBlock(p, false, new double[]{1, 0, 1.5, 15, 7, 15}), BlockBehaviour.Properties.of().mapColor(MapColor.METAL).strength(0.4F).sound(SoundType.METAL).noOcclusion().pushReaction(PushReaction.DESTROY));
    public static final DeferredBlock<DecorBlock> LARGE_PLANTER = block("large_planter", p -> new DecorBlock(p, true, new double[]{2, 0, 2, 14, 9.3, 14}), BlockBehaviour.Properties.of().mapColor(MapColor.METAL).strength(1.2F).sound(SoundType.METAL).noOcclusion());
    public static final DeferredBlock<DecorBlock> INFECTED_PLANTER = block("infected_planter", p -> new DecorBlock(p, true, new double[]{2, 0, 2, 14, 9.3, 14}), BlockBehaviour.Properties.of().mapColor(MapColor.METAL).strength(1.2F).sound(SoundType.METAL).noOcclusion().lightLevel(state -> 4));
    public static final DeferredBlock<DecorBlock> GROW_BED = block("grow_bed", p -> new DecorBlock(p, true, new double[]{0, 0, 0, 16, 9, 16}), BlockBehaviour.Properties.of().mapColor(MapColor.WOOD).strength(1.2F).sound(SoundType.WOOD).noOcclusion());
    public static final DeferredBlock<DecorBlock> SOIL_BAGS = block("soil_bags", p -> new DecorBlock(p, true, new double[]{1, 0, 2, 15, 7.6, 15}), BlockBehaviour.Properties.of().mapColor(MapColor.METAL).strength(1.2F).sound(SoundType.METAL).noOcclusion());
    public static final DeferredBlock<DecorBlock> WHEELBARROW = block("wheelbarrow", p -> new DecorBlock(p, true, new double[]{2.5, 0, 0, 13.5, 11, 13}), BlockBehaviour.Properties.of().mapColor(MapColor.METAL).strength(1.2F).sound(SoundType.METAL).noOcclusion());
    public static final DeferredBlock<WallDecalBlock> GARDEN_TOOL_RACK = block("garden_tool_rack", p -> new WallDecalBlock(p, new double[]{0.5, 0, 13, 15.5, 16, 16}), decal(MapColor.WOOD, SoundType.WOOD));
    public static final DeferredBlock<DecorBlock> HOSE_REEL = block("hose_reel", p -> new DecorBlock(p, true, new double[]{1, 0, 3.5, 15, 12.5, 12.5}), BlockBehaviour.Properties.of().mapColor(MapColor.METAL).strength(1.2F).sound(SoundType.METAL).noOcclusion());
    public static final DeferredBlock<WallDecalBlock> LIFE_RING = block("life_ring", p -> new WallDecalBlock(p, new double[]{1, 1, 13.6, 15, 16, 16}), decal(MapColor.COLOR_ORANGE, SoundType.WOOL));
    public static final DeferredBlock<DecorBlock> MOORING_BOLLARD = block("mooring_bollard", p -> new DecorBlock(p, true, new double[]{2.5, 0, 2.5, 13.5, 11, 13.5}), BlockBehaviour.Properties.of().mapColor(MapColor.METAL).strength(1.2F).sound(SoundType.METAL).noOcclusion());
    public static final DeferredBlock<DecorBlock> ROPE_COIL = block("rope_coil", p -> new DecorBlock(p, false, new double[]{2.5, 0, 2.5, 13.5, 5.7, 13.5}), BlockBehaviour.Properties.of().mapColor(MapColor.SAND).strength(0.4F).sound(SoundType.WOOL).noOcclusion().pushReaction(PushReaction.DESTROY));
    public static final DeferredBlock<DecorBlock> WELLHEAD = block("wellhead", p -> new DecorBlock(p, true, new double[]{4.5, 0, 4.5, 11.5, 16, 11.5}, new double[]{0.6, 6.3, 5, 15.4, 12.3, 11}), BlockBehaviour.Properties.of().mapColor(MapColor.METAL).strength(1.2F).sound(SoundType.METAL).noOcclusion());

    public static final DeferredBlock<DecorBlock> WATERING_CANS = block("watering_cans", p -> new DecorBlock(p, false, new double[]{2, 0, 3, 14, 9, 15.4}), BlockBehaviour.Properties.of().mapColor(MapColor.METAL).strength(0.4F).sound(SoundType.METAL).noOcclusion().pushReaction(PushReaction.DESTROY));
    public static final DeferredBlock<DecorBlock> SPECIMEN_CASE = block("specimen_case", p -> new DecorBlock(p, true, new double[]{0, 0, 1.5, 16, 16, 14.5}), BlockBehaviour.Properties.of().mapColor(MapColor.WOOD).strength(1.2F).sound(SoundType.WOOD).noOcclusion());
    public static final DeferredBlock<DecorBlock> MICROSCOPE = block("microscope", p -> new DecorBlock(p, false, new double[]{4.5, 0, 4, 11.5, 12.6, 12}), BlockBehaviour.Properties.of().mapColor(MapColor.METAL).strength(0.4F).sound(SoundType.METAL).noOcclusion().pushReaction(PushReaction.DESTROY));
    public static final DeferredBlock<DecorBlock> SPECIMEN_JARS = block("specimen_jars", p -> new DecorBlock(p, false, new double[]{2, 0, 2.5, 14, 5.4, 12.5}), BlockBehaviour.Properties.of().mapColor(MapColor.METAL).strength(0.4F).sound(SoundType.METAL).noOcclusion().pushReaction(PushReaction.DESTROY));
    public static final DeferredBlock<WallDecalBlock> BOTANY_BOARD = block("botany_board", p -> new WallDecalBlock(p, new double[]{0, 1.4, 15, 16, 14.6, 16}), decal(MapColor.WOOD, SoundType.WOOD));
    public static final DeferredBlock<DecorBlock> PLANT_LABELS = block("plant_labels", p -> new DecorBlock(p, false, new double[]{2, 0, 2.5, 14, 8, 13.5}), BlockBehaviour.Properties.of().mapColor(MapColor.WOOD).strength(0.4F).sound(SoundType.WOOD).noOcclusion().pushReaction(PushReaction.DESTROY));
    public static final DeferredBlock<DecorBlock> IRRIGATION_PIPE = block("irrigation_pipe", p -> new DecorBlock(p, false, new double[]{0, 9.8, 6.8, 16, 16, 9.2}), BlockBehaviour.Properties.of().mapColor(MapColor.METAL).strength(0.4F).sound(SoundType.METAL).noOcclusion().pushReaction(PushReaction.DESTROY));
    public static final DeferredBlock<MultiDecorBlock> LARGE_BROOD_EGG = fixture("large_brood_egg", MapColor.TERRACOTTA_PURPLE, new int[][]{{0, 0, 0}, {0, 1, 0}}, new double[]{0.5, 0, 0.5, 15.5, 1, 15.5}, new double[]{1, 1, 1, 15, 28, 15});
    public static final DeferredBlock<WallPanelBlock> SIGN_BOTANICAL = shopSign("sign_botanical");
    public static final DeferredBlock<WallPanelBlock> SIGN_GREENHOUSE = shopSign("sign_greenhouse");
    public static final DeferredBlock<WallPanelBlock> SIGN_SEED_VAULT = shopSign("sign_seed_vault");
    public static final DeferredBlock<WallPanelBlock> SIGN_PLANT_LAB = shopSign("sign_plant_lab");
    public static final DeferredBlock<Block> LAB_PANEL = block("lab_panel", Block::new, BlockBehaviour.Properties.of().mapColor(MapColor.COLOR_LIGHT_GRAY).strength(2.4F, 6.0F).sound(SoundType.METAL).requiresCorrectToolForDrops());
    public static final DeferredBlock<Block> LAB_PANEL_BLUE = block("lab_panel_blue", Block::new, BlockBehaviour.Properties.of().mapColor(MapColor.COLOR_LIGHT_GRAY).strength(2.4F, 6.0F).sound(SoundType.METAL).requiresCorrectToolForDrops());
    public static final DeferredBlock<Block> TECH_PANEL = block("tech_panel", Block::new, BlockBehaviour.Properties.of().mapColor(MapColor.COLOR_LIGHT_GRAY).strength(2.4F, 6.0F).sound(SoundType.METAL).requiresCorrectToolForDrops());
    public static final DeferredBlock<Block> TECH_PANEL_DARK = block("tech_panel_dark", Block::new, BlockBehaviour.Properties.of().mapColor(MapColor.COLOR_LIGHT_GRAY).strength(2.4F, 6.0F).sound(SoundType.METAL).requiresCorrectToolForDrops());
    public static final DeferredBlock<Block> TECH_PANEL_VENT = block("tech_panel_vent", Block::new, BlockBehaviour.Properties.of().mapColor(MapColor.COLOR_LIGHT_GRAY).strength(2.4F, 6.0F).sound(SoundType.METAL).requiresCorrectToolForDrops());
    public static final DeferredBlock<Block> TECH_PANEL_LIT = block("tech_panel_lit", Block::new, BlockBehaviour.Properties.of().mapColor(MapColor.COLOR_LIGHT_GRAY).strength(2.4F, 6.0F).sound(SoundType.METAL).requiresCorrectToolForDrops().lightLevel(state -> 7));
    public static final DeferredBlock<Block> LAB_FLOOR = block("lab_floor", Block::new, BlockBehaviour.Properties.of().mapColor(MapColor.STONE).strength(2.4F, 6.0F).sound(SoundType.STONE).requiresCorrectToolForDrops());
    public static final DeferredBlock<Block> LAB_FLOOR_DARK = block("lab_floor_dark", Block::new, BlockBehaviour.Properties.of().mapColor(MapColor.STONE).strength(2.4F, 6.0F).sound(SoundType.STONE).requiresCorrectToolForDrops());
    public static final DeferredBlock<Block> LAB_FLOOR_ACCENT = block("lab_floor_accent", Block::new, BlockBehaviour.Properties.of().mapColor(MapColor.STONE).strength(2.4F, 6.0F).sound(SoundType.STONE).requiresCorrectToolForDrops());
    public static final DeferredBlock<Block> LIGHT_PANEL = block("light_panel", Block::new, BlockBehaviour.Properties.of().mapColor(MapColor.COLOR_LIGHT_GRAY).strength(2.4F, 6.0F).sound(SoundType.METAL).requiresCorrectToolForDrops().lightLevel(state -> 15));
    public static final DeferredBlock<Block> LIGHT_PANEL_DEAD = block("light_panel_dead", Block::new, BlockBehaviour.Properties.of().mapColor(MapColor.COLOR_LIGHT_GRAY).strength(2.4F, 6.0F).sound(SoundType.METAL).requiresCorrectToolForDrops());
    public static final DeferredBlock<Block> BOARD_CONCRETE = block("board_concrete", Block::new, BlockBehaviour.Properties.of().mapColor(MapColor.STONE).strength(2.4F, 6.0F).sound(SoundType.STONE).requiresCorrectToolForDrops());
    public static final DeferredBlock<Block> BOARD_CONCRETE_STAINED = block("board_concrete_stained", Block::new, BlockBehaviour.Properties.of().mapColor(MapColor.STONE).strength(2.4F, 6.0F).sound(SoundType.STONE).requiresCorrectToolForDrops());
    public static final DeferredBlock<GreenhouseGlassBlock> OBSERVATION_GLASS = block("observation_glass", GreenhouseGlassBlock::new, BlockBehaviour.Properties.of().mapColor(MapColor.NONE).strength(1.2F, 6.0F).sound(SoundType.GLASS).noOcclusion().isSuffocating((state, level, pos) -> false).isViewBlocking((state, level, pos) -> false));
    public static final DeferredBlock<GreenhouseGlassBlock> OBSERVATION_GLASS_CRACKED = block("observation_glass_cracked", GreenhouseGlassBlock::new, BlockBehaviour.Properties.of().mapColor(MapColor.NONE).strength(1.2F, 6.0F).sound(SoundType.GLASS).noOcclusion().isSuffocating((state, level, pos) -> false).isViewBlocking((state, level, pos) -> false));
    public static final DeferredBlock<DecorBlock> LAB_CONSOLE = block("lab_console", p -> new DecorBlock(p, true, new double[]{0, 0, 4, 16, 12, 16}, new double[]{0, 12, 12.4, 16, 24, 16}), BlockBehaviour.Properties.of().mapColor(MapColor.COLOR_LIGHT_GRAY).strength(1.5F).sound(SoundType.METAL).noOcclusion().lightLevel(state -> 6));
    public static final DeferredBlock<DecorBlock> LAB_CONSOLE_BROKEN = block("lab_console_broken", p -> new DecorBlock(p, true, new double[]{0, 0, 4, 16, 12, 16}, new double[]{0, 12, 12.4, 16, 24, 16}), BlockBehaviour.Properties.of().mapColor(MapColor.COLOR_LIGHT_GRAY).strength(1.5F).sound(SoundType.METAL).noOcclusion());
    public static final DeferredBlock<DecorBlock> RESEARCH_COMPUTER = block("research_computer", p -> new DecorBlock(p, true, new double[]{3, 0, 5, 13, 13, 15}, new double[]{2, 12, 4, 14, 22, 11}), BlockBehaviour.Properties.of().mapColor(MapColor.COLOR_LIGHT_GRAY).strength(1.5F).sound(SoundType.METAL).noOcclusion().lightLevel(state -> 5));
    public static final DeferredBlock<DecorBlock> RESEARCH_TABLE = block("research_table", p -> new DecorBlock(p, true, new double[]{0, 0, 1, 16, 12.6, 15}, new double[]{2, 12.6, 8, 8.5, 18.5, 14}), BlockBehaviour.Properties.of().mapColor(MapColor.COLOR_LIGHT_GRAY).strength(1.5F).sound(SoundType.METAL).noOcclusion().lightLevel(state -> 3));
    public static final DeferredBlock<WallDecalBlock> DATA_TERMINAL = block("data_terminal", p -> new WallDecalBlock(p, new double[]{3, 2.5, 12.6, 13, 14, 16}), BlockBehaviour.Properties.of().mapColor(MapColor.COLOR_LIGHT_GRAY).strength(0.8F).sound(SoundType.METAL).noCollission().noOcclusion().lightLevel(state -> 5));
    public static final DeferredBlock<WallDecalBlock> INFO_SCREEN = block("info_screen", p -> new WallDecalBlock(p, new double[]{0.5, 2.5, 14.6, 15.5, 13.5, 16}), BlockBehaviour.Properties.of().mapColor(MapColor.COLOR_LIGHT_GRAY).strength(0.8F).sound(SoundType.METAL).noCollission().noOcclusion().lightLevel(state -> 7));
    public static final DeferredBlock<WallDecalBlock> INFO_SCREEN_BROKEN = block("info_screen_broken", p -> new WallDecalBlock(p, new double[]{0.5, 2.5, 14.6, 15.5, 13.5, 16}), BlockBehaviour.Properties.of().mapColor(MapColor.COLOR_LIGHT_GRAY).strength(0.8F).sound(SoundType.METAL).noCollission().noOcclusion());
    public static final DeferredBlock<WallDecalBlock> COLD_WALL_LIGHT = block("cold_wall_light", p -> new WallDecalBlock(p, new double[]{6, 1, 13.4, 10, 15, 16}), BlockBehaviour.Properties.of().mapColor(MapColor.COLOR_LIGHT_GRAY).strength(0.8F).sound(SoundType.METAL).noCollission().noOcclusion().lightLevel(state -> 13));
    public static final DeferredBlock<WallDecalBlock> SERVICE_PANEL = block("service_panel", p -> new WallDecalBlock(p, new double[]{2, 2, 14, 14, 14, 16}), BlockBehaviour.Properties.of().mapColor(MapColor.COLOR_LIGHT_GRAY).strength(0.8F).sound(SoundType.METAL).noCollission().noOcclusion());
    public static final DeferredBlock<MultiDecorBlock> SAMPLE_CABINET = litFixture("sample_cabinet", MapColor.COLOR_LIGHT_GRAY, 4, new int[][]{{0, 0, 0}, {0, 1, 0}}, new double[]{1, 0, 2.6, 15, 31, 16});
    public static final DeferredBlock<MultiDecorBlock> STASIS_POD = litFixture("stasis_pod", MapColor.COLOR_LIGHT_GRAY, 10, new int[][]{{0, 0, 0}, {0, 1, 0}, {0, 2, 0}}, new double[]{0, 0, 0, 16, 48, 16});
    public static final DeferredBlock<MultiDecorBlock> STASIS_POD_EMPTY = litFixture("stasis_pod_empty", MapColor.COLOR_LIGHT_GRAY, 0, new int[][]{{0, 0, 0}, {0, 1, 0}, {0, 2, 0}}, new double[]{0, 0, 0, 16, 6.5, 16}, new double[]{0, 41.5, 0, 16, 48, 16}, new double[]{1, 6.5, 12.8, 15, 41.5, 15}, new double[]{1, 6.5, 1, 2.8, 41.5, 15}, new double[]{13.2, 6.5, 1, 15, 41.5, 15});
    public static final DeferredBlock<MultiDecorBlock> STASIS_POD_BROKEN = litFixture("stasis_pod_broken", MapColor.COLOR_LIGHT_GRAY, 2, new int[][]{{0, 0, 0}, {0, 1, 0}, {0, 2, 0}}, new double[]{0, 0, 0, 16, 6.5, 16}, new double[]{0, 41.5, 0, 16, 48, 16}, new double[]{1, 6.5, 12.8, 15, 41.5, 15});
    public static final DeferredBlock<MultiDecorBlock> SUBJECT_PLATFORM = litFixture("subject_platform", MapColor.COLOR_LIGHT_GRAY, 5, new int[][]{{0, 0, 0}, {-1, 0, -1}, {0, 0, -1}, {1, 0, -1}, {-1, 0, 0}, {1, 0, 0}, {-1, 0, 1}, {0, 0, 1}, {1, 0, 1}}, new double[]{-14, 0, -14, 30, 3, 30});

    private static DeferredBlock<Block> plating(String name, MapColor color) {
        return block(name, Block::new, BlockBehaviour.Properties.of().mapColor(color).strength(4.0F, 9.0F).sound(SoundType.METAL).requiresCorrectToolForDrops());
    }

    private static DeferredBlock<WallDecalBlock> levelSign(String name, MapColor color) {
        return block(name, p -> new WallDecalBlock(p, new double[]{2, 3, 15, 14, 14, 16}),
                BlockBehaviour.Properties.of().mapColor(color).strength(0.8F).sound(SoundType.METAL).noCollission().noOcclusion());
    }

    private static DeferredBlock<Block> container(String name, MapColor color) {
        return block(name, ContainerBlock::new, BlockBehaviour.Properties.of().mapColor(color).strength(5.0F, 9.0F).sound(SoundType.METAL).requiresCorrectToolForDrops());
    }

    private static <B extends Block> DeferredBlock<B> block(String name, Function<BlockBehaviour.Properties, B> factory, BlockBehaviour.Properties properties) {
        DeferredBlock<B> block = BLOCKS.register(name, () -> factory.apply(properties));
        ITEMS.registerSimpleBlockItem(block);
        return block;
    }
}
