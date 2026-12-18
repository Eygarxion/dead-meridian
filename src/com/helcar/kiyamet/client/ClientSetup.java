package com.helcar.kiyamet.client;

import com.helcar.kiyamet.Kiyamet;
import com.helcar.kiyamet.block.MonitorBlock;
import com.helcar.kiyamet.client.model.AbominationModel;
import com.helcar.kiyamet.client.model.AircraftModel;
import com.helcar.kiyamet.client.model.BanditModel;
import com.helcar.kiyamet.client.model.BlindModel;
import com.helcar.kiyamet.client.model.BroodMotherModel;
import com.helcar.kiyamet.client.model.BulwarkModel;
import com.helcar.kiyamet.client.model.CrawlerModel;
import com.helcar.kiyamet.client.model.DrifterModel;
import com.helcar.kiyamet.client.model.MeltdownModel;
import com.helcar.kiyamet.client.model.MotorcycleModel;
import com.helcar.kiyamet.client.model.ProwlerModel;
import com.helcar.kiyamet.client.model.RunawayModel;
import com.helcar.kiyamet.client.model.RunnerModel;
import com.helcar.kiyamet.client.model.ScreamerModel;
import com.helcar.kiyamet.client.model.SnareModel;
import com.helcar.kiyamet.client.model.SpitterModel;
import com.helcar.kiyamet.client.model.SubjectZeroModel;
import com.helcar.kiyamet.client.model.SurvivorModel;
import com.helcar.kiyamet.client.model.SwollenModel;
import com.helcar.kiyamet.client.model.armor.OutfitModels;
import com.helcar.kiyamet.client.render.AbominationRenderer;
import com.helcar.kiyamet.client.render.AircraftRenderer;
import com.helcar.kiyamet.client.render.BanditRenderer;
import com.helcar.kiyamet.client.render.BulwarkRenderer;
import com.helcar.kiyamet.client.render.HurledBlockRenderer;
import com.helcar.kiyamet.client.render.MotorcycleRenderer;
import com.helcar.kiyamet.client.render.ProfessorRenderer;
import com.helcar.kiyamet.client.render.SmokeGrenadeRenderer;
import com.helcar.kiyamet.client.render.SnareRenderer;
import com.helcar.kiyamet.client.render.SoldierRenderer;
import com.helcar.kiyamet.client.render.SurvivorRenderer;
import com.helcar.kiyamet.client.render.SwollenRenderer;
import com.helcar.kiyamet.client.render.ThrowableRenderer;
import com.helcar.kiyamet.client.render.TurnedRenderer;
import com.helcar.kiyamet.client.render.TurretRenderer;
import com.helcar.kiyamet.client.render.WallWritingRenderer;
import com.helcar.kiyamet.client.render.WheelchairRenderer;
import com.helcar.kiyamet.client.render.ZombieTypeRenderer;
import com.helcar.kiyamet.entity.Aircraft;
import com.helcar.kiyamet.entity.Motorcycle;
import com.helcar.kiyamet.item.OutfitArmorItem;
import com.helcar.kiyamet.registry.ModArmor;
import com.helcar.kiyamet.registry.ModBlockEntities;
import com.helcar.kiyamet.registry.ModEntities;
import com.helcar.kiyamet.registry.ModMenus;
import net.minecraft.client.model.HumanoidModel;
import net.minecraft.client.renderer.entity.NoopRenderer;
import net.minecraft.client.renderer.entity.player.PlayerRenderer;
import net.minecraft.client.resources.PlayerSkin;
import net.minecraft.world.entity.EquipmentSlot;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.item.ItemStack;
import net.neoforged.api.distmarker.Dist;
import net.neoforged.bus.api.SubscribeEvent;
import net.neoforged.fml.common.EventBusSubscriber;
import net.neoforged.neoforge.client.event.EntityRenderersEvent;
import net.neoforged.neoforge.client.event.ModelEvent;
import net.neoforged.neoforge.client.event.RegisterGuiLayersEvent;
import net.neoforged.neoforge.client.event.RegisterKeyMappingsEvent;
import net.neoforged.neoforge.client.event.RegisterMenuScreensEvent;
import net.neoforged.neoforge.client.extensions.common.IClientItemExtensions;
import net.neoforged.neoforge.client.extensions.common.RegisterClientExtensionsEvent;
import net.neoforged.neoforge.client.gui.VanillaGuiLayers;


