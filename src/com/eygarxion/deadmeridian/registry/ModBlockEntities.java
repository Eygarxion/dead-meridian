package com.eygarxion.deadmeridian.registry;

import com.eygarxion.deadmeridian.DeadMeridian;
import com.eygarxion.deadmeridian.block.DecorStorage;
import com.eygarxion.deadmeridian.block.MonitorBlockEntity;
import com.eygarxion.deadmeridian.block.TurretBlockEntity;
import com.eygarxion.deadmeridian.block.VehicleStorage;
import com.eygarxion.deadmeridian.block.WallWritingBlockEntity;
import com.eygarxion.deadmeridian.crafting.WorkbenchBlockEntity;
import com.eygarxion.deadmeridian.power.GeneratorBlockEntity;
import net.minecraft.core.registries.Registries;
import net.minecraft.world.level.block.Block;
import net.minecraft.world.level.block.entity.BlockEntityType;
import net.neoforged.neoforge.registries.DeferredBlock;
import net.neoforged.neoforge.registries.DeferredHolder;
import net.neoforged.neoforge.registries.DeferredRegister;

public final class ModBlockEntities {
    public static final DeferredRegister<BlockEntityType<?>> TYPES = DeferredRegister.create(Registries.BLOCK_ENTITY_TYPE, DeadMeridian.MOD_ID);

    public static final DeferredHolder<BlockEntityType<?>, BlockEntityType<WallWritingBlockEntity>> WALL_WRITING = TYPES.register("wall_writing",
            () -> BlockEntityType.Builder.of(WallWritingBlockEntity::new, ModBlocks.WRITING_STAY_AWAY.get(), ModBlocks.WRITING_INFECTED.get(),
                    ModBlocks.WRITING_DO_NOT_OPEN.get(), ModBlocks.WRITING_NO_WAY_OUT.get(), ModBlocks.WRITING_RUN.get(),
                    ModBlocks.WRITING_DONT_SLEEP.get(), ModBlocks.WRITING_STILL_ALIVE.get(), ModBlocks.WRITING_IT_THINKS.get(),
                    ModBlocks.WRITING_IT_MELTS.get(), ModBlocks.WRITING_DEAD_MOVE.get(), ModBlocks.CHALKBOARD.get()).build(null));
    public static final DeferredHolder<BlockEntityType<?>, BlockEntityType<MonitorBlockEntity>> MONITOR = TYPES.register("monitor",
            () -> BlockEntityType.Builder.of(MonitorBlockEntity::new, ModBlocks.COMPUTER_MONITOR.get()).build(null));
    public static final DeferredHolder<BlockEntityType<?>, BlockEntityType<VehicleStorage>> VEHICLE_STORAGE = TYPES.register("vehicle_storage",
            () -> BlockEntityType.Builder.of(VehicleStorage::new, ModBlocks.VEHICLES.stream().map(DeferredBlock::get)
                    .filter(block -> block.type().storage).toArray(Block[]::new)).build(null));
    public static final DeferredHolder<BlockEntityType<?>, BlockEntityType<DecorStorage>> DECOR_STORAGE = TYPES.register("decor_storage",
            () -> BlockEntityType.Builder.of(DecorStorage::new, ModBlocks.LOCKER.get(), ModBlocks.FRIDGE.get(), ModBlocks.WARDROBE.get(),
                    ModBlocks.BACKPACK.get(), ModBlocks.KITCHEN_COUNTER.get(), ModBlocks.KITCHEN_SINK.get(), ModBlocks.STOVE.get(),
                    ModBlocks.AMMO_CRATE.get(), ModBlocks.DUMPSTER.get(), ModBlocks.TRASH_BIN.get(), ModBlocks.NEWSPAPER_BOX.get(),
                    ModBlocks.MAILBOX.get(), ModBlocks.FILING_CABINET.get(), ModBlocks.VENDING_MACHINE.get(), ModBlocks.MEDICAL_CRATE.get(),
                    ModBlocks.MEDICAL_CART.get(), ModBlocks.SUPPLY_CRATE_GREEN.get(), ModBlocks.SUPPLY_CRATE_BLUE.get(),
                    ModBlocks.RELIEF_BOXES.get(), ModBlocks.SHOW_TRUNK.get(), ModBlocks.TOY_BOX.get(), ModBlocks.SUITCASE.get(),
                    ModBlocks.DUFFEL_BAG.get()).build(null));

    public static final DeferredHolder<BlockEntityType<?>, BlockEntityType<WorkbenchBlockEntity>> WORKBENCH = TYPES.register("military_workbench",
            () -> BlockEntityType.Builder.of(WorkbenchBlockEntity::new, ModBlocks.MILITARY_WORKBENCH.get()).build(null));
    public static final DeferredHolder<BlockEntityType<?>, BlockEntityType<GeneratorBlockEntity>> GENERATOR = TYPES.register("generator",
            () -> BlockEntityType.Builder.of(GeneratorBlockEntity::new, ModBlocks.GENERATOR.get()).build(null));

    public static final DeferredHolder<BlockEntityType<?>, BlockEntityType<TurretBlockEntity>> TURRET = TYPES.register("turret",
            () -> BlockEntityType.Builder.of(TurretBlockEntity::new, ModBlocks.HMG_TURRET.get(), ModBlocks.AA_GUN.get()).build(null));

    private ModBlockEntities() {
    }
}
