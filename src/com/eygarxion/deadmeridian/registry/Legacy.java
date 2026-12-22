package com.eygarxion.deadmeridian.registry;

import net.minecraft.resources.ResourceLocation;
import net.neoforged.neoforge.registries.DeferredHolder;
import net.neoforged.neoforge.registries.DeferredRegister;

public final class Legacy {
    private Legacy() {
    }

    public static void alias(String namespace, DeferredRegister<?>... registers) {
        for (DeferredRegister<?> register : registers) {
            for (DeferredHolder<?, ?> holder : register.getEntries()) {
                register.addAlias(ResourceLocation.fromNamespaceAndPath(namespace, holder.getId().getPath()), holder.getId());
            }
        }
    }
}