@EventBusSubscriber(modid = Kiyamet.MOD_ID, bus = EventBusSubscriber.Bus.MOD, value = Dist.CLIENT)
public final class ClientSetup {
    private ClientSetup() {
    }

    @SubscribeEvent
    public static void registerLayers(EntityRenderersEvent.RegisterLayerDefinitions event) {
        event.registerLayerDefinition(SwollenModel.LAYER, SwollenModel::createBodyLayer);
        event.registerLayerDefinition(ProwlerModel.LAYER, ProwlerModel::createBodyLayer);
        event.registerLayerDefinition(ScreamerModel.LAYER, ScreamerModel::createBodyLayer);
        event.registerLayerDefinition(SpitterModel.LAYER, SpitterModel::createBodyLayer);
        event.registerLayerDefinition(SnareModel.LAYER, SnareModel::createBodyLayer);
        event.registerLayerDefinition(AircraftModel.GYROCOPTER, AircraftModel::gyrocopter);
        event.registerLayerDefinition(AircraftModel.HUEY, AircraftModel::huey);
        event.registerLayerDefinition(MotorcycleModel.LAYER, MotorcycleModel::create);
        event.registerLayerDefinition(DrifterModel.LAYER, DrifterModel::createBodyLayer);
        event.registerLayerDefinition(RunawayModel.LAYER, RunawayModel::createBodyLayer);
        event.registerLayerDefinition(BroodMotherModel.LAYER, BroodMotherModel::createBodyLayer);
        event.registerLayerDefinition(SubjectZeroModel.LAYER, SubjectZeroModel::createBodyLayer);
        event.registerLayerDefinition(MeltdownModel.LAYER, MeltdownModel::createBodyLayer);
        event.registerLayerDefinition(AbominationModel.LAYER, AbominationModel::createBodyLayer);
        event.registerLayerDefinition(BulwarkModel.LAYER, BulwarkModel::createBodyLayer);
        event.registerLayerDefinition(BanditModel.LAYER, BanditModel::createBodyLayer);
        event.registerLayerDefinition(SurvivorModel.LAYER, SurvivorModel::createBodyLayer);
        event.registerLayerDefinition(SurvivorModel.MALE_LAYER, SurvivorModel::createMaleLayer);
        event.registerLayerDefinition(RunnerModel.LAYER, RunnerModel::createBodyLayer);
        event.registerLayerDefinition(BlindModel.LAYER, BlindModel::createBodyLayer);
        event.registerLayerDefinition(CrawlerModel.LAYER, CrawlerModel::createBodyLayer);
        OutfitModels.registerLayers(event);
    }

    @SubscribeEvent
    public static void rebakeLayers(EntityRenderersEvent.AddLayers event) {
        OutfitModels.clearCache();
    }

    @SubscribeEvent
    public static void registerClientExtensions(RegisterClientExtensionsEvent event) {
        for (var piece : ModArmor.PIECES) {
            event.registerItem(new IClientItemExtensions() {
                @Override
                public HumanoidModel<?> getHumanoidArmorModel(LivingEntity entity, ItemStack stack, EquipmentSlot slot, HumanoidModel<?> original) {
                    return OutfitModels.get(((OutfitArmorItem) stack.getItem()).outfit(), slot, original);
                }
            }, piece.get());
        }
    }

