package com.eygarxion.deadmeridian.fuel;

import com.eygarxion.deadmeridian.DeadMeridian;
import com.eygarxion.deadmeridian.registry.ModItems;
import com.eygarxion.deadmeridian.registry.ModTags;
import net.minecraft.core.component.DataComponentType;
import net.minecraft.network.codec.ByteBufCodecs;
import net.minecraft.util.ExtraCodecs;
import net.minecraft.util.Mth;
import net.minecraft.util.RandomSource;
import net.minecraft.world.InteractionHand;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.item.BucketItem;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.item.Items;
import net.neoforged.neoforge.registries.DeferredHolder;
import net.neoforged.neoforge.registries.DeferredRegister;


public final class Fuel {
    public static final int FULL = 100;
    public static final int BUCKET = 6000;
    public static final DeferredRegister.DataComponents COMPONENTS = DeferredRegister.createDataComponents(DeadMeridian.MOD_ID);
    public static final DeferredHolder<DataComponentType<?>, DataComponentType<Integer>> AMOUNT = COMPONENTS.registerComponentType("fuel",
            builder -> builder.persistent(ExtraCodecs.intRange(0, FULL)).networkSynchronized(ByteBufCodecs.VAR_INT));

    private Fuel() {
    }

    public static int amount(ItemStack stack) {
        return stack.is(ModItems.GASOLINE_CAN.get()) ? Mth.clamp(stack.getOrDefault(AMOUNT.get(), FULL), 0, FULL) : 0;
    }

    public static ItemStack can(int amount) {
        if (amount <= 0) {
            return new ItemStack(ModItems.EMPTY_GASOLINE_CAN.get());
        }
        ItemStack stack = new ItemStack(ModItems.GASOLINE_CAN.get());
        if (amount < FULL) {
            stack.set(AMOUNT.get(), amount);
        }
        return stack;
    }

    public static void set(ItemStack stack, int amount) {
        if (amount >= FULL) {
            stack.remove(AMOUNT.get());
        } else {
            stack.set(AMOUNT.get(), Math.max(1, amount));
        }
    }

    public static int roll(RandomSource random) {
        return 8 + random.nextInt(28) + random.nextInt(28);
    }

    public static boolean fuels(ItemStack stack) {
        return stack.is(ModTags.AIRCRAFT_FUEL);
    }

    public static int pour(Player player, InteractionHand hand, int fuel, int tank) {
        ItemStack stack = player.getItemInHand(hand);
        int room = tank - fuel;
        boolean keep = player.getAbilities().instabuild;
        if (stack.is(ModItems.GASOLINE_CAN.get())) {
            int held = amount(stack);
            int used = Math.min(held, Mth.ceil(room * 100.0 / tank));
            if (!keep) {
                replace(player, hand, can(held - used));
            }
            return Math.min(room, used * tank / FULL);
        }
        if (!keep) {
            ItemStack left = stack.getItem() instanceof BucketItem ? new ItemStack(Items.BUCKET) : stack.getCraftingRemainingItem();
            stack.shrink(1);
            if (!left.isEmpty() && !player.getInventory().add(left)) {
                player.drop(left, false);
            }
        }
        return Math.min(room, BUCKET);
    }

    public static void replace(Player player, InteractionHand hand, ItemStack result) {
        ItemStack stack = player.getItemInHand(hand);
        if (stack.getCount() <= 1) {
            player.setItemInHand(hand, result);
            return;
        }
        stack.shrink(1);
        if (!player.getInventory().add(result)) {
            player.drop(result, false);
        }
    }
}
