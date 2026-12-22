package com.eygarxion.deadmeridian.client;

import com.eygarxion.deadmeridian.DeadMeridian;
import com.eygarxion.deadmeridian.network.PlayerSpeech;
import com.eygarxion.deadmeridian.network.SurvivorSpeech;
import net.minecraft.client.Minecraft;
import net.minecraft.client.resources.sounds.EntityBoundSoundInstance;
import net.minecraft.sounds.SoundEvent;
import net.minecraft.sounds.SoundSource;
import net.minecraft.world.entity.Entity;


public final class Voices {
    private Voices() {
    }

    public static void survivor(SurvivorSpeech speech) {
        int voice = speech.voice();
        String slot = voice >= 100 ? "m" + (voice - 100) : "v" + voice;
        play(speech.entity(), "survivor." + language() + "." + slot + "." + speech.key(), SoundSource.NEUTRAL, speech.volume());
    }

    public static void player(PlayerSpeech speech) {
        play(speech.entity(), "player." + language() + "." + speech.key(), SoundSource.PLAYERS, 1.0F);
    }

    private static void play(int id, String path, SoundSource source, float volume) {
        Minecraft minecraft = Minecraft.getInstance();
        if (minecraft.level == null) {
            return;
        }
        Entity entity = minecraft.level.getEntity(id);
        if (entity == null) {
            return;
        }
        if (minecraft.getSoundManager().getSoundEvent(DeadMeridian.id(path)) == null) {
            return;
        }
        SoundEvent event = SoundEvent.createVariableRangeEvent(DeadMeridian.id(path));
        minecraft.getSoundManager().play(new EntityBoundSoundInstance(event, source, volume, 1.0F, entity, entity.getRandom().nextLong()));
    }

    public static String language() {
        return Minecraft.getInstance().getLanguageManager().getSelected().startsWith("tr") ? "tr" : "en";
    }
}
