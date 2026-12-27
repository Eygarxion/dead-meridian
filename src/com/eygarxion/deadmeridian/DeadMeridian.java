package com.eygarxion.deadmeridian;

import com.eygarxion.deadmeridian.client.menu.MenuConfig;
import com.eygarxion.deadmeridian.compat.BackpackCompat;
import com.eygarxion.deadmeridian.compat.GunNoise;
import com.eygarxion.deadmeridian.compat.QuestBook;
import com.eygarxion.deadmeridian.compat.ReviveCompat;
import com.eygarxion.deadmeridian.entity.Aircraft;
import com.eygarxion.deadmeridian.entity.BanditChatter;
import com.eygarxion.deadmeridian.fuel.Fuel;
import com.eygarxion.deadmeridian.network.ModNetwork;
import com.eygarxion.deadmeridian.registry.ModArmor;
import com.eygarxion.deadmeridian.registry.ModAttachments;
import com.eygarxion.deadmeridian.registry.ModAttributes;
import com.eygarxion.deadmeridian.registry.ModBlockEntities;
import com.eygarxion.deadmeridian.registry.ModBlocks;
import com.eygarxion.deadmeridian.registry.ModEffects;
import com.eygarxion.deadmeridian.registry.ModEntities;
import com.eygarxion.deadmeridian.registry.ModItems;
import com.eygarxion.deadmeridian.registry.ModMenus;
import com.eygarxion.deadmeridian.registry.ModRecipes;
import com.eygarxion.deadmeridian.registry.ModSounds;
import com.eygarxion.deadmeridian.registry.ModStructures;
import com.eygarxion.deadmeridian.registry.ModWeapons;
import com.eygarxion.deadmeridian.registry.SiteSetup;
import com.eygarxion.deadmeridian.skill.Capstones;
import com.eygarxion.deadmeridian.skill.ExtraLoot;
import com.eygarxion.deadmeridian.skill.LootConfig;
import com.eygarxion.deadmeridian.skill.ScarceLoot;
import com.eygarxion.deadmeridian.skill.SkillEffects;
import com.eygarxion.deadmeridian.skill.SkillGuns;
import com.eygarxion.deadmeridian.story.ProfessorZone;
import com.eygarxion.deadmeridian.story.StoryChallenges;
import com.eygarxion.deadmeridian.story.StoryEvents;
import com.eygarxion.deadmeridian.world.AccessoryEvents;
import com.eygarxion.deadmeridian.world.AnimalPopulation;
import com.eygarxion.deadmeridian.world.BloodTrail;
import com.eygarxion.deadmeridian.world.BroodEggs;
import com.eygarxion.deadmeridian.world.ConfigCheck;
import com.eygarxion.deadmeridian.world.DayEscalation;
import com.eygarxion.deadmeridian.world.Disguise;
import com.eygarxion.deadmeridian.world.Fixtures;
import com.eygarxion.deadmeridian.world.GameProfile;
import com.eygarxion.deadmeridian.world.Genders;
import com.eygarxion.deadmeridian.world.InfectionEvents;
import com.eygarxion.deadmeridian.world.InfectionZones;
import com.eygarxion.deadmeridian.world.Later;
import com.eygarxion.deadmeridian.world.LightLure;
import com.eygarxion.deadmeridian.world.MilitaryEvents;
import com.eygarxion.deadmeridian.world.MusicSites;
import com.eygarxion.deadmeridian.world.NoiseConfig;
import com.eygarxion.deadmeridian.world.NoiseEvents;
import com.eygarxion.deadmeridian.world.OutfitPerks;
import com.eygarxion.deadmeridian.world.PlayerVoices;
import com.eygarxion.deadmeridian.world.ProfileEffects;
import com.eygarxion.deadmeridian.world.ProgressionConfig;
import com.eygarxion.deadmeridian.world.RadiationEvents;
import com.eygarxion.deadmeridian.world.RaidManager;
import com.eygarxion.deadmeridian.world.RescueEvents;
import com.eygarxion.deadmeridian.world.SeaLife;
import com.eygarxion.deadmeridian.world.SmokeEvents;
import com.eygarxion.deadmeridian.world.StatusConfig;
import com.eygarxion.deadmeridian.world.Stealth;
import com.eygarxion.deadmeridian.world.StenchEvents;
import com.eygarxion.deadmeridian.world.StructureGarrison;
import com.eygarxion.deadmeridian.world.Threat;
import com.eygarxion.deadmeridian.world.WorldRules;
import com.eygarxion.deadmeridian.world.ZombieDrops;
import com.eygarxion.deadmeridian.world.ZombieOutfits;
import com.eygarxion.deadmeridian.world.ZombieSpawner;
import com.eygarxion.deadmeridian.world.ZoneLaw;
import com.eygarxion.deadmeridian.world.city.CityPlans;
import com.eygarxion.deadmeridian.world.population.PopulationConfig;
import com.eygarxion.deadmeridian.world.population.Populations;
import com.eygarxion.deadmeridian.world.raid.RaidConfig;
import com.eygarxion.deadmeridian.world.structure.Crew;
import com.eygarxion.deadmeridian.world.structure.Guarantees;
import com.eygarxion.deadmeridian.world.structure.StructureConfig;
import net.minecraft.resources.ResourceLocation;
import net.neoforged.api.distmarker.Dist;
import net.neoforged.bus.api.IEventBus;
import net.neoforged.fml.ModContainer;
import net.neoforged.fml.ModList;
import net.neoforged.fml.common.Mod;
import net.neoforged.fml.config.ModConfig;
import net.neoforged.fml.event.config.ModConfigEvent;
import net.neoforged.fml.loading.FMLEnvironment;
import net.neoforged.neoforge.common.NeoForge;

