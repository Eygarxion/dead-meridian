package com.helcar.deadmeridian.arsenal.compat;

import com.helcar.deadmeridian.arsenal.parkour.ParkourLock;
import com.helcar.kiyamet.compat.Downed;
import com.tacz.guns.api.event.common.GunFireEvent;
import com.tacz.guns.api.event.common.GunMeleeEvent;
import com.tacz.guns.api.event.common.GunReloadEvent;
import com.tacz.guns.api.event.common.GunShootEvent;
import net.neoforged.neoforge.common.NeoForge;


public final class TaczLock {
    private TaczLock() {
    }

    public static void register() {
        NeoForge.EVENT_BUS.addListener(GunShootEvent.class, event -> {
            if (ParkourLock.locked(event.getShooter()) || Downed.is(event.getShooter())) {
                event.setCanceled(true);
            }
        });
        NeoForge.EVENT_BUS.addListener(GunFireEvent.class, event -> {
            if (ParkourLock.locked(event.getShooter()) || Downed.is(event.getShooter())) {
                event.setCanceled(true);
            }
        });
        NeoForge.EVENT_BUS.addListener(GunMeleeEvent.class, event -> {
            if (ParkourLock.locked(event.getShooter()) || Downed.is(event.getShooter())) {
                event.setCanceled(true);
            }
        });
        NeoForge.EVENT_BUS.addListener(GunReloadEvent.class, event -> {
            if (ParkourLock.locked(event.getEntity())) {
                event.setCanceled(true);
            }
        });
    }
}
