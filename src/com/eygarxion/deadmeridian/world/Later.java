package com.eygarxion.deadmeridian.world;

import net.minecraft.server.MinecraftServer;
import net.neoforged.bus.api.SubscribeEvent;
import net.neoforged.neoforge.event.server.ServerStoppedEvent;
import net.neoforged.neoforge.event.tick.ServerTickEvent;

import java.util.ArrayList;
import java.util.List;

public final class Later {
    private record Task(int due, Runnable action) {
    }

    private static final List<Task> TASKS = new ArrayList<>();

    private Later() {
    }

    public static void run(MinecraftServer server, int ticks, Runnable action) {
        TASKS.add(new Task(server.getTickCount() + ticks, action));
    }

    @SubscribeEvent
    public static void onServerTick(ServerTickEvent.Post event) {
        if (TASKS.isEmpty()) {
            return;
        }
        int now = event.getServer().getTickCount();
        List<Task> due = TASKS.stream().filter(task -> task.due() <= now).toList();
        TASKS.removeAll(due);
        due.forEach(task -> task.action().run());
    }

    @SubscribeEvent
    public static void onServerStopped(ServerStoppedEvent event) {
        TASKS.clear();
    }
}
