package com.eygarxion.deadmeridian.registry;

import com.eygarxion.deadmeridian.DeadMeridian;
import com.eygarxion.deadmeridian.entity.Abomination;
import com.eygarxion.deadmeridian.entity.Aircraft;
import com.eygarxion.deadmeridian.entity.Bandit;
import com.eygarxion.deadmeridian.entity.BlindZombie;
import com.eygarxion.deadmeridian.entity.BroodMother;
import com.eygarxion.deadmeridian.entity.Bulwark;
import com.eygarxion.deadmeridian.entity.Crawler;
import com.eygarxion.deadmeridian.entity.Drifter;
import com.eygarxion.deadmeridian.entity.HurledBlock;
import com.eygarxion.deadmeridian.entity.Meltdown;
import com.eygarxion.deadmeridian.entity.Motorcycle;
import com.eygarxion.deadmeridian.entity.Professor;
import com.eygarxion.deadmeridian.entity.Prowler;
import com.eygarxion.deadmeridian.entity.Runaway;
import com.eygarxion.deadmeridian.entity.Runner;
import com.eygarxion.deadmeridian.entity.Screamer;
import com.eygarxion.deadmeridian.entity.Seat;
import com.eygarxion.deadmeridian.entity.Snare;
import com.eygarxion.deadmeridian.entity.Soldier;
import com.eygarxion.deadmeridian.entity.Spitter;
import com.eygarxion.deadmeridian.entity.SubjectZero;
import com.eygarxion.deadmeridian.entity.Survivor;
import com.eygarxion.deadmeridian.entity.Swollen;
import com.eygarxion.deadmeridian.entity.Turned;
import com.eygarxion.deadmeridian.entity.Wheelchair;
import com.eygarxion.deadmeridian.entity.projectile.AcidSpit;
import com.eygarxion.deadmeridian.entity.projectile.Grenade;
import com.eygarxion.deadmeridian.entity.projectile.Molotov;
import com.eygarxion.deadmeridian.entity.projectile.PipeBomb;
import com.eygarxion.deadmeridian.entity.projectile.RadSludge;
import com.eygarxion.deadmeridian.entity.projectile.SmokeGrenade;
import com.eygarxion.deadmeridian.entity.projectile.SnareGlob;
import net.minecraft.core.registries.Registries;
import net.minecraft.world.entity.EntityType;
import net.minecraft.world.entity.MobCategory;
import net.minecraft.world.entity.SpawnPlacementTypes;
import net.minecraft.world.entity.monster.Monster;
import net.minecraft.world.level.levelgen.Heightmap;
import net.neoforged.neoforge.event.entity.EntityAttributeCreationEvent;
import net.neoforged.neoforge.event.entity.RegisterSpawnPlacementsEvent;
import net.neoforged.neoforge.registries.DeferredHolder;
import net.neoforged.neoforge.registries.DeferredRegister;

import java.util.List;

public final class ModEntities {
    public static final DeferredRegister<EntityType<?>> ENTITY_TYPES = DeferredRegister.create(Registries.ENTITY_TYPE, DeadMeridian.MOD_ID);

