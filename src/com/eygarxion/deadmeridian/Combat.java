package com.eygarxion.deadmeridian;

import com.eygarxion.deadmeridian.attach.AttachRegistry;
import com.eygarxion.deadmeridian.attach.AttachMenu;
import com.eygarxion.deadmeridian.attach.AttachmentEffects;
import com.eygarxion.deadmeridian.client.FinisherClient;
import com.eygarxion.deadmeridian.client.LeanClient;
import com.eygarxion.deadmeridian.client.ParkourAnimations;
import com.eygarxion.deadmeridian.client.feel.FeelConfig;
import com.eygarxion.deadmeridian.compat.TaczLock;
import com.eygarxion.deadmeridian.finisher.FinisherServer;
import com.eygarxion.deadmeridian.network.FinisherCharge;
import com.eygarxion.deadmeridian.network.FinisherRequest;
import com.eygarxion.deadmeridian.network.FinisherStart;
import com.eygarxion.deadmeridian.network.LeanInput;
import com.eygarxion.deadmeridian.network.LeanSync;
import com.eygarxion.deadmeridian.network.ParkourAction;
import com.eygarxion.deadmeridian.network.ParkourAnim;
import com.eygarxion.deadmeridian.parkour.Lean;
import com.eygarxion.deadmeridian.parkour.ParkourServer;
import com.eygarxion.deadmeridian.crafting.WorkbenchExtension;
import net.minecraft.network.chat.Component;
import net.minecraft.world.SimpleMenuProvider;
import net.minecraft.world.entity.ai.attributes.Attributes;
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
    public static final String MOD_ID = DeadMeridian.MOD_ID;

    private Combat() {
    }

    public static void init(IEventBus modBus, ModContainer container) {
        if (FMLEnvironment.dist == Dist.CLIENT) {
            container.registerConfig(ModConfig.Type.CLIENT, FeelConfig.SPEC, "deadmeridian-effects-client.toml");
        }
        modBus.addListener(Combat::network);
        Attributes.ATTACK_DAMAGE.value().setSyncable(true);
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
        PayloadRegistrar registrar = event.registrar("2");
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
