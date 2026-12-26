package com.eygarxion.deadmeridian.client;

import com.mojang.logging.LogUtils;
import net.minecraft.world.entity.Entity;
import net.neoforged.fml.ModList;

import java.util.function.Function;

final class PackModels {
    private static final String API = "traben.entity_model_features.EMFAnimationApi";
    private static boolean asked;

    private PackModels() {
    }

    static void rest() {
        if (asked) {
            return;
        }
        asked = true;
        if (!ModList.get().isLoaded("entity_model_features")) {
            return;
        }
        Function<Object, Boolean> playing = mob -> mob instanceof Entity entity && FinisherStage.casts(entity);
        try {
            Class.forName(API).getMethod("registerPauseCondition", Function.class).invoke(null, playing);
        } catch (ReflectiveOperationException e) {
            LogUtils.getLogger().warn("Entity Model Features keeps its own animations during finishers", e);
        }
    }
}