    public static final DeferredHolder<EntityType<?>, EntityType<Aircraft>> GYROCOPTER = ENTITY_TYPES.register("gyrocopter",
            () -> EntityType.Builder.<Aircraft>of((type, level) -> new Aircraft(type, level, Aircraft.Kind.GYROCOPTER, ModItems.GYROCOPTER),
                    MobCategory.MISC).sized(2.4F, 2.5F).clientTrackingRange(10).updateInterval(1).build("gyrocopter"));
    public static final DeferredHolder<EntityType<?>, EntityType<Aircraft>> HUEY = ENTITY_TYPES.register("huey",
            () -> EntityType.Builder.<Aircraft>of((type, level) -> new Aircraft(type, level, Aircraft.Kind.HUEY, ModItems.HUEY), MobCategory.MISC)
                    .sized(3.8F, 4.1F).clientTrackingRange(12).updateInterval(1).build("huey"));
    public static final DeferredHolder<EntityType<?>, EntityType<Swollen>> SWOLLEN = ENTITY_TYPES.register("swollen",
            () -> EntityType.Builder.of(Swollen::new, MobCategory.MONSTER).sized(1.1F, 1.95F).eyeHeight(1.7F).clientTrackingRange(8)
                    .build("swollen"));
    public static final DeferredHolder<EntityType<?>, EntityType<Prowler>> PROWLER = ENTITY_TYPES.register("prowler",
            () -> EntityType.Builder.of(Prowler::new, MobCategory.MONSTER).sized(0.7F, 1.9F).eyeHeight(1.65F).clientTrackingRange(10)
                    .updateInterval(1).build("prowler"));
    public static final DeferredHolder<EntityType<?>, EntityType<Screamer>> SCREAMER = ENTITY_TYPES.register("screamer",
            () -> EntityType.Builder.of(Screamer::new, MobCategory.MONSTER).sized(0.45F, 1.1F).eyeHeight(0.95F).clientTrackingRange(8)
                    .build("screamer"));
    public static final DeferredHolder<EntityType<?>, EntityType<Abomination>> ABOMINATION = ENTITY_TYPES.register("abomination",
            () -> EntityType.Builder.of(Abomination::new, MobCategory.MONSTER).sized(1.8F, 3.1F).eyeHeight(2.5F).clientTrackingRange(12)
                    .build("abomination"));
    public static final DeferredHolder<EntityType<?>, EntityType<Bulwark>> BULWARK = ENTITY_TYPES.register("bulwark",
            () -> EntityType.Builder.of(Bulwark::new, MobCategory.MONSTER).sized(1.6F, 3.8F).eyeHeight(3.3F).clientTrackingRange(12)
                    .build("bulwark"));
    public static final DeferredHolder<EntityType<?>, EntityType<Runner>> RUNNER = ENTITY_TYPES.register("runner",
            () -> EntityType.Builder.of(Runner::new, MobCategory.MONSTER).sized(0.6F, 1.95F).eyeHeight(1.74F).clientTrackingRange(10)
                    .build("runner"));
    public static final DeferredHolder<EntityType<?>, EntityType<BlindZombie>> BLIND = ENTITY_TYPES.register("blind",
            () -> EntityType.Builder.of(BlindZombie::new, MobCategory.MONSTER).sized(0.6F, 2.0F).eyeHeight(1.75F).clientTrackingRange(8)
                    .build("blind"));
    public static final DeferredHolder<EntityType<?>, EntityType<Crawler>> CRAWLER = ENTITY_TYPES.register("crawler",
            () -> EntityType.Builder.of(Crawler::new, MobCategory.MONSTER).sized(0.8F, 0.6F).eyeHeight(0.4F).clientTrackingRange(8).build("crawler"));
    public static final DeferredHolder<EntityType<?>, EntityType<Spitter>> SPITTER = ENTITY_TYPES.register("spitter",
            () -> EntityType.Builder.of(Spitter::new, MobCategory.MONSTER).sized(0.6F, 1.9F).eyeHeight(1.6F).clientTrackingRange(10)
                    .build("spitter"));
    public static final DeferredHolder<EntityType<?>, EntityType<AcidSpit>> ACID_SPIT = ENTITY_TYPES.register("acid_spit",
            () -> EntityType.Builder.<AcidSpit>of(AcidSpit::new, MobCategory.MISC).sized(0.3F, 0.3F).clientTrackingRange(8).updateInterval(2)
                    .build("acid_spit"));
    public static final DeferredHolder<EntityType<?>, EntityType<Snare>> SNARE = ENTITY_TYPES.register("snare",
            () -> EntityType.Builder.of(Snare::new, MobCategory.MONSTER).sized(0.7F, 2.5F).eyeHeight(2.25F).clientTrackingRange(10).build("snare"));
    public static final DeferredHolder<EntityType<?>, EntityType<SnareGlob>> SNARE_GLOB = ENTITY_TYPES.register("snare_glob",
            () -> EntityType.Builder.<SnareGlob>of(SnareGlob::new, MobCategory.MISC).sized(0.3F, 0.3F).clientTrackingRange(8).updateInterval(1)
                    .build("snare_glob"));
    public static final DeferredHolder<EntityType<?>, EntityType<Drifter>> DRIFTER = ENTITY_TYPES.register("drifter",
            () -> EntityType.Builder.of(Drifter::new, MobCategory.MONSTER).sized(1.0F, 4.5F).eyeHeight(4.1F).clientTrackingRange(12)
                    .updateInterval(1).build("drifter"));
    public static final DeferredHolder<EntityType<?>, EntityType<Meltdown>> MELTDOWN = ENTITY_TYPES.register("meltdown",
            () -> EntityType.Builder.of(Meltdown::new, MobCategory.MONSTER).sized(1.9F, 4.4F).eyeHeight(3.9F).clientTrackingRange(12)
                    .build("meltdown"));
    public static final DeferredHolder<EntityType<?>, EntityType<Runaway>> RUNAWAY = ENTITY_TYPES.register("runaway",
            () -> EntityType.Builder.of(Runaway::new, MobCategory.MONSTER).sized(1.3F, 3.7F).eyeHeight(3.3F).clientTrackingRange(12)
                    .updateInterval(1).build("runaway"));
    public static final DeferredHolder<EntityType<?>, EntityType<BroodMother>> BROOD_MOTHER = ENTITY_TYPES.register("brood_mother",
            () -> EntityType.Builder.of(BroodMother::new, MobCategory.MONSTER).sized(2.8F, 3.4F).eyeHeight(2.7F).clientTrackingRange(12)
                    .build("brood_mother"));
    public static final DeferredHolder<EntityType<?>, EntityType<SubjectZero>> SUBJECT_ZERO = ENTITY_TYPES.register("subject_zero",
            () -> EntityType.Builder.of(SubjectZero::new, MobCategory.MONSTER).sized(1.2F, 3.7F).eyeHeight(3.35F).clientTrackingRange(12)
                    .build("subject_zero"));
    public static final DeferredHolder<EntityType<?>, EntityType<RadSludge>> RAD_SLUDGE = ENTITY_TYPES.register("rad_sludge",
            () -> EntityType.Builder.<RadSludge>of(RadSludge::new, MobCategory.MISC).sized(0.5F, 0.5F).clientTrackingRange(8).updateInterval(2)
                    .build("rad_sludge"));
    public static final DeferredHolder<EntityType<?>, EntityType<Turned>> TURNED = ENTITY_TYPES.register("turned",
            () -> EntityType.Builder.of(Turned::new, MobCategory.MONSTER).sized(0.6F, 1.95F).eyeHeight(1.74F).clientTrackingRange(10)
                    .build("turned"));
    public static final DeferredHolder<EntityType<?>, EntityType<Bandit>> BANDIT = ENTITY_TYPES.register("bandit",
            () -> EntityType.Builder.of(Bandit::new, MobCategory.MONSTER).sized(0.6F, 1.8F).eyeHeight(1.62F).clientTrackingRange(10).build("bandit"));
    public static final DeferredHolder<EntityType<?>, EntityType<Soldier>> SOLDIER = ENTITY_TYPES.register("soldier",
            () -> EntityType.Builder.of(Soldier::new, MobCategory.CREATURE).sized(0.6F, 1.8F).eyeHeight(1.62F).clientTrackingRange(10)
                    .build("soldier"));
    public static final DeferredHolder<EntityType<?>, EntityType<Survivor>> SURVIVOR = ENTITY_TYPES.register("survivor",
            () -> EntityType.Builder.of(Survivor::new, MobCategory.CREATURE).sized(0.6F, 1.75F).eyeHeight(1.55F).clientTrackingRange(10)
                    .build("survivor"));
    public static final DeferredHolder<EntityType<?>, EntityType<Professor>> PROFESSOR = ENTITY_TYPES.register("professor",
            () -> EntityType.Builder.of(Professor::new, MobCategory.MISC).sized(0.6F, 1.8F).eyeHeight(1.6F).clientTrackingRange(10)
                    .build("professor"));
    public static final DeferredHolder<EntityType<?>, EntityType<Motorcycle>> MOTORCYCLE = ENTITY_TYPES.register("motorcycle",
            () -> EntityType.Builder.<Motorcycle>of(Motorcycle::new, MobCategory.MISC).sized(0.9F, 1.25F).clientTrackingRange(10).updateInterval(1)
                    .build("motorcycle"));
    public static final DeferredHolder<EntityType<?>, EntityType<Wheelchair>> WHEELCHAIR = ENTITY_TYPES.register("wheelchair",
            () -> EntityType.Builder.<Wheelchair>of(Wheelchair::new, MobCategory.MISC).sized(0.85F, 0.7F).noSummon().clientTrackingRange(10)
                    .build("wheelchair"));
    public static final DeferredHolder<EntityType<?>, EntityType<Seat>> SEAT = ENTITY_TYPES.register("seat",
            () -> EntityType.Builder.<Seat>of(Seat::new, MobCategory.MISC).sized(0.001F, 0.001F).noSummon().clientTrackingRange(10)
                    .updateInterval(20).build("seat"));
    public static final DeferredHolder<EntityType<?>, EntityType<HurledBlock>> HURLED_BLOCK = ENTITY_TYPES.register("hurled_block",
            () -> EntityType.Builder.<HurledBlock>of(HurledBlock::new, MobCategory.MISC).sized(0.98F, 0.98F).clientTrackingRange(8).updateInterval(2)
                    .build("hurled_block"));
    public static final DeferredHolder<EntityType<?>, EntityType<Molotov>> MOLOTOV = ENTITY_TYPES.register("molotov",
            () -> EntityType.Builder.<Molotov>of(Molotov::new, MobCategory.MISC).sized(0.25F, 0.25F).clientTrackingRange(6).updateInterval(5)
                    .build("molotov"));
    public static final DeferredHolder<EntityType<?>, EntityType<PipeBomb>> PIPE_BOMB = ENTITY_TYPES.register("pipe_bomb",
            () -> EntityType.Builder.<PipeBomb>of(PipeBomb::new, MobCategory.MISC).sized(0.25F, 0.25F).clientTrackingRange(8).updateInterval(5)
                    .build("pipe_bomb"));
    public static final DeferredHolder<EntityType<?>, EntityType<Grenade>> GRENADE = ENTITY_TYPES.register("grenade",
            () -> EntityType.Builder.<Grenade>of(Grenade::new, MobCategory.MISC).sized(0.25F, 0.25F).clientTrackingRange(8).updateInterval(5)
                    .build("grenade"));
    public static final DeferredHolder<EntityType<?>, EntityType<SmokeGrenade>> SMOKE_GRENADE = ENTITY_TYPES.register("smoke_grenade",
            () -> EntityType.Builder.<SmokeGrenade>of(SmokeGrenade::new, MobCategory.MISC).sized(0.25F, 0.25F).clientTrackingRange(10)
                    .updateInterval(5).build("smoke_grenade"));

