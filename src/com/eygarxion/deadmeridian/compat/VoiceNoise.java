package com.eygarxion.deadmeridian.compat;

import com.eygarxion.deadmeridian.DeadMeridian;
import com.eygarxion.deadmeridian.world.GameProfile;
import com.eygarxion.deadmeridian.world.Noise;
import com.eygarxion.deadmeridian.world.NoiseConfig;
import com.eygarxion.deadmeridian.world.NoiseKind;
import de.maxhenkel.voicechat.api.ForgeVoicechatPlugin;
import de.maxhenkel.voicechat.api.VoicechatConnection;
import de.maxhenkel.voicechat.api.VoicechatPlugin;
import de.maxhenkel.voicechat.api.events.EventRegistration;
import de.maxhenkel.voicechat.api.events.MicrophonePacketEvent;
import net.minecraft.server.level.ServerPlayer;

import java.util.Map;
import java.util.UUID;
import java.util.concurrent.ConcurrentHashMap;

@ForgeVoicechatPlugin
public class VoiceNoise implements VoicechatPlugin {
    private static final long INTERVAL_MS = 500L;

    private final Map<UUID, Long> lastHeard = new ConcurrentHashMap<>();

    @Override
    public String getPluginId() {
        return DeadMeridian.MOD_ID;
    }

    @Override
    public void registerEvents(EventRegistration registration) {
        registration.registerEvent(MicrophonePacketEvent.class, this::onMicrophone);
    }

    private void onMicrophone(MicrophonePacketEvent event) {
        if (!GameProfile.on(GameProfile.VOICE_CHAT)) {
            return;
        }
        VoicechatConnection sender = event.getSenderConnection();
        if (sender == null || !(sender.getPlayer().getPlayer() instanceof ServerPlayer player)) {
            return;
        }
        long now = System.currentTimeMillis();
        Long last = lastHeard.get(player.getUUID());
        if (last != null && now - last < INTERVAL_MS) {
            return;
        }
        lastHeard.put(player.getUUID(), now);
        boolean whisper = event.getPacket().isWhispering();
        double radius = whisper ? NoiseConfig.WHISPER.get() : NoiseConfig.VOICE.get();
        player.server.execute(() -> {
            if (player.isAlive() && !player.isSpectator()) {
                Noise.emit(player.serverLevel(), player.position(), radius, player, whisper ? NoiseKind.WHISPER : NoiseKind.VOICE);
            }
        });
    }
}
