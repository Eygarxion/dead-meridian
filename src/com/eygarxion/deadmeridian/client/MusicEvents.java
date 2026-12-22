package com.eygarxion.deadmeridian.client;

import com.eygarxion.deadmeridian.DeadMeridian;
import com.eygarxion.deadmeridian.network.SiteMusic;
import com.eygarxion.deadmeridian.registry.ModSounds;
import net.minecraft.client.Minecraft;
import net.minecraft.client.player.LocalPlayer;
import net.minecraft.core.registries.Registries;
import net.minecraft.sounds.Music;
import net.minecraft.tags.TagKey;
import net.minecraft.world.entity.EntityType;
import net.minecraft.world.entity.Mob;
import net.neoforged.api.distmarker.Dist;
import net.neoforged.bus.api.SubscribeEvent;
import net.neoforged.fml.common.EventBusSubscriber;
import net.neoforged.neoforge.client.event.SelectMusicEvent;


@EventBusSubscriber(modid = DeadMeridian.MOD_ID, value = Dist.CLIENT)
public final class MusicEvents {
    private static Music calm;
    private static Music site;
    private static Music menu;
    private static Music raid;
    private static Music boss;
    private static final TagKey<EntityType<?>> BOSSES = TagKey.create(Registries.ENTITY_TYPE, DeadMeridian.id("bosses"));
    private static final double BOSS_RANGE = 40.0;
    private static final int BOSS_LINGER = 200;
    private static boolean fighting;
    private static int lastBoss;
    private static int lastCheck;
    private static boolean inside;
    private static boolean pending;
    private static boolean started;

    private MusicEvents() {
    }

    public static void accept(SiteMusic signal) {
        if (signal.inside() && !inside) {
            pending = true;
            started = false;
        }
        inside = signal.inside();
    }

    @SubscribeEvent
    public static void onSelectMusic(SelectMusicEvent event) {
        if (calm == null) {
            calm = new Music(ModSounds.MUSIC_CALM, 1200, 3600, false);
            site = new Music(ModSounds.MUSIC_TENSE, 0, 20, true);
            menu = new Music(ModSounds.MUSIC_MENU, 20, 600, true);
            raid = new Music(ModSounds.MUSIC_RAID, 0, 20, true);
            boss = new Music(ModSounds.MUSIC_HORDE, 0, 20, true);
        }
        Minecraft minecraft = Minecraft.getInstance();
        if (minecraft.player == null) {
            inside = false;
            pending = false;
            fighting = false;
            event.setMusic(menu);
            return;
        }
        if (event.getOriginalMusic() == null) {
            return;
        }
        if (RaidClient.active()) {
            pending = false;
            fighting = false;
            event.setMusic(raid);
            return;
        }
        LocalPlayer player = minecraft.player;
        if (player.tickCount != lastCheck && player.tickCount % 20 == 0) {
            lastCheck = player.tickCount;
            boolean near = !player.level().getEntitiesOfClass(Mob.class, player.getBoundingBox().inflate(BOSS_RANGE),
                    mob -> mob.isAlive() && mob.isAggressive() && mob.getType().is(BOSSES)).isEmpty();
            if (near) {
                lastBoss = player.tickCount;
                fighting = true;
            } else if (fighting && Math.abs(player.tickCount - lastBoss) > BOSS_LINGER) {
                fighting = false;
                if (minecraft.getMusicManager().isPlayingMusic(boss)) {
                    minecraft.getMusicManager().stopPlaying();
                }
            }
        }
        if (fighting) {
            pending = false;
            event.setMusic(boss);
            return;
        }
        boolean playing = minecraft.getMusicManager().isPlayingMusic(site);
        if (pending && playing) {
            started = true;
        } else if (pending && started) {
            pending = false;
        }
        event.setMusic(pending || playing ? site : calm);
    }
}
