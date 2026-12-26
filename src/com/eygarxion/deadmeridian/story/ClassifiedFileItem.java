package com.eygarxion.deadmeridian.story;

import net.minecraft.ChatFormatting;
import net.minecraft.core.BlockPos;
import net.minecraft.core.component.DataComponents;
import net.minecraft.network.chat.ClickEvent;
import net.minecraft.network.chat.Component;
import net.minecraft.network.chat.HoverEvent;
import net.minecraft.network.chat.MutableComponent;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.server.network.Filterable;
import net.minecraft.world.InteractionHand;
import net.minecraft.world.InteractionResultHolder;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.item.Item;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.item.Items;
import net.minecraft.world.item.TooltipFlag;
import net.minecraft.world.item.component.WrittenBookContent;
import net.minecraft.world.level.Level;

import java.util.ArrayList;
import java.util.List;

public class ClassifiedFileItem extends Item {
    public static final int PAGES = 8;

    public ClassifiedFileItem(Properties properties) {
        super(properties);
    }

    @Override
    public InteractionResultHolder<ItemStack> use(Level level, Player player, InteractionHand hand) {
        ItemStack stack = player.getItemInHand(hand);
        if (!(player instanceof ServerPlayer server)) {
            return InteractionResultHolder.success(stack);
        }
        ItemStack book = book(server);
        book.setCount(1);
        stack.shrink(1);
        if (stack.isEmpty()) {
            player.setItemInHand(hand, book);
        } else if (!player.getInventory().add(book)) {
            player.drop(book, false);
        }
        if (player.getItemInHand(hand).is(Items.WRITTEN_BOOK)) {
            server.openItemGui(player.getItemInHand(hand), hand);
        }
        StoryProgress.add(server, Story.OPENED);
        return InteractionResultHolder.sidedSuccess(player.getItemInHand(hand), level.isClientSide());
    }

    public static ItemStack book(ServerPlayer player) {
        List<Filterable<Component>> pages = new ArrayList<>();
        for (int i = 1; i < PAGES; i++) {
            pages.add(Filterable.passThrough(Component.translatable("book.deadmeridian.classified.page" + i)));
        }
        BlockPos pos = ProfessorZone.locate(player.server);
        MutableComponent last = Component.translatable("book.deadmeridian.classified.last").append("\n\n");
        if (pos != null) {
            last.append(Component.literal("X: " + pos.getX() + "\nZ: " + pos.getZ()).withStyle(ChatFormatting.DARK_RED, ChatFormatting.BOLD))
                    .append("\n\n");
            last.append(Component.translatable("book.deadmeridian.classified.mark")
                    .withStyle(style -> style.withColor(ChatFormatting.BLUE).withUnderlined(true)
                            .withClickEvent(new ClickEvent(ClickEvent.Action.RUN_COMMAND, "/dmwaypoint professor"))
                            .withHoverEvent(new HoverEvent(HoverEvent.Action.SHOW_TEXT,
                                    Component.translatable("book.deadmeridian.classified.mark_hover")))));
        }
        pages.add(Filterable.passThrough(last));
        ItemStack book = new ItemStack(Items.WRITTEN_BOOK);
        book.set(DataComponents.WRITTEN_BOOK_CONTENT, new WrittenBookContent(Filterable.passThrough("CLASSIFIED"), "Prof. Dr. H. Aydemir", 0, pages,
                true));
        book.set(DataComponents.ITEM_NAME, Component.translatable("item.deadmeridian.classified_file"));
        return book;
    }

    @Override
    public void appendHoverText(ItemStack stack, TooltipContext context, List<Component> tooltip, TooltipFlag flag) {
        tooltip.add(Component.translatable("tooltip.deadmeridian.classified").withStyle(ChatFormatting.RED));
    }
}
