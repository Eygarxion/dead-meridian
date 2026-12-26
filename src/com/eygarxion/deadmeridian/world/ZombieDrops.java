package com.eygarxion.deadmeridian.world;

import com.eygarxion.deadmeridian.registry.ModTags;
import net.minecraft.core.registries.Registries;
import net.minecraft.util.RandomSource;
import net.minecraft.world.entity.Entity;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.entity.item.ItemEntity;
import net.minecraft.world.item.Item;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.item.Items;
import net.minecraft.world.item.enchantment.EnchantmentHelper;
import net.minecraft.world.item.enchantment.Enchantments;
import net.neoforged.bus.api.SubscribeEvent;
import net.neoforged.neoforge.event.entity.living.LivingDropsEvent;

import java.util.List;

public final class ZombieDrops {
    private record Drop(Item item, int min, int max) {
    }

    private record Bundle(int weight, List<Drop> drops) {
    }

    private static final List<Bundle> BUNDLES = List.of(
            new Bundle(230, List.of(new Drop(Items.ROTTEN_FLESH, 1, 2))),
            new Bundle(200, List.of(new Drop(Items.ROTTEN_FLESH, 1, 1), new Drop(Items.GUNPOWDER, 1, 1))),
            new Bundle(100, List.of(new Drop(Items.BONE, 1, 2))),
            new Bundle(80, List.of(new Drop(Items.ROTTEN_FLESH, 1, 1), new Drop(Items.STRING, 1, 1))),
            new Bundle(60, List.of(new Drop(Items.STRING, 1, 2))),
            new Bundle(60, List.of(new Drop(Items.BONE, 1, 1), new Drop(Items.ARROW, 1, 3))),
            new Bundle(130, List.of(new Drop(Items.GUNPOWDER, 1, 2))),
            new Bundle(40, List.of(new Drop(Items.SLIME_BALL, 1, 1))),
            new Bundle(50, List.of(new Drop(Items.SPIDER_EYE, 1, 1))),
            new Bundle(47, List.of(new Drop(Items.ROTTEN_FLESH, 1, 1), new Drop(Items.BONE, 1, 1))),
            new Bundle(3, List.of(new Drop(Items.ENDER_PEARL, 1, 1))));

    private static final int TOTAL_WEIGHT = BUNDLES.stream().mapToInt(Bundle::weight).sum();

    private ZombieDrops() {
    }

    @SubscribeEvent
    public static void onDrops(LivingDropsEvent event) {
        LivingEntity entity = event.getEntity();
        if (entity.level().isClientSide() || !event.isRecentlyHit() || !entity.getType().is(ModTags.ZOMBIES)) {
            return;
        }
        event.getDrops().removeIf(drop -> drop.getItem().is(Items.ROTTEN_FLESH));
        RandomSource random = entity.getRandom();
        int looting = lootingLevel(event.getSource().getEntity());
        Bundle bundle = pick(random);
        for (Drop drop : bundle.drops()) {
            int count = drop.min() + random.nextInt(drop.max() - drop.min() + 1);
            if (looting > 0) {
                count += random.nextInt(looting + 1);
            }
            event.getDrops().add(new ItemEntity(entity.level(), entity.getX(), entity.getY() + 0.5, entity.getZ(),
                    new ItemStack(drop.item(), count)));
        }
    }

    private static Bundle pick(RandomSource random) {
        int roll = random.nextInt(TOTAL_WEIGHT);
        for (Bundle bundle : BUNDLES) {
            roll -= bundle.weight();
            if (roll < 0) {
                return bundle;
            }
        }
        return BUNDLES.get(0);
    }

    private static int lootingLevel(Entity killer) {
        if (!(killer instanceof LivingEntity living)) {
            return 0;
        }
        return EnchantmentHelper.getEnchantmentLevel(
                living.level().registryAccess().lookupOrThrow(Registries.ENCHANTMENT).getOrThrow(Enchantments.LOOTING), living);
    }
}
