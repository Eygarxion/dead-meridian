package com.eygarxion.deadmeridian.compat;

import dev.kosmx.playerAnim.api.firstPerson.FirstPersonMode;
import net.minecraft.client.Minecraft;
import net.minecraft.world.entity.Entity;
import net.neoforged.fml.ModList;

public final class SwingView {
    private static final boolean LOADED = ModList.get().isLoaded("playeranimator");

    private SwingView() {
    }

    public static boolean drawing(Entity entity) {
        return LOADED && entity == Minecraft.getInstance().player && Pass.on();
    }

    public static void mark(boolean on) {
        if (LOADED) {
            Pass.set(on);
        }
    }

    private static final class Pass {
        private static boolean on() {
            return FirstPersonMode.isFirstPersonPass();
        }

        private static void set(boolean on) {
            FirstPersonMode.setFirstPersonPass(on);
        }
    }
}
