package com.eygarxion.deadmeridian.story;

import net.minecraft.ChatFormatting;
import net.minecraft.network.chat.Component;
import net.minecraft.world.item.Item;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.item.TooltipFlag;
import java.util.List;


public class DnaSampleItem extends Item {
    private final String boss;

    public DnaSampleItem(String boss, Properties properties) {
        super(properties);
        this.boss = boss;
    }

    public String boss() {
        return boss;
    }

    public int index() {
        return Story.BOSSES.indexOf(boss);
    }

    @Override
    public boolean isFoil(ItemStack stack) {
        return true;
    }

    @Override
    public void appendHoverText(ItemStack stack, TooltipContext context, List<Component> tooltip, TooltipFlag flag) {
        tooltip.add(Component.translatable("entity.deadmeridian." + boss).withStyle(ChatFormatting.GOLD));
        tooltip.add(Component.translatable("tooltip.deadmeridian.dna").withStyle(ChatFormatting.GRAY));
    }
}