    private ModEntities() {
    }

    public static void registerAttributes(EntityAttributeCreationEvent event) {
        event.put(SWOLLEN.get(), Swollen.createAttributes().build());
        event.put(PROWLER.get(), Prowler.createAttributes().build());
        event.put(SCREAMER.get(), Screamer.createAttributes().build());
        event.put(ABOMINATION.get(), Abomination.createAttributes().build());
        event.put(BULWARK.get(), Bulwark.createAttributes().build());
        event.put(RUNNER.get(), Runner.createAttributes().build());
        event.put(BLIND.get(), BlindZombie.createAttributes().build());
        event.put(CRAWLER.get(), Crawler.createAttributes().build());
        event.put(TURNED.get(), Turned.createAttributes().build());
        event.put(SPITTER.get(), Spitter.createAttributes().build());
        event.put(SNARE.get(), Snare.createAttributes().build());
        event.put(DRIFTER.get(), Drifter.createAttributes().build());
        event.put(MELTDOWN.get(), Meltdown.createAttributes().build());
        event.put(RUNAWAY.get(), Runaway.createAttributes().build());
        event.put(BROOD_MOTHER.get(), BroodMother.createAttributes().build());
        event.put(SUBJECT_ZERO.get(), SubjectZero.createAttributes().build());
        event.put(BANDIT.get(), Bandit.createAttributes().build());
        event.put(SURVIVOR.get(), Survivor.createAttributes().build());
        event.put(SOLDIER.get(), Soldier.createAttributes().build());
        event.put(PROFESSOR.get(), Professor.createAttributes().build());
    }

    public static void registerSpawnPlacements(RegisterSpawnPlacementsEvent event) {
        for (EntityType<? extends Monster> type : List.<EntityType<? extends Monster>>of(SWOLLEN.get(), PROWLER.get(), SCREAMER.get(), RUNNER.get(),
                BLIND.get(), CRAWLER.get(), TURNED.get(), SPITTER.get(), SNARE.get())) {
            event.register(type, SpawnPlacementTypes.ON_GROUND, Heightmap.Types.MOTION_BLOCKING_NO_LEAVES,
                    Monster::checkMonsterSpawnRules, RegisterSpawnPlacementsEvent.Operation.REPLACE);
        }
        event.register(ABOMINATION.get(), SpawnPlacementTypes.ON_GROUND, Heightmap.Types.MOTION_BLOCKING_NO_LEAVES,
                Abomination::checkSpawnRules, RegisterSpawnPlacementsEvent.Operation.REPLACE);
    }
}
