package com.eygarxion.deadmeridian.world;

import com.eygarxion.deadmeridian.network.GenderPrompt;
import com.eygarxion.deadmeridian.registry.ModAttachments;
import net.minecraft.commands.Commands;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.world.entity.player.Player;
import net.neoforged.bus.api.SubscribeEvent;
import net.neoforged.neoforge.event.RegisterCommandsEvent;
import net.neoforged.neoforge.event.entity.player.PlayerEvent;
import net.neoforged.neoforge.network.PacketDistributor;


public final class Genders {
    private Genders() {
    }

    public static void ask(Player player) {
        if (player instanceof ServerPlayer server) {
            PacketDistributor.sendToPlayer(server, new GenderPrompt((byte) (int) server.getData(ModAttachments.GENDER)));
        }
    }

    public static void set(ServerPlayer player, int gender) {
        if (gender == 0 || gender == 1) {
            player.setData(ModAttachments.GENDER, gender);
        }
    }

    @SubscribeEvent
    public static void onLogin(PlayerEvent.PlayerLoggedInEvent event) {
        if (event.getEntity().getData(ModAttachments.GENDER) < 0) {
            ask(event.getEntity());
        } else if (event.getEntity() instanceof ServerPlayer player) {
            StarterKits.ask(player);
        }
    }

    @SubscribeEvent
    public static void onCommands(RegisterCommandsEvent event) {
        event.getDispatcher().register(Commands.literal("gender").executes(ctx -> {
            ask(ctx.getSource().getPlayerOrException());
            return 1;
        }));
    }
}
