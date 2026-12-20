package com.helcar.kiyamet;

import com.helcar.kiyamet.attach.AttachRegistry;
import com.helcar.kiyamet.attach.AttachMenu;
import com.helcar.kiyamet.attach.AttachmentEffects;
import com.helcar.kiyamet.client.FinisherClient;
import com.helcar.kiyamet.client.LeanClient;
import com.helcar.kiyamet.client.ParkourAnimations;
import com.helcar.kiyamet.client.feel.FeelConfig;
import com.helcar.kiyamet.compat.TaczLock;
import com.helcar.kiyamet.finisher.FinisherServer;
import com.helcar.kiyamet.network.FinisherCharge;
import com.helcar.kiyamet.network.FinisherRequest;
import com.helcar.kiyamet.network.FinisherStart;
import com.helcar.kiyamet.network.LeanInput;
import com.helcar.kiyamet.network.LeanSync;
import com.helcar.kiyamet.network.ParkourAction;
import com.helcar.kiyamet.network.ParkourAnim;
import com.helcar.kiyamet.parkour.Lean;
import com.helcar.kiyamet.parkour.ParkourServer;
import com.helcar.kiyamet.crafting.WorkbenchExtension;
import net.minecraft.network.chat.Component;
import net.minecraft.world.SimpleMenuProvider;
import net.minecraft.world.inventory.ContainerLevelAccess;
import net.neoforged.api.distmarker.Dist;
import net.neoforged.bus.api.IEventBus;
import net.neoforged.fml.ModContainer;
import net.neoforged.fml.ModList;
import net.neoforged.fml.config.ModConfig;
import net.neoforged.fml.loading.FMLEnvironment;
import net.neoforged.neoforge.common.NeoForge;
import net.neoforged.neoforge.network.event.RegisterPayloadHandlersEvent;
import net.neoforged.neoforge.network.registration.PayloadRegistrar;


public final class Combat {
    public static final String MOD_ID = Kiyamet.MOD_ID;

    private Combat() {
    }

    public static void init(IEventBus modBus, ModContainer container) {
        if (FMLEnvironment.dist == Dist.CLIENT) {
            container.registerConfig(ModConfig.Type.CLIENT, FeelConfig.SPEC, "deadmeridian-effects-client.toml");
        }
        modBus.addListener(Combat::network);
        AttachRegistry.register(modBus);
        NeoForge.EVENT_BUS.register(ParkourServer.class);
        NeoForge.EVENT_BUS.register(Lean.class);
        NeoForge.EVENT_BUS.register(FinisherServer.class);
        NeoForge.EVENT_BUS.register(AttachmentEffects.class);
        WorkbenchExtension.attachments((player, pos) -> player.openMenu(new SimpleMenuProvider(
                (id, inventory, user) -> new AttachMenu(id, inventory,
                        ContainerLevelAccess.create(player.level(), pos)),
                Component.translatable("gui.deadmeridian.attach"))));
        if (ModList.get().isLoaded("tacz")) {
            TaczLock.register();
        }
    }

    private static void network(RegisterPayloadHandlersEvent event) {
        PayloadRegistrar registrar = event.registrar("1");
        registrar.playToServer(ParkourAction.TYPE, ParkourAction.STREAM_CODEC, ParkourAction::handle);
        registrar.playToServer(LeanInput.TYPE, LeanInput.STREAM_CODEC, LeanInput::handle);
        registrar.playToClient(LeanSync.TYPE, LeanSync.STREAM_CODEC,
                (payload, context) -> context.enqueueWork(() -> LeanClient.remote(payload)));
        registrar.playToServer(FinisherRequest.TYPE, FinisherRequest.STREAM_CODEC,
                FinisherRequest::handle);
        registrar.playToClient(FinisherStart.TYPE, FinisherStart.STREAM_CODEC,
                (payload, context) -> context.enqueueWork(() -> FinisherClient.start(payload)));
        registrar.playToClient(FinisherCharge.TYPE, FinisherCharge.STREAM_CODEC,
                (payload, context) -> context.enqueueWork(() -> FinisherClient.charge(payload.need())));
        registrar.playToClient(ParkourAnim.TYPE, ParkourAnim.STREAM_CODEC,
                (payload, context) -> context.enqueueWork(() -> ParkourAnimations.remote(payload)));
    }
}
