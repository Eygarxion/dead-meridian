package com.eygarxion.deadmeridian.skill;

import com.eygarxion.deadmeridian.DeadMeridian;
import com.eygarxion.deadmeridian.registry.ModAttributes;
import com.eygarxion.deadmeridian.registry.ModItems;
import com.mojang.serialization.MapCodec;
import com.mojang.serialization.codecs.RecordCodecBuilder;
import it.unimi.dsi.fastutil.objects.ObjectArrayList;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.util.RandomSource;
import net.minecraft.world.entity.Entity;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.item.Item;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.level.storage.loot.LootContext;
import net.minecraft.world.level.storage.loot.parameters.LootContextParams;
import net.minecraft.world.level.storage.loot.predicates.LootItemCondition;
import net.neoforged.neoforge.common.loot.IGlobalLootModifier;
import net.neoforged.neoforge.common.loot.LootModifier;
import net.neoforged.neoforge.registries.DeferredHolder;
import net.neoforged.neoforge.registries.DeferredRegister;
import net.neoforged.neoforge.registries.NeoForgeRegistries;

import java.util.List;

public class ExtraLoot extends LootModifier {
    public static final MapCodec<ExtraLoot> CODEC = RecordCodecBuilder.mapCodec(instance -> codecStart(instance).apply(instance, ExtraLoot::new));
    public static final DeferredRegister<MapCodec<? extends IGlobalLootModifier>> SERIALIZERS =
            DeferredRegister.create(NeoForgeRegistries.Keys.GLOBAL_LOOT_MODIFIER_SERIALIZERS, DeadMeridian.MOD_ID);
    public static final DeferredHolder<MapCodec<? extends IGlobalLootModifier>, MapCodec<ExtraLoot>> EXTRA_LOOT = SERIALIZERS.register("extra_loot",
            () -> CODEC);

    private static final float COIN_CHANCE = 0.18F;
    private static final float NOTE_CHANCE = 0.03F;
    private static final float SNACK_CHANCE = 0.3F;
    private static final List<String> SNACK_PLACES = List.of("house", "city", "store", "market", "quarters", "kitchen", "food", "gas", "school",
            "apartment", "office", "safe_zone", "camp", "supply", "diner", "cafe", "mall", "hospital", "prison", "military");

    public ExtraLoot(LootItemCondition[] conditions) {
        super(conditions);
    }

    @Override
    protected ObjectArrayList<ItemStack> doApply(ObjectArrayList<ItemStack> loot, LootContext context) {
        return reward(loot, context);
    }

    static ObjectArrayList<ItemStack> reward(ObjectArrayList<ItemStack> loot, LootContext context) {
        ResourceLocation id = context.getQueriedLootTableId();
        String path = id.getPath();
        if (id.getNamespace().equals(DeadMeridian.MOD_ID) && (path.startsWith("chests/") || path.startsWith("containers/"))
                && !path.contains("classified")) {
            RandomSource random = context.getRandom();
            if (random.nextFloat() < COIN_CHANCE) {
                loot.add(new ItemStack(ModItems.COIN.get(), 1 + random.nextInt(3)));
            }
            if (random.nextFloat() < NOTE_CHANCE) {
                loot.add(new ItemStack(ModItems.BANKNOTE.get()));
            }
            if (random.nextFloat() < SNACK_CHANCE && SNACK_PLACES.stream().anyMatch(path::contains)) {
                List<DeferredHolder<Item, Item>> snacks = List.of(ModItems.CHIPS, ModItems.CHOCOLATE_BAR, ModItems.CRACKERS, ModItems.GRANOLA_BAR);
                loot.add(new ItemStack(snacks.get(random.nextInt(snacks.size())).get(), 1 + random.nextInt(2)));
            }
        }
        if (!path.startsWith("chests/")) {
            return loot;
        }
        Entity entity = context.getParamOrNull(LootContextParams.THIS_ENTITY);
        if (!(entity instanceof Player player)) {
            return loot;
        }
        double chance = SkillEffects.value(player, ModAttributes.LOOT_CHANCE);
        if (chance <= 0.0) {
            return loot;
        }
        int size = loot.size();
        for (int i = 0; i < size; i++) {
            ItemStack stack = loot.get(i);
            if (!stack.isEmpty() && !stack.is(ScarceLoot.STORY) && context.getRandom().nextDouble() < chance) {
                if (stack.isStackable() && stack.getCount() < stack.getMaxStackSize()) {
                    stack.grow(Math.max(1, stack.getCount() / 2));
                    stack.setCount(Math.min(stack.getCount(), stack.getMaxStackSize()));
                } else if (!stack.isStackable()) {
                    loot.add(stack.copy());
                }
            }
        }
        return loot;
    }

    @Override
    public MapCodec<? extends IGlobalLootModifier> codec() {
        return CODEC;
    }
}
