package com.eygarxion.deadmeridian.client;

import com.eygarxion.deadmeridian.DeadMeridian;
import com.eygarxion.deadmeridian.entity.Soldier;
import com.eygarxion.deadmeridian.network.BanditSpeech;
import net.minecraft.client.Minecraft;
import net.minecraft.client.resources.sounds.EntityBoundSoundInstance;
import net.minecraft.client.resources.sounds.SimpleSoundInstance;
import net.minecraft.sounds.SoundEvent;
import net.minecraft.sounds.SoundSource;
import net.minecraft.util.RandomSource;
import net.minecraft.world.entity.Entity;


public final class BanditVoices {
    private BanditVoices() {
    }

    public static void play(BanditSpeech speech) {
        Minecraft minecraft = Minecraft.getInstance();
        if (minecraft.level == null) {
            return;
        }
        Entity entity = minecraft.level.getEntity(speech.entity());
        if (entity == null) {
            return;
        }
        boolean soldier = entity instanceof Soldier;
        boolean pain = speech.key().startsWith("pain");
        String path = (soldier && !pain ? "soldier." : "bandit.") + language(minecraft) + ".v" + (soldier && pain ? speech.voice() + 3 : speech.voice()) + "." + speech.key();
        SoundSource source = soldier ? SoundSource.NEUTRAL : SoundSource.HOSTILE;
        SoundEvent event = SoundEvent.createVariableRangeEvent(DeadMeridian.id(path));
        long seed = entity.getRandom().nextLong();
        minecraft.getSoundManager().play(pain
                ? new SimpleSoundInstance(event, source, speech.volume(), 1.0F, RandomSource.create(seed), entity.getX(), entity.getEyeY(), entity.getZ())
                : new EntityBoundSoundInstance(event, source, speech.volume(), 1.0F, entity, seed));
    }

    private static String language(Minecraft minecraft) {
        return minecraft.getLanguageManager().getSelected().startsWith("tr") ? "tr" : "en";
    }
}
