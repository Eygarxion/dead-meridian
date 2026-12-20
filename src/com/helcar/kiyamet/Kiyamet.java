package com.helcar.kiyamet;

import com.helcar.kiyamet.compat.QuestBook;
import com.helcar.kiyamet.registry.SiteSetup;
import com.helcar.kiyamet.client.menu.MenuConfig;
import com.helcar.kiyamet.compat.BackpackCompat;
import com.helcar.kiyamet.compat.ReviveCompat;
import com.helcar.kiyamet.compat.GunNoise;
import com.helcar.kiyamet.entity.Aircraft;
import com.helcar.kiyamet.fuel.Fuel;
import com.helcar.kiyamet.network.ModNetwork;
import com.helcar.kiyamet.registry.ModArmor;
import com.helcar.kiyamet.registry.ModAttachments;
import com.helcar.kiyamet.registry.ModAttributes;
import com.helcar.kiyamet.registry.ModBlockEntities;
import com.helcar.kiyamet.registry.ModBlocks;
import com.helcar.kiyamet.registry.ModEffects;
import com.helcar.kiyamet.registry.ModEntities;
import com.helcar.kiyamet.registry.ModItems;
import com.helcar.kiyamet.registry.ModMenus;
import com.helcar.kiyamet.registry.ModRecipes;
import com.helcar.kiyamet.registry.ModSounds;
import com.helcar.kiyamet.registry.ModStructures;
import com.helcar.kiyamet.registry.ModWeapons;
import com.helcar.kiyamet.skill.Capstones;
import com.helcar.kiyamet.skill.ExtraLoot;
import com.helcar.kiyamet.skill.LootConfig;
import com.helcar.kiyamet.skill.ScarceLoot;
import com.helcar.kiyamet.skill.SkillEffects;
import com.helcar.kiyamet.skill.SkillGuns;
import com.helcar.kiyamet.story.ProfessorZone;
import com.helcar.kiyamet.story.StoryChallenges;
import com.helcar.kiyamet.story.StoryEvents;
import com.helcar.kiyamet.world.AccessoryEvents;
import com.helcar.kiyamet.world.AnimalPopulation;
import com.helcar.kiyamet.world.BloodTrail;
import com.helcar.kiyamet.world.BroodEggs;
import com.helcar.kiyamet.world.ConfigCheck;
import com.helcar.kiyamet.world.DayEscalation;
import com.helcar.kiyamet.world.Fixtures;
import com.helcar.kiyamet.world.GameProfile;
import com.helcar.kiyamet.world.Genders;
import com.helcar.kiyamet.world.InfectionEvents;
import com.helcar.kiyamet.world.InfectionZones;
import com.helcar.kiyamet.world.LightLure;
import com.helcar.kiyamet.world.MilitaryEvents;
import com.helcar.kiyamet.world.MusicSites;
import com.helcar.kiyamet.world.NoiseConfig;
import com.helcar.kiyamet.world.NoiseEvents;
import com.helcar.kiyamet.world.OutfitPerks;
import com.helcar.kiyamet.world.PlayerVoices;
import com.helcar.kiyamet.world.ProfileEffects;
import com.helcar.kiyamet.world.ProgressionConfig;
import com.helcar.kiyamet.world.RadiationEvents;
import com.helcar.kiyamet.world.RaidManager;
import com.helcar.kiyamet.world.RescueEvents;
import com.helcar.kiyamet.world.SeaLife;
import com.helcar.kiyamet.world.SmokeEvents;
import com.helcar.kiyamet.world.StatusConfig;
import com.helcar.kiyamet.world.Stealth;
import com.helcar.kiyamet.world.StenchEvents;
import com.helcar.kiyamet.world.StructureGarrison;
import com.helcar.kiyamet.world.Threat;
import com.helcar.kiyamet.world.WorldRules;
import com.helcar.kiyamet.world.ZombieDrops;
import com.helcar.kiyamet.world.ZombieOutfits;
import com.helcar.kiyamet.world.ZombieSpawner;
import com.helcar.kiyamet.world.ZoneLaw;
import com.helcar.kiyamet.world.city.CityPlans;
import com.helcar.kiyamet.world.population.PopulationConfig;
import com.helcar.kiyamet.world.population.Populations;
import com.helcar.kiyamet.world.raid.RaidConfig;
import com.helcar.kiyamet.world.structure.Crew;
import com.helcar.kiyamet.world.structure.Guarantees;
import com.helcar.kiyamet.world.structure.StructureConfig;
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


@Mod(Kiyamet.MOD_ID)
public final class Kiyamet {
    public static final String MOD_ID = "deadmeridian";

    public Kiyamet(IEventBus modBus, ModContainer container) {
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
