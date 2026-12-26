package com.eygarxion.deadmeridian.world;

import com.eygarxion.deadmeridian.crafting.WorkbenchMenu;
import com.eygarxion.deadmeridian.entity.Soldier;
import net.minecraft.ChatFormatting;
import net.minecraft.network.chat.Component;
import net.minecraft.network.protocol.game.ClientboundSetSubtitleTextPacket;
import net.minecraft.network.protocol.game.ClientboundSetTitleTextPacket;
import net.minecraft.network.protocol.game.ClientboundSetTitlesAnimationPacket;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.world.inventory.AbstractContainerMenu;
import net.minecraft.world.inventory.PlayerEnderChestContainer;
import net.minecraft.world.inventory.Slot;
import net.neoforged.bus.api.SubscribeEvent;
import net.neoforged.neoforge.event.entity.player.PlayerContainerEvent;
import net.neoforged.neoforge.event.entity.player.PlayerEvent;
import net.neoforged.neoforge.event.tick.PlayerTickEvent;
import net.neoforged.neoforge.items.SlotItemHandler;

import java.util.HashMap;
import java.util.List;
import java.util.Map;
import java.util.UUID;

public final class ZoneLaw {
    private static final double WITNESS_RANGE = 28.0;
    private static final double SHARE_RANGE = 16.0;
    private static final Map<UUID, Session> OPENED = new HashMap<>();
    private static final Map<UUID, SafeZones.Zone> INSIDE = new HashMap<>();

    private static final class Session {
        private final int stored;
        private final int carried;
        private boolean shared;

        private Session(int stored, int carried) {
            this.stored = stored;
            this.carried = carried;
        }
    }

    private ZoneLaw() {
    }

    private static boolean own(Slot slot, ServerPlayer player) {
        return slot.container == player.getInventory() || slot.container instanceof PlayerEnderChestContainer
                || slot.container instanceof Belongings || slot instanceof SlotItemHandler;
    }

    private static int stored(AbstractContainerMenu menu, ServerPlayer player) {
        int total = 0;
        if (menu instanceof WorkbenchMenu) {
            return total;
        }
        for (Slot slot : menu.slots) {
            if (!own(slot, player) && slot.hasItem()) {
                total += slot.getItem().getCount();
            }
        }
        return total;
    }

    private static int carried(ServerPlayer player) {
        int total = player.containerMenu.getCarried().getCount();
        for (int i = 0; i < player.getInventory().getContainerSize(); i++) {
            total += player.getInventory().getItem(i).getCount();
        }
        return total;
    }

    private static boolean joined(ServerPlayer player) {
        boolean shared = false;
        for (ServerPlayer other : player.serverLevel().players()) {
            Session session = other == player ? null : OPENED.get(other.getUUID());
            if (session != null && other.distanceToSqr(player) < SHARE_RANGE * SHARE_RANGE) {
                session.shared = true;
                shared = true;
            }
        }
        return shared;
    }

    @SubscribeEvent
    public static void onOpen(PlayerContainerEvent.Open event) {
        if (event.getEntity() instanceof ServerPlayer player && SafeZones.get(player.serverLevel()).at(player.blockPosition()) != null) {
            Session session = new Session(stored(event.getContainer(), player), carried(player));
            session.shared = joined(player);
            OPENED.put(player.getUUID(), session);
        }
    }

    @SubscribeEvent
    public static void onClose(PlayerContainerEvent.Close event) {
        if (!(event.getEntity() instanceof ServerPlayer player)) {
            return;
        }
        Session before = OPENED.remove(player.getUUID());
        if (before == null || player.isCreative() || player.isSpectator() || stored(event.getContainer(), player) >= before.stored
                || before.shared && carried(player) <= before.carried) {
            return;
        }
        ServerLevel level = player.serverLevel();
        SafeZones.Zone zone = SafeZones.get(level).at(player.blockPosition());
        if (zone == null) {
            return;
        }
        List<Soldier> witnesses = level.getEntitiesOfClass(Soldier.class, player.getBoundingBox().inflate(WITNESS_RANGE),
                soldier -> soldier.isAlive() && soldier.hasLineOfSight(player));
        if (witnesses.isEmpty()) {
            return;
        }
        SafeZones.get(level).markHostile(zone.center, player.getUUID());
        for (Soldier soldier : level.getEntitiesOfClass(Soldier.class, player.getBoundingBox().inflate(96.0), Soldier::isAlive)) {
            soldier.declareEnemy(player);
        }
        player.sendSystemMessage(Component.translatable("message.deadmeridian.zone.caught").withStyle(ChatFormatting.RED));
    }

    @SubscribeEvent
    public static void onTick(PlayerTickEvent.Post event) {
        if (!(event.getEntity() instanceof ServerPlayer player) || player.tickCount % 20 != 7) {
            return;
        }
        SafeZones.Zone zone = SafeZones.get(player.serverLevel()).near(player.blockPosition(), 28);
        SafeZones.Zone last = zone == null ? INSIDE.remove(player.getUUID()) : INSIDE.put(player.getUUID(), zone);
        if (zone != null && last != zone) {
            boolean hostile = zone.hostile.contains(player.getUUID());
            player.connection.send(new ClientboundSetTitlesAnimationPacket(10, 70, 20));
            player.connection.send(new ClientboundSetTitleTextPacket(Component.translatable("title.deadmeridian.zone")
                    .withStyle(hostile ? ChatFormatting.RED : ChatFormatting.GOLD)));
            player.connection.send(new ClientboundSetSubtitleTextPacket(Component.translatable(hostile ? "title.deadmeridian.zone.hostile"
                    : "title.deadmeridian.zone.rules").withStyle(ChatFormatting.GRAY)));
        }
    }

    @SubscribeEvent
    public static void onLogout(PlayerEvent.PlayerLoggedOutEvent event) {
        OPENED.remove(event.getEntity().getUUID());
        INSIDE.remove(event.getEntity().getUUID());
    }
}
