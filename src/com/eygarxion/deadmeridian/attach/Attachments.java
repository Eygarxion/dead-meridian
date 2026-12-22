package com.eygarxion.deadmeridian.attach;

import com.eygarxion.deadmeridian.item.MeleeWeaponItem;
import com.eygarxion.deadmeridian.item.OutfitArmorItem;
import com.eygarxion.deadmeridian.registry.ModWeapons;
import com.mojang.serialization.Codec;
import com.mojang.serialization.codecs.RecordCodecBuilder;
import io.netty.buffer.ByteBuf;
import net.minecraft.network.codec.ByteBufCodecs;
import net.minecraft.network.codec.StreamCodec;
import net.minecraft.world.item.ItemStack;


public record Attachments(String effect, String upgrade) {
    public static final Attachments EMPTY = new Attachments("", "");
    public static final Codec<Attachments> CODEC = RecordCodecBuilder.create(instance -> instance.group(
            Codec.STRING.optionalFieldOf("effect", "").forGetter(Attachments::effect),
            Codec.STRING.optionalFieldOf("upgrade", "").forGetter(Attachments::upgrade)
    ).apply(instance, Attachments::new));
    public static final StreamCodec<ByteBuf, Attachments> STREAM_CODEC = StreamCodec.composite(
            ByteBufCodecs.STRING_UTF8, Attachments::effect,
            ByteBufCodecs.STRING_UTF8, Attachments::upgrade,
            Attachments::new);

    public static Attachments of(ItemStack stack) {
        Attachments data = stack.get(AttachRegistry.ATTACHMENTS.get());
        return data == null ? EMPTY : data;
    }

    public static boolean weapon(ItemStack stack) {
        return stack.getItem() instanceof MeleeWeaponItem || stack.is(ModWeapons.FIRE_AXE.get());
    }

    public static boolean armor(ItemStack stack) {
        return stack.getItem() instanceof OutfitArmorItem;
    }

    public static boolean attachable(ItemStack stack) {
        return weapon(stack) || armor(stack);
    }

    public static boolean has(ItemStack stack, Attachment attachment) {
        Attachments data = of(stack);
        return attachment.id().equals(attachment.effect() ? data.effect : data.upgrade);
    }

    public Attachment effectAttachment() {
        return Attachment.byId(effect);
    }

    public Attachment upgradeAttachment() {
        return Attachment.byId(upgrade);
    }

    public Attachments with(Attachment attachment) {
        return attachment.effect() ? new Attachments(attachment.id(), upgrade) : new Attachments(effect, attachment.id());
    }

    public boolean filled(boolean effectSlot) {
        return !(effectSlot ? effect : upgrade).isEmpty();
    }
}
