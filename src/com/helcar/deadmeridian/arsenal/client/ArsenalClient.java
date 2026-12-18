package com.helcar.deadmeridian.arsenal.client;

import com.helcar.deadmeridian.arsenal.Arsenal;
import com.helcar.deadmeridian.arsenal.attach.ArsenalRegistry;
import com.helcar.deadmeridian.arsenal.attach.Attachment;
import com.helcar.deadmeridian.arsenal.attach.Attachments;
import net.minecraft.ChatFormatting;
import net.minecraft.network.chat.Component;
import net.minecraft.world.item.ItemStack;
import net.neoforged.api.distmarker.Dist;
import net.neoforged.bus.api.SubscribeEvent;
import net.neoforged.fml.common.EventBusSubscriber;
import net.neoforged.neoforge.client.event.RegisterMenuScreensEvent;
import net.neoforged.neoforge.event.entity.player.ItemTooltipEvent;
import java.util.List;


public final class ArsenalClient {
    private ArsenalClient() {
    }

    @EventBusSubscriber(modid = Arsenal.MOD_ID, bus = EventBusSubscriber.Bus.MOD, value = Dist.CLIENT)
    public static final class Setup {
        private Setup() {
        }

        @SubscribeEvent
        public static void onScreens(RegisterMenuScreensEvent event) {
            event.register(ArsenalRegistry.ATTACH_MENU.get(), AttachScreen::new);
        }
    }

    @EventBusSubscriber(modid = Arsenal.MOD_ID, value = Dist.CLIENT)
    public static final class Tooltips {
        private Tooltips() {
        }

        @SubscribeEvent
        public static void onTooltip(ItemTooltipEvent event) {
            ItemStack stack = event.getItemStack();
            if (!Attachments.attachable(stack)) {
                return;
            }
            Attachments data = Attachments.of(stack);
            List<Component> lines = event.getToolTip();
            int at = Math.min(1, lines.size());
            lines.add(at, line(false, data.upgradeAttachment(), ChatFormatting.AQUA));
            lines.add(at, line(true, data.effectAttachment(), ChatFormatting.GOLD));
        }

        private static Component line(boolean effect, Attachment attachment, ChatFormatting color) {
            Component name = attachment == null
                    ? Component.translatable("gui.deadmeridian.attach.empty").withStyle(ChatFormatting.DARK_GRAY)
                    : Component.translatable("item.deadmeridian." + attachment.id()).withStyle(color);
            return Component.translatable(effect ? "tooltip.deadmeridian.slot.effect" : "tooltip.deadmeridian.slot.upgrade", name)
                    .withStyle(ChatFormatting.GRAY);
        }
    }
}
