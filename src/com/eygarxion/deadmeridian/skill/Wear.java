package com.eygarxion.deadmeridian.skill;

import com.eygarxion.deadmeridian.registry.ModAttributes;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.util.RandomSource;
import net.minecraft.world.item.ArmorItem;
import net.minecraft.world.item.Item;
import net.minecraft.world.item.ItemStack;

import java.util.function.Consumer;

public final class Wear {
    private static final ThreadLocal<Boolean> BUSY = ThreadLocal.withInitial(() -> false);

    private Wear() {
    }

    public static boolean handle(ItemStack stack, int amount, ServerLevel level, ServerPlayer player, Consumer<Item> onBreak) {
        if (BUSY.get()) {
            return false;
        }
        int left = reduce(stack, amount, player);
        if (left == amount) {
            return false;
        }
        if (left > 0) {
            BUSY.set(true);
            try {
                stack.hurtAndBreak(left, level, player, onBreak);
            } finally {
                BUSY.set(false);
            }
        }
        return true;
    }

    private static int reduce(ItemStack stack, int amount, ServerPlayer player) {
        if (player == null || amount <= 0) {
            return amount;
        }
        double chance = SkillEffects.value(player, ModAttributes.DURABILITY_SAVING)
                + SkillEffects.value(player, stack.getItem() instanceof ArmorItem ? ModAttributes.ARMOR_CARE : ModAttributes.WEAPON_CARE);
        if (chance <= 0.0) {
            return amount;
        }
        chance = Math.min(chance, 0.6);
        RandomSource random = player.getRandom();
        int left = amount;
        for (int i = 0; i < amount; i++) {
            if (random.nextDouble() < chance) {
                left--;
            }
        }
        return left;
    }
}
