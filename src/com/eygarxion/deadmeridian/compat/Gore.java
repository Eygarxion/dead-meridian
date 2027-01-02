package com.eygarxion.deadmeridian.compat;

import com.jaxson.bag.client.ragdoll.DollViews;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.world.entity.Entity;
import net.neoforged.fml.ModList;
import traben.entity_texture_features.ETFApi;
import traben.entity_texture_features.features.ETFManager;

public final class Gore {
    public static final boolean LOADED = ModList.get().isLoaded("bag");
    private static final boolean VARIANTS = LOADED && ModList.get().isLoaded("entity_texture_features");

    private Gore() {
    }

    public static boolean hasBody(Entity entity) {
        return LOADED && Bodies.has(entity.getId());
    }

    public static ResourceLocation skin(Entity entity, ResourceLocation usual) {
        return VARIANTS ? Skins.of(entity, usual) : usual;
    }

    private static final class Bodies {
        private static boolean has(int id) {
            return DollViews.has(id);
        }
    }

    private static final class Skins {
        private static ResourceLocation of(Entity entity, ResourceLocation usual) {
            return ETFManager.getInstance().getETFTextureVariant(usual, ETFApi.stateOfEntityOrEntityState(entity)).thisIdentifier;
        }
    }
}