    @SubscribeEvent
    public static void registerRenderers(EntityRenderersEvent.RegisterRenderers event) {
        event.registerBlockEntityRenderer(ModBlockEntities.WALL_WRITING.get(), WallWritingRenderer::new);
        event.registerBlockEntityRenderer(ModBlockEntities.TURRET.get(), TurretRenderer::new);
        event.registerEntityRenderer(ModEntities.SWOLLEN.get(), SwollenRenderer::new);
        event.registerEntityRenderer(ModEntities.ABOMINATION.get(), AbominationRenderer::new);
        event.registerEntityRenderer(ModEntities.BULWARK.get(), BulwarkRenderer::new);
        event.registerEntityRenderer(ModEntities.BANDIT.get(), BanditRenderer::new);
        event.registerEntityRenderer(ModEntities.SURVIVOR.get(), SurvivorRenderer::new);
        event.registerEntityRenderer(ModEntities.WHEELCHAIR.get(), WheelchairRenderer::new);
        event.registerEntityRenderer(ModEntities.SOLDIER.get(), SoldierRenderer::new);
        event.registerEntityRenderer(ModEntities.PROFESSOR.get(), ProfessorRenderer::new);
        event.registerEntityRenderer(ModEntities.PROWLER.get(), context ->
                new ZombieTypeRenderer<>(context, new ProwlerModel(context.bakeLayer(ProwlerModel.LAYER)), 0.5F, "prowler", 1.0F));
        event.registerEntityRenderer(ModEntities.SCREAMER.get(), context ->
                new ZombieTypeRenderer<>(context, new ScreamerModel(context.bakeLayer(ScreamerModel.LAYER)), 0.35F, "screamer", 0.72F));
        event.registerEntityRenderer(ModEntities.RUNNER.get(), context ->
                new ZombieTypeRenderer<>(context, new RunnerModel(context.bakeLayer(RunnerModel.LAYER)), 0.5F, "runner", 0.95F));
        event.registerEntityRenderer(ModEntities.BLIND.get(), context ->
                new ZombieTypeRenderer<>(context, new BlindModel(context.bakeLayer(BlindModel.LAYER)), 0.5F, "blind", 0.95F));
        event.registerEntityRenderer(ModEntities.CRAWLER.get(), context ->
                new ZombieTypeRenderer<>(context, new CrawlerModel(context.bakeLayer(CrawlerModel.LAYER)), 0.5F, "crawler", 1.0F));
        event.registerEntityRenderer(ModEntities.SPITTER.get(), context ->
                new ZombieTypeRenderer<>(context, new SpitterModel(context.bakeLayer(SpitterModel.LAYER)), 0.5F, "spitter", 1.0F));
        event.registerEntityRenderer(ModEntities.ACID_SPIT.get(), NoopRenderer::new);
        event.registerEntityRenderer(ModEntities.SNARE.get(), SnareRenderer::new);
        event.registerEntityRenderer(ModEntities.SNARE_GLOB.get(), NoopRenderer::new);
        event.registerEntityRenderer(ModEntities.DRIFTER.get(), context ->
                new ZombieTypeRenderer<>(context, new DrifterModel(context.bakeLayer(DrifterModel.LAYER)), 0.95F, "drifter", 1.4F));
        event.registerEntityRenderer(ModEntities.RUNAWAY.get(), context ->
                new ZombieTypeRenderer<>(context, new RunawayModel(context.bakeLayer(RunawayModel.LAYER)), 1.0F, "runaway", 1.5F));
        event.registerEntityRenderer(ModEntities.BROOD_MOTHER.get(), context ->
                new ZombieTypeRenderer<>(context, new BroodMotherModel(context.bakeLayer(BroodMotherModel.LAYER)), 2.0F, "brood_mother", 2.0F));
        event.registerEntityRenderer(ModEntities.SUBJECT_ZERO.get(), context ->
                new ZombieTypeRenderer<>(context, new SubjectZeroModel(context.bakeLayer(SubjectZeroModel.LAYER)), 0.9F, "subject_zero", 1.6F));
        event.registerEntityRenderer(ModEntities.MELTDOWN.get(), context ->
                new ZombieTypeRenderer<>(context, new MeltdownModel(context.bakeLayer(MeltdownModel.LAYER)), 1.4F, "meltdown", 1.25F));
        event.registerEntityRenderer(ModEntities.RAD_SLUDGE.get(), NoopRenderer::new);
        event.registerEntityRenderer(ModEntities.TURNED.get(), TurnedRenderer::new);
        event.registerEntityRenderer(ModEntities.HURLED_BLOCK.get(), HurledBlockRenderer::new);
        event.registerEntityRenderer(ModEntities.SEAT.get(), NoopRenderer::new);
        event.registerEntityRenderer(ModEntities.MOLOTOV.get(), ThrowableRenderer::new);
        event.registerEntityRenderer(ModEntities.PIPE_BOMB.get(), ThrowableRenderer::new);
        event.registerEntityRenderer(ModEntities.GRENADE.get(), ThrowableRenderer::new);
        event.registerEntityRenderer(ModEntities.SMOKE_GRENADE.get(), SmokeGrenadeRenderer::new);
        event.registerEntityRenderer(ModEntities.GYROCOPTER.get(), context -> new AircraftRenderer(context, AircraftModel.GYROCOPTER, "gyrocopter"));
        event.registerEntityRenderer(ModEntities.HUEY.get(), context -> new AircraftRenderer(context, AircraftModel.HUEY, "huey"));
        Aircraft.controls = AircraftControls::read;
        Aircraft.sound = AircraftSound::track;
        event.registerEntityRenderer(ModEntities.MOTORCYCLE.get(), MotorcycleRenderer::new);
        Motorcycle.sound = MotorcycleSound::track;
    }

