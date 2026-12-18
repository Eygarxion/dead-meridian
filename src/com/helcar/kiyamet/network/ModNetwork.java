package com.helcar.kiyamet.network;

import com.helcar.kiyamet.client.AccessoryClient;
import com.helcar.kiyamet.client.BanditVoices;
import com.helcar.kiyamet.client.GenderScreen;
import com.helcar.kiyamet.client.KitScreen;
import com.helcar.kiyamet.client.MusicEvents;
import com.helcar.kiyamet.client.ProfessorScreen;
import com.helcar.kiyamet.client.RadiationMeter;
import com.helcar.kiyamet.client.RaidClient;
import com.helcar.kiyamet.client.RescueHud;
import com.helcar.kiyamet.client.SurvivorScreen;
import com.helcar.kiyamet.client.Voices;
import net.neoforged.neoforge.network.event.RegisterPayloadHandlersEvent;
import net.neoforged.neoforge.network.registration.PayloadRegistrar;


public final class ModNetwork {
    private ModNetwork() {
    }

    public static void register(RegisterPayloadHandlersEvent event) {
        PayloadRegistrar registrar = event.registrar("1");
        registrar.playToServer(OpenAccessories.TYPE, OpenAccessories.STREAM_CODEC, OpenAccessories::handle);
        registrar.playToServer(ToggleGoggles.TYPE, ToggleGoggles.STREAM_CODEC, ToggleGoggles::handle);
        registrar.playToClient(AccessorySync.TYPE, AccessorySync.STREAM_CODEC, (payload, context) -> AccessoryClient.apply(payload));
        registrar.playToClient(SiteMusic.TYPE, SiteMusic.STREAM_CODEC, (payload, context) -> MusicEvents.accept(payload));
        registrar.playToClient(BanditSpeech.TYPE, BanditSpeech.STREAM_CODEC, (payload, context) -> BanditVoices.play(payload));
        registrar.playToServer(SurvivorCommand.TYPE, SurvivorCommand.STREAM_CODEC, SurvivorCommand::handle);
        registrar.playToClient(SurvivorSpeech.TYPE, SurvivorSpeech.STREAM_CODEC, (payload, context) -> Voices.survivor(payload));
        registrar.playToClient(PlayerSpeech.TYPE, PlayerSpeech.STREAM_CODEC, (payload, context) -> Voices.player(payload));
        registrar.playToClient(SurvivorView.TYPE, SurvivorView.STREAM_CODEC, (payload, context) -> SurvivorScreen.show(payload));
        registrar.playToClient(RescueMarker.TYPE, RescueMarker.STREAM_CODEC, (payload, context) -> RescueHud.accept(payload));
        registrar.playToClient(RaidSignal.TYPE, RaidSignal.STREAM_CODEC, (payload, context) -> RaidClient.accept(payload));
        registrar.playToClient(GenderPrompt.TYPE, GenderPrompt.STREAM_CODEC, (payload, context) -> GenderScreen.show(payload));
        registrar.playToServer(TurretFire.TYPE, TurretFire.STREAM_CODEC, TurretFire::handle);
        registrar.playToServer(MotorcycleWheelie.TYPE, MotorcycleWheelie.STREAM_CODEC, MotorcycleWheelie::handle);
        registrar.playToClient(TurretTracer.TYPE, TurretTracer.STREAM_CODEC, TurretTracer::handle);
        registrar.playToClient(KitPrompt.TYPE, KitPrompt.STREAM_CODEC, (payload, context) -> KitScreen.show());
        registrar.playToServer(KitChoice.TYPE, KitChoice.STREAM_CODEC, KitChoice::handle);
        registrar.playToServer(GenderChoice.TYPE, GenderChoice.STREAM_CODEC, GenderChoice::handle);
        registrar.playToServer(ProfessorCommand.TYPE, ProfessorCommand.STREAM_CODEC, ProfessorCommand::handle);
        registrar.playToClient(ProfessorView.TYPE, ProfessorView.STREAM_CODEC, (payload, context) -> ProfessorScreen.show(payload));
        registrar.playToClient(ProfessorSpeech.TYPE, ProfessorSpeech.STREAM_CODEC, (payload, context) -> ProfessorScreen.speak(payload));
        registrar.playToClient(RadiationReading.TYPE, RadiationReading.STREAM_CODEC, (payload, context) -> RadiationMeter.accept(payload));
    }
}