@Mod(DeadMeridian.MOD_ID)
public final class DeadMeridian {
    public static final String MOD_ID = "deadmeridian";

    public DeadMeridian(IEventBus modBus, ModContainer container) {
        modBus.register(ConfigCheck.class);
        Crew.fillRotationTables();
        Combat.init(modBus, container);
        SiteSetup.init(modBus, container);
        if (ModList.get().isLoaded("ftbquests")) {
            QuestBook.install();
        }
        container.registerConfig(ModConfig.Type.COMMON, StructureConfig.SPEC, "deadmeridian-structures.toml");
        container.registerConfig(ModConfig.Type.COMMON, PopulationConfig.SPEC, "deadmeridian-population.toml");
        container.registerConfig(ModConfig.Type.COMMON, LootConfig.SPEC, "deadmeridian-loot.toml");
        container.registerConfig(ModConfig.Type.COMMON, RaidConfig.SPEC, "deadmeridian-raids.toml");
        container.registerConfig(ModConfig.Type.COMMON, ProgressionConfig.SPEC, "deadmeridian-progression.toml");
        container.registerConfig(ModConfig.Type.COMMON, StatusConfig.SPEC, "deadmeridian-status.toml");
        container.registerConfig(ModConfig.Type.COMMON, NoiseConfig.SPEC, "deadmeridian-noise.toml");
        container.registerConfig(ModConfig.Type.COMMON, GameProfile.SPEC, "deadmeridian-profile.toml");
        if (FMLEnvironment.dist == Dist.CLIENT) {
            container.registerConfig(ModConfig.Type.CLIENT, MenuConfig.SPEC, "deadmeridian-client.toml");
        }
        modBus.addListener(ModConfigEvent.Loading.class, StructureConfig::onLoad);
        modBus.addListener(ModConfigEvent.Reloading.class, StructureConfig::onLoad);
        ModEntities.ENTITY_TYPES.register(modBus);
        ModEffects.EFFECTS.register(modBus);
        ModSounds.SOUNDS.register(modBus);
        ModBlocks.BLOCKS.register(modBus);
        ModBlocks.ITEMS.register(modBus);
        ModBlockEntities.TYPES.register(modBus);
        Fuel.COMPONENTS.register(modBus);
        ModItems.ITEMS.register(modBus);
        ModWeapons.ITEMS.register(modBus);
        ModArmor.MATERIALS.register(modBus);
        ModArmor.ITEMS.register(modBus);
        ModItems.TABS.register(modBus);
        ModStructures.TYPES.register(modBus);
        ModStructures.PLACEMENTS.register(modBus);
        ModStructures.PIECES.register(modBus);
        ModStructures.FEATURES.register(modBus);
        ModMenus.MENUS.register(modBus);
        ModAttachments.TYPES.register(modBus);
        ModRecipes.TYPES.register(modBus);
        ModRecipes.SERIALIZERS.register(modBus);
        ModAttributes.ATTRIBUTES.register(modBus);
        ScarceLoot.SCARCE_LOOT.getId();
        ExtraLoot.SERIALIZERS.register(modBus);
        modBus.addListener(ModAttributes::attach);
        modBus.addListener(ModNetwork::register);
        modBus.addListener(ModEntities::registerAttributes);
        modBus.addListener(ModEntities::registerSpawnPlacements);

        NeoForge.EVENT_BUS.register(WorldRules.class);
        NeoForge.EVENT_BUS.register(MusicSites.class);
        NeoForge.EVENT_BUS.register(Fixtures.class);
        NeoForge.EVENT_BUS.register(ZombieDrops.class);
        NeoForge.EVENT_BUS.register(NoiseEvents.class);
        NeoForge.EVENT_BUS.register(Disguise.class);
        NeoForge.EVENT_BUS.register(StenchEvents.class);
        NeoForge.EVENT_BUS.register(RaidManager.class);
        NeoForge.EVENT_BUS.register(InfectionEvents.class);
        NeoForge.EVENT_BUS.register(BroodEggs.class);
        NeoForge.EVENT_BUS.register(InfectionZones.class);
        NeoForge.EVENT_BUS.register(ZombieSpawner.class);
        NeoForge.EVENT_BUS.addListener(Aircraft::onMount);
        NeoForge.EVENT_BUS.register(SeaLife.class);
        NeoForge.EVENT_BUS.register(OutfitPerks.class);
        NeoForge.EVENT_BUS.register(SmokeEvents.class);
        NeoForge.EVENT_BUS.register(ZombieOutfits.class);
        NeoForge.EVENT_BUS.register(StructureGarrison.class);
        NeoForge.EVENT_BUS.register(RadiationEvents.class);
        NeoForge.EVENT_BUS.register(AccessoryEvents.class);
        NeoForge.EVENT_BUS.register(BloodTrail.class);
        NeoForge.EVENT_BUS.register(LightLure.class);
        NeoForge.EVENT_BUS.register(DayEscalation.class);
        NeoForge.EVENT_BUS.register(Threat.class);
        NeoForge.EVENT_BUS.register(Stealth.class);
        NeoForge.EVENT_BUS.register(RescueEvents.class);
        NeoForge.EVENT_BUS.register(StoryEvents.class);
        NeoForge.EVENT_BUS.register(StoryChallenges.class);
        NeoForge.EVENT_BUS.register(PlayerVoices.class);
        NeoForge.EVENT_BUS.register(Later.class);
        NeoForge.EVENT_BUS.addListener(BanditChatter::forget);
        NeoForge.EVENT_BUS.register(MilitaryEvents.class);
        NeoForge.EVENT_BUS.register(AnimalPopulation.class);
        NeoForge.EVENT_BUS.register(ZoneLaw.class);
        NeoForge.EVENT_BUS.register(Genders.class);
        NeoForge.EVENT_BUS.register(Populations.class);
        NeoForge.EVENT_BUS.addListener(ProfessorZone::prepare);
        NeoForge.EVENT_BUS.addListener(Guarantees::prepare);
        NeoForge.EVENT_BUS.addListener(CityPlans::attach);
        NeoForge.EVENT_BUS.addListener(CityPlans::detach);
        NeoForge.EVENT_BUS.register(SkillEffects.class);
        NeoForge.EVENT_BUS.register(Capstones.class);
        NeoForge.EVENT_BUS.register(ProfileEffects.class);
        if (ModList.get().isLoaded("sophisticatedbackpacks")) {
            BackpackCompat.register();
        }
        if (ModList.get().isLoaded("playerrevive")) {
            ReviveCompat.register();
        }
        if (ModList.get().isLoaded("tacz")) {
            GunNoise.register();
            SkillGuns.register();
        }
    }

    public static ResourceLocation id(String path) {
        return ResourceLocation.fromNamespaceAndPath(MOD_ID, path);
    }
}
