package com.eygarxion.deadmeridian.registry;

import com.eygarxion.deadmeridian.DeadMeridian;
import net.minecraft.core.registries.Registries;
import net.minecraft.sounds.SoundEvent;
import net.neoforged.neoforge.registries.DeferredHolder;
import net.neoforged.neoforge.registries.DeferredRegister;


public final class ModSounds {
    public static final DeferredRegister<SoundEvent> SOUNDS = DeferredRegister.create(Registries.SOUND_EVENT, DeadMeridian.MOD_ID);

    public static final DeferredHolder<SoundEvent, SoundEvent> INFECTED = sound("player.infected");
    public static final DeferredHolder<SoundEvent, SoundEvent> HUEY_ROTOR = sound("aircraft.huey");
    public static final DeferredHolder<SoundEvent, SoundEvent> GYROCOPTER_ROTOR = sound("aircraft.gyrocopter");
    public static final DeferredHolder<SoundEvent, SoundEvent> MOTORCYCLE_ENGINE = sound("motorcycle.engine");
    public static final DeferredHolder<SoundEvent, SoundEvent> HMG_FIRE = sound("turret.hmg");
    public static final DeferredHolder<SoundEvent, SoundEvent> AA_FIRE = sound("turret.aa");
    public static final DeferredHolder<SoundEvent, SoundEvent> GEIGER_CLICK = sound("geiger.click");
    public static final DeferredHolder<SoundEvent, SoundEvent> SWOLLEN_AMBIENT = sound("swollen.ambient");
    public static final DeferredHolder<SoundEvent, SoundEvent> SWOLLEN_HURT = sound("swollen.hurt");
    public static final DeferredHolder<SoundEvent, SoundEvent> SWOLLEN_DEATH = sound("swollen.death");
    public static final DeferredHolder<SoundEvent, SoundEvent> PROWLER_AMBIENT = sound("prowler.ambient");
    public static final DeferredHolder<SoundEvent, SoundEvent> PROWLER_POUNCE = sound("prowler.pounce");
    public static final DeferredHolder<SoundEvent, SoundEvent> PROWLER_HURT = sound("prowler.hurt");
    public static final DeferredHolder<SoundEvent, SoundEvent> PROWLER_DEATH = sound("prowler.death");
    public static final DeferredHolder<SoundEvent, SoundEvent> SCREAMER_SOB = sound("screamer.sob");
    public static final DeferredHolder<SoundEvent, SoundEvent> SCREAMER_SCREAM = sound("screamer.scream");
    public static final DeferredHolder<SoundEvent, SoundEvent> SCREAMER_HURT = sound("screamer.hurt");
    public static final DeferredHolder<SoundEvent, SoundEvent> SPITTER_AMBIENT = sound("spitter.ambient");
    public static final DeferredHolder<SoundEvent, SoundEvent> SPITTER_CHARGE = sound("spitter.charge");
    public static final DeferredHolder<SoundEvent, SoundEvent> SPITTER_SPIT = sound("spitter.spit");
    public static final DeferredHolder<SoundEvent, SoundEvent> SPITTER_HURT = sound("spitter.hurt");
    public static final DeferredHolder<SoundEvent, SoundEvent> SPITTER_DEATH = sound("spitter.death");
    public static final DeferredHolder<SoundEvent, SoundEvent> ACID_SPLASH = sound("acid.splash");
    public static final DeferredHolder<SoundEvent, SoundEvent> SNARE_AMBIENT = sound("snare.ambient");
    public static final DeferredHolder<SoundEvent, SoundEvent> SNARE_CHARGE = sound("snare.charge");
    public static final DeferredHolder<SoundEvent, SoundEvent> SNARE_SPIT = sound("snare.spit");
    public static final DeferredHolder<SoundEvent, SoundEvent> SNARE_SPLAT = sound("snare.splat");
    public static final DeferredHolder<SoundEvent, SoundEvent> SNARE_PULL = sound("snare.pull");
    public static final DeferredHolder<SoundEvent, SoundEvent> SNARE_HURT = sound("snare.hurt");
    public static final DeferredHolder<SoundEvent, SoundEvent> SNARE_DEATH = sound("snare.death");
    public static final DeferredHolder<SoundEvent, SoundEvent> RUNAWAY_AMBIENT = sound("runaway.ambient");
    public static final DeferredHolder<SoundEvent, SoundEvent> RUNAWAY_ATTACK = sound("runaway.attack");
    public static final DeferredHolder<SoundEvent, SoundEvent> RUNAWAY_SCREECH = sound("runaway.screech");
    public static final DeferredHolder<SoundEvent, SoundEvent> RUNAWAY_LEAP = sound("runaway.leap");
    public static final DeferredHolder<SoundEvent, SoundEvent> RUNAWAY_CLIMB = sound("runaway.climb");
    public static final DeferredHolder<SoundEvent, SoundEvent> RUNAWAY_HURT = sound("runaway.hurt");
    public static final DeferredHolder<SoundEvent, SoundEvent> RUNAWAY_DEATH = sound("runaway.death");
    public static final DeferredHolder<SoundEvent, SoundEvent> BROOD_MOTHER_AMBIENT = sound("brood_mother.ambient");
    public static final DeferredHolder<SoundEvent, SoundEvent> BROOD_MOTHER_BIRTH = sound("brood_mother.birth");
    public static final DeferredHolder<SoundEvent, SoundEvent> BROOD_MOTHER_SPIT = sound("brood_mother.spit");
    public static final DeferredHolder<SoundEvent, SoundEvent> BROOD_MOTHER_STEP = sound("brood_mother.step");
    public static final DeferredHolder<SoundEvent, SoundEvent> BROOD_MOTHER_HURT = sound("brood_mother.hurt");
    public static final DeferredHolder<SoundEvent, SoundEvent> BROOD_MOTHER_DEATH = sound("brood_mother.death");
    public static final DeferredHolder<SoundEvent, SoundEvent> SUBJECT_ZERO_AMBIENT = sound("subject_zero.ambient");
    public static final DeferredHolder<SoundEvent, SoundEvent> SUBJECT_ZERO_PULSE = sound("subject_zero.pulse");
    public static final DeferredHolder<SoundEvent, SoundEvent> SUBJECT_ZERO_BLINK = sound("subject_zero.blink");
    public static final DeferredHolder<SoundEvent, SoundEvent> SUBJECT_ZERO_LAUGH = sound("subject_zero.laugh");
    public static final DeferredHolder<SoundEvent, SoundEvent> SUBJECT_ZERO_HURT = sound("subject_zero.hurt");
    public static final DeferredHolder<SoundEvent, SoundEvent> SUBJECT_ZERO_DEATH = sound("subject_zero.death");
    public static final DeferredHolder<SoundEvent, SoundEvent> DRIFTER_AMBIENT = sound("drifter.ambient");
    public static final DeferredHolder<SoundEvent, SoundEvent> DRIFTER_ATTACK = sound("drifter.attack");
    public static final DeferredHolder<SoundEvent, SoundEvent> DRIFTER_SHRIEK = sound("drifter.shriek");
    public static final DeferredHolder<SoundEvent, SoundEvent> DRIFTER_LEAP = sound("drifter.leap");
    public static final DeferredHolder<SoundEvent, SoundEvent> DRIFTER_CLING = sound("drifter.cling");
    public static final DeferredHolder<SoundEvent, SoundEvent> DRIFTER_SCREAM = sound("drifter.scream");
    public static final DeferredHolder<SoundEvent, SoundEvent> DRIFTER_HURT = sound("drifter.hurt");
    public static final DeferredHolder<SoundEvent, SoundEvent> DRIFTER_DEATH = sound("drifter.death");
    public static final DeferredHolder<SoundEvent, SoundEvent> MELTDOWN_AMBIENT = sound("meltdown.ambient");
    public static final DeferredHolder<SoundEvent, SoundEvent> MELTDOWN_ATTACK = sound("meltdown.attack");
    public static final DeferredHolder<SoundEvent, SoundEvent> MELTDOWN_ROAR = sound("meltdown.roar");
    public static final DeferredHolder<SoundEvent, SoundEvent> MELTDOWN_LOB = sound("meltdown.lob");
    public static final DeferredHolder<SoundEvent, SoundEvent> MELTDOWN_VENT = sound("meltdown.vent");
    public static final DeferredHolder<SoundEvent, SoundEvent> MELTDOWN_HURT = sound("meltdown.hurt");
    public static final DeferredHolder<SoundEvent, SoundEvent> MELTDOWN_DEATH = sound("meltdown.death");
    public static final DeferredHolder<SoundEvent, SoundEvent> ABOMINATION_AMBIENT = sound("abomination.ambient");
    public static final DeferredHolder<SoundEvent, SoundEvent> ABOMINATION_ROAR = sound("abomination.roar");
    public static final DeferredHolder<SoundEvent, SoundEvent> ABOMINATION_HURT = sound("abomination.hurt");
    public static final DeferredHolder<SoundEvent, SoundEvent> ABOMINATION_DEATH = sound("abomination.death");
    public static final DeferredHolder<SoundEvent, SoundEvent> ABOMINATION_STEP = sound("abomination.step");
    public static final DeferredHolder<SoundEvent, SoundEvent> ABOMINATION_ATTACK = sound("abomination.attack");
    public static final DeferredHolder<SoundEvent, SoundEvent> ABOMINATION_RIP = sound("abomination.rip");
    public static final DeferredHolder<SoundEvent, SoundEvent> ABOMINATION_SHOCKWAVE = sound("abomination.shockwave");
    public static final DeferredHolder<SoundEvent, SoundEvent> BULWARK_AMBIENT = sound("bulwark.ambient");
    public static final DeferredHolder<SoundEvent, SoundEvent> BULWARK_ROAR = sound("bulwark.roar");
    public static final DeferredHolder<SoundEvent, SoundEvent> BULWARK_HURT = sound("bulwark.hurt");
    public static final DeferredHolder<SoundEvent, SoundEvent> BULWARK_DEATH = sound("bulwark.death");
    public static final DeferredHolder<SoundEvent, SoundEvent> BULWARK_STEP = sound("bulwark.step");
    public static final DeferredHolder<SoundEvent, SoundEvent> BULWARK_CHARGE = sound("bulwark.charge");
    public static final DeferredHolder<SoundEvent, SoundEvent> BULWARK_SLAM = sound("bulwark.slam");
    public static final DeferredHolder<SoundEvent, SoundEvent> BULWARK_THROW = sound("bulwark.throw");
    public static final DeferredHolder<SoundEvent, SoundEvent> RUNNER_AMBIENT = sound("runner.ambient");
    public static final DeferredHolder<SoundEvent, SoundEvent> RUNNER_HURT = sound("runner.hurt");
    public static final DeferredHolder<SoundEvent, SoundEvent> RUNNER_DEATH = sound("runner.death");
    public static final DeferredHolder<SoundEvent, SoundEvent> BLIND_AMBIENT = sound("blind.ambient");
    public static final DeferredHolder<SoundEvent, SoundEvent> BLIND_ALERT = sound("blind.alert");
    public static final DeferredHolder<SoundEvent, SoundEvent> BLIND_HURT = sound("blind.hurt");
    public static final DeferredHolder<SoundEvent, SoundEvent> BLIND_DEATH = sound("blind.death");
    public static final DeferredHolder<SoundEvent, SoundEvent> CRAWLER_AMBIENT = sound("crawler.ambient");
    public static final DeferredHolder<SoundEvent, SoundEvent> CRAWLER_HURT = sound("crawler.hurt");
    public static final DeferredHolder<SoundEvent, SoundEvent> CRAWLER_DEATH = sound("crawler.death");
    public static final DeferredHolder<SoundEvent, SoundEvent> CRAWLER_DRAG = sound("crawler.drag");
    public static final DeferredHolder<SoundEvent, SoundEvent> INFECTION_HEARTBEAT = sound("infection.heartbeat");
    public static final DeferredHolder<SoundEvent, SoundEvent> MUSIC_CALM = sound("music.calm");
    public static final DeferredHolder<SoundEvent, SoundEvent> MUSIC_TENSE = sound("music.tense");
    public static final DeferredHolder<SoundEvent, SoundEvent> MUSIC_RAID = sound("music.raid");
    public static final DeferredHolder<SoundEvent, SoundEvent> MUSIC_HORDE = sound("music.horde");
    public static final DeferredHolder<SoundEvent, SoundEvent> RAID_HORDE = sound("raid.horde");
    public static final DeferredHolder<SoundEvent, SoundEvent> MUSIC_MENU = sound("music.menu");
    public static final DeferredHolder<SoundEvent, SoundEvent> ALARM_KLAXON = sound("alarm.klaxon");

    private ModSounds() {
    }

    private static DeferredHolder<SoundEvent, SoundEvent> sound(String name) {
        return SOUNDS.register(name, () -> SoundEvent.createVariableRangeEvent(DeadMeridian.id(name)));
    }
}
