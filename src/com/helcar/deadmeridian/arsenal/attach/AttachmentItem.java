package com.helcar.deadmeridian.arsenal.attach;

import net.minecraft.ChatFormatting;
import net.minecraft.network.chat.Component;
import net.minecraft.world.item.Item;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.item.TooltipFlag;
import java.util.List;


public class AttachmentItem extends Item {
    private final Attachment attachment;

    public AttachmentItem(Attachment attachment, Properties properties) {
        super(properties);
        this.attachment = attachment;
    }

    public Attachment attachment() {
        return attachment;
    }

    @Override
    public void appendHoverText(ItemStack stack, TooltipContext context, List<Component> tooltip, TooltipFlag flag) {
        tooltip.add(Component.translatable(attachment.effect() ? "tooltip.deadmeridian.kind.effect" : "tooltip.deadmeridian.kind.upgrade")
                .withStyle(attachment.effect() ? ChatFormatting.GOLD : ChatFormatting.AQUA));
        tooltip.add(Component.translatable(attachment.weapon() ? "tooltip.deadmeridian.fits.weapon" : "tooltip.deadmeridian.fits.armor")
                .withStyle(ChatFormatting.DARK_GRAY));
        tooltip.add(Component.translatable("attachment.deadmeridian." + attachment.id() + ".desc").withStyle(ChatFormatting.GRAY));
    }
}
