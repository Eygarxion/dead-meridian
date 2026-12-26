package com.eygarxion.deadmeridian.registry;

import com.eygarxion.deadmeridian.DeadMeridian;
import com.eygarxion.deadmeridian.accessory.AccessorySlots;
import com.mojang.serialization.Codec;
import net.neoforged.neoforge.attachment.AttachmentType;
import net.neoforged.neoforge.registries.DeferredHolder;
import net.neoforged.neoforge.registries.DeferredRegister;
import net.neoforged.neoforge.registries.NeoForgeRegistries;

public final class ModAttachments {
    public static final DeferredRegister<AttachmentType<?>> TYPES = DeferredRegister.create(NeoForgeRegistries.Keys.ATTACHMENT_TYPES,
            DeadMeridian.MOD_ID);

    public static final DeferredHolder<AttachmentType<?>, AttachmentType<AccessorySlots>> ACCESSORIES = TYPES.register("accessories",
            () -> AttachmentType.serializable(holder -> new AccessorySlots(holder)).copyOnDeath().build());
    public static final DeferredHolder<AttachmentType<?>, AttachmentType<Integer>> EXPOSURE = TYPES.register("radiation_exposure",
            () -> AttachmentType.builder(() -> 0).serialize(Codec.INT).build());

    public static final DeferredHolder<AttachmentType<?>, AttachmentType<Integer>> GENDER = TYPES.register("gender",
            () -> AttachmentType.builder(() -> -1).serialize(Codec.INT).copyOnDeath().build());

    public static final DeferredHolder<AttachmentType<?>, AttachmentType<Integer>> STORY = TYPES.register("story",
            () -> AttachmentType.builder(() -> 0).serialize(Codec.INT).copyOnDeath().build());

    public static final DeferredHolder<AttachmentType<?>, AttachmentType<Integer>> KIT = TYPES.register("starter_kit",
            () -> AttachmentType.builder(() -> 0).serialize(Codec.INT).copyOnDeath().build());

    public static final DeferredHolder<AttachmentType<?>, AttachmentType<Integer>> RAIDS_SURVIVED = TYPES.register("raids_survived",
            () -> AttachmentType.builder(() -> 0).serialize(Codec.INT).copyOnDeath().build());
    public static final DeferredHolder<AttachmentType<?>, AttachmentType<Integer>> BOSSES_KILLED = TYPES.register("bosses_killed",
            () -> AttachmentType.builder(() -> 0).serialize(Codec.INT).copyOnDeath().build());

    private ModAttachments() {
    }
}
