package com.eygarxion.deadmeridian.mixin.bag;

import com.jaxson.bag.client.ragdoll.DollViews;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.gen.Accessor;

@Mixin(value = DollViews.View.class, remap = false)
public interface BagViewAccessor {
    @Accessor("id")
    int deadmeridian$id();

    @Accessor("source")
    int deadmeridian$source();
}
