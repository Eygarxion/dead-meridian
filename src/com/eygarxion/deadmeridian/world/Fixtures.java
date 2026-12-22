package com.eygarxion.deadmeridian.world;

import com.eygarxion.deadmeridian.DeadMeridian;
import com.eygarxion.deadmeridian.world.structure.Relocated;
import net.minecraft.core.BlockPos;
import net.minecraft.core.registries.Registries;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.tags.TagKey;
import net.minecraft.world.level.block.Block;
import net.minecraft.world.level.block.state.BlockState;
import net.neoforged.bus.api.SubscribeEvent;
import net.neoforged.neoforge.event.level.BlockDropsEvent;


public final class Fixtures {
    public static final TagKey<Block> FIXTURE = TagKey.create(Registries.BLOCK, DeadMeridian.id("structure_fixture"));

    private Fixtures() {
    }

    public static boolean barren(BlockState state, ServerLevel level, BlockPos pos) {
        return state.is(FIXTURE) && level.structureManager().getStructureWithPieceAt(pos,
                structure -> structure.unwrapKey().map(key -> Relocated.ours(key.location())).orElse(false)).isValid();
    }

    @SubscribeEvent
    public static void onDrops(BlockDropsEvent event) {
        if (event.getLevel() instanceof ServerLevel level && barren(event.getState(), level, event.getPos())) {
            event.getDrops().clear();
        }
    }
}
