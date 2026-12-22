package com.eygarxion.deadmeridian.registry;

import com.eygarxion.deadmeridian.DeadMeridian;
import com.eygarxion.deadmeridian.world.AirdropConfig;
import com.eygarxion.deadmeridian.world.Airdrops;
import net.neoforged.bus.api.IEventBus;
import net.neoforged.fml.ModContainer;
import net.neoforged.fml.config.ModConfig;
import net.neoforged.neoforge.common.NeoForge;
import net.neoforged.neoforge.event.BlockEntityTypeAddBlocksEvent;


public final class SiteSetup {
    public static final String ID = DeadMeridian.MOD_ID;

    private SiteSetup() {
    }

    public static void init(IEventBus modBus, ModContainer container) {
        SiteBlocks.BLOCKS.register(modBus);
        SiteBlocks.ITEMS.register(modBus);
        SiteBlocks.ENTITIES.register(modBus);
        SiteBlocks.SOUNDS.register(modBus);
        Legacy.alias("deadmeridian_buildings", SiteBlocks.BLOCKS, SiteBlocks.ITEMS, SiteBlocks.ENTITIES, SiteBlocks.SOUNDS);
        modBus.addListener(SiteSetup::addBlocks);
        container.registerConfig(ModConfig.Type.COMMON, AirdropConfig.SPEC, "deadmeridian-airdrop.toml");
        NeoForge.EVENT_BUS.register(Airdrops.class);
    }

    private static void addBlocks(BlockEntityTypeAddBlocksEvent event) {
        event.modify(ModBlockEntities.WALL_WRITING.get(), SiteBlocks.WRITING_HELP.get(), SiteBlocks.WRITING_EVACUATED.get());
        event.modify(ModBlockEntities.VEHICLE_STORAGE.get(), SiteBlocks.HELICOPTER_WRECK.get());
    }
}
