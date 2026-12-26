package com.eygarxion.deadmeridian.crafting;

import net.minecraft.core.BlockPos;
import net.minecraft.server.level.ServerPlayer;

import java.util.function.BiConsumer;

public final class WorkbenchExtension {
    private static BiConsumer<ServerPlayer, BlockPos> attachments;

    private WorkbenchExtension() {
    }

    public static void attachments(BiConsumer<ServerPlayer, BlockPos> opener) {
        attachments = opener;
    }

    static boolean open(ServerPlayer player, BlockPos pos) {
        if (attachments == null) {
            return false;
        }
        attachments.accept(player, pos);
        return true;
    }
}
