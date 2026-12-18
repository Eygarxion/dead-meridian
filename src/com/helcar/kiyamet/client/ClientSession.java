package com.helcar.kiyamet.client;

import com.helcar.kiyamet.Kiyamet;
import net.neoforged.api.distmarker.Dist;
import net.neoforged.bus.api.SubscribeEvent;
import net.neoforged.fml.common.EventBusSubscriber;
import net.neoforged.neoforge.client.event.ClientPlayerNetworkEvent;


@EventBusSubscriber(modid = Kiyamet.MOD_ID, value = Dist.CLIENT)
public final class ClientSession {
    private ClientSession() {
    }

    @SubscribeEvent
    public static void onLogout(ClientPlayerNetworkEvent.LoggingOut event) {
        RescueHud.clear();
    }
}