    @SubscribeEvent
    public static void registerGuiLayers(RegisterGuiLayersEvent event) {
        event.registerBelow(VanillaGuiLayers.HOTBAR, Kiyamet.id("infection_veins"), new InfectionOverlay());
        event.registerBelow(VanillaGuiLayers.CAMERA_OVERLAYS, Kiyamet.id("smoke"), new SmokeView());
        event.registerBelow(VanillaGuiLayers.CAMERA_OVERLAYS, Kiyamet.id("night_vision"), new NightVisionView());
        event.registerAbove(VanillaGuiLayers.CAMERA_OVERLAYS, Kiyamet.id("goggles_fade"), GogglesAnimation::renderFade);
        event.registerAbove(VanillaGuiLayers.HOTBAR, Kiyamet.id("radiation_meter"), new RadiationMeter());
        event.registerAbove(VanillaGuiLayers.HOTBAR, Kiyamet.id("motion_scanner"), new MotionScanner());
        event.registerBelow(VanillaGuiLayers.CROSSHAIR, Kiyamet.id("rescue_marker"), new RescueHud());
        event.registerAboveAll(CameraView.LAYER, new CameraView());
        MonitorBlock.viewer = CameraView::start;
    }

    @SubscribeEvent
    public static void registerScreens(RegisterMenuScreensEvent event) {
        event.register(ModMenus.ACCESSORIES.get(), AccessoryScreen::new);
        event.register(ModMenus.WORKBENCH.get(), WorkbenchScreen::new);
        event.register(ModMenus.GENERATOR.get(), GeneratorScreen::new);
    }

    @SubscribeEvent
    public static void registerKeys(RegisterKeyMappingsEvent event) {
        event.register(AccessoryControls.OPEN);
        event.register(AccessoryControls.GOGGLES);
    }

    @SubscribeEvent
    public static void registerModels(ModelEvent.RegisterAdditional event) {
        event.register(AccessoryLayer.GOGGLES_UP);
        event.register(AccessoryLayer.GOGGLES_DOWN);
        event.register(AccessoryLayer.GEIGER);
        event.register(AccessoryLayer.SENSOR);
        event.register(AccessoryLayer.RADIO);
        event.register(AccessoryLayer.GUARD);
        event.register(TurretRenderer.HMG);
        event.register(TurretRenderer.AA);
    }

    @SubscribeEvent
    public static void addLayers(EntityRenderersEvent.AddLayers event) {
        for (PlayerSkin.Model skin : event.getSkins()) {
            if (event.getSkin(skin) instanceof PlayerRenderer renderer) {
                renderer.addLayer(new AccessoryLayer(renderer));
            }
        }
    }
}
