package com.eygarxion.deadmeridian.client;

import com.eygarxion.deadmeridian.DeadMeridian;
import net.minecraft.client.Minecraft;
import net.minecraft.client.resources.sounds.SoundInstance;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.sounds.SoundSource;
import net.minecraft.world.entity.player.Player;
import net.neoforged.api.distmarker.Dist;
import net.neoforged.bus.api.SubscribeEvent;
import net.neoforged.fml.common.EventBusSubscriber;
import net.neoforged.neoforge.client.event.sound.PlaySoundEvent;

import java.util.ArrayDeque;
import java.util.Deque;
import java.util.HashMap;
import java.util.Map;

@EventBusSubscriber(modid = DeadMeridian.MOD_ID, value = Dist.CLIENT)
public final class SoundCrowd {
    private static final long WINDOW = 1500L;
    private static final int PER_SOUND = 3;
    private static final int TOTAL = 12;
    private static final double CLOSE = 7.0 * 7.0;
    private static final Map<ResourceLocation, Deque<Long>> RECENT = new HashMap<>();
    private static final Deque<Long> ALL = new ArrayDeque<>();
    private static final String[] PRIORITY = {"screamer.", "abomination.", "bulwark.", "drifter.", "meltdown.", "runaway.", "brood_mother.",
            "subject_zero.", "raid.", "bandit.", "survivor."};

    private SoundCrowd() {
    }

    @SubscribeEvent
    public static void onPlay(PlaySoundEvent event) {
        SoundInstance sound = event.getSound();
        if (sound == null || sound.getSource() != SoundSource.HOSTILE || priority(sound.getLocation())) {
            return;
        }
        long now = System.currentTimeMillis();
        trim(ALL, now);
        Deque<Long> mine = RECENT.computeIfAbsent(sound.getLocation(), key -> new ArrayDeque<>());
        trim(mine, now);
        boolean close = close(sound);
        if (!close && (mine.size() >= PER_SOUND || ALL.size() >= TOTAL) || close && ALL.size() >= TOTAL * 2) {
            event.setSound(null);
            return;
        }
        mine.addLast(now);
        ALL.addLast(now);
        if (RECENT.size() > 256) {
            RECENT.values().removeIf(Deque::isEmpty);
        }
    }

    private static boolean priority(ResourceLocation id) {
        if (!id.getNamespace().equals(DeadMeridian.MOD_ID)) {
            return !id.getNamespace().equals(ResourceLocation.DEFAULT_NAMESPACE);
        }
        String path = id.getPath();
        for (String prefix : PRIORITY) {
            if (path.startsWith(prefix)) {
                return true;
            }
        }
        return false;
    }

    private static boolean close(SoundInstance sound) {
        Player player = Minecraft.getInstance().player;
        if (player == null || sound.isRelative()) {
            return true;
        }
        double dx = sound.getX() - player.getX();
        double dy = sound.getY() - player.getY();
        double dz = sound.getZ() - player.getZ();
        return dx * dx + dy * dy + dz * dz < CLOSE;
    }

    private static void trim(Deque<Long> times, long now) {
        while (!times.isEmpty() && now - times.peekFirst() > WINDOW) {
            times.removeFirst();
        }
    }
}
