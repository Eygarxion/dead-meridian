package com.helcar.deadmeridian.buildings;

import com.helcar.kiyamet.Kiyamet;
import com.helcar.kiyamet.registry.Legacy;
import com.helcar.kiyamet.registry.ModBlockEntities;
import net.neoforged.bus.api.IEventBus;
import net.neoforged.fml.ModContainer;
import net.neoforged.fml.config.ModConfig;
import net.neoforged.neoforge.common.NeoForge;
import net.neoforged.neoforge.event.BlockEntityTypeAddBlocksEvent;


public final class Buildings {
    public static final String ID = Kiyamet.MOD_ID;

    private Buildings() {
    }

    public static void init(IEventBus modBus, ModContainer container) {
        BuildingBlocks.BLOCKS.register(modBus);
        BuildingBlocks.ITEMS.register(modBus);
        BuildingBlocks.ENTITIES.register(modBus);
        BuildingBlocks.SOUNDS.register(modBus);
        Legacy.alias("deadmeridian_buildings", BuildingBlocks.BLOCKS, BuildingBlocks.ITEMS, BuildingBlocks.ENTITIES, BuildingBlocks.SOUNDS);
        modBus.addListener(Buildings::addBlocks);
        container.registerConfig(ModConfig.Type.COMMON, AirdropConfig.SPEC, "deadmeridian-airdrop.toml");
        NeoForge.EVENT_BUS.register(Airdrops.class);
    }

    private static void addBlocks(BlockEntityTypeAddBlocksEvent event) {
        event.modify(ModBlockEntities.WALL_WRITING.get(), BuildingBlocks.WRITING_HELP.get(), BuildingBlocks.WRITING_EVACUATED.get());
        event.modify(ModBlockEntities.VEHICLE_STORAGE.get(), BuildingBlocks.HELICOPTER_WRECK.get());
    }
}
