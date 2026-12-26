package com.eygarxion.deadmeridian.skill;

import com.eygarxion.deadmeridian.DeadMeridian;
import com.eygarxion.deadmeridian.fuel.Fuel;
import com.eygarxion.deadmeridian.registry.ModItems;
import com.eygarxion.deadmeridian.world.GameProfile;
import com.mojang.serialization.MapCodec;
import com.mojang.serialization.codecs.RecordCodecBuilder;
import it.unimi.dsi.fastutil.objects.ObjectArrayList;
import net.minecraft.core.registries.Registries;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.tags.TagKey;
import net.minecraft.util.RandomSource;
import net.minecraft.world.item.Item;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.item.Items;
import net.minecraft.world.level.storage.loot.LootContext;
import net.minecraft.world.level.storage.loot.predicates.LootItemCondition;
import net.neoforged.neoforge.common.loot.IGlobalLootModifier;
import net.neoforged.neoforge.common.loot.LootModifier;
import net.neoforged.neoforge.registries.DeferredHolder;

import java.util.List;
import java.util.Map;
import java.util.concurrent.CopyOnWriteArrayList;
import java.util.stream.Collectors;

public class ScarceLoot extends LootModifier {
    public interface Step {
        ObjectArrayList<ItemStack> apply(ObjectArrayList<ItemStack> loot, LootContext context);
    }

    public static final MapCodec<ScarceLoot> CODEC = RecordCodecBuilder.mapCodec(instance -> codecStart(instance).apply(instance, ScarceLoot::new));
    public static final DeferredHolder<MapCodec<? extends IGlobalLootModifier>, MapCodec<ScarceLoot>> SCARCE_LOOT = ExtraLoot.SERIALIZERS.register("scarce_loot",
            () -> CODEC);
    public static final List<Step> STEPS = new CopyOnWriteArrayList<>();
    public static final TagKey<Item> STORY = TagKey.create(Registries.ITEM, DeadMeridian.id("loot/story"));
    private static final double CHEST_BONUS = 1.25;
    private static final ResourceLocation AMMO_CRATE = DeadMeridian.id("containers/ammo_crate");
    private static final Map<String, TagKey<Item>> CATEGORIES = LootConfig.CATEGORIES.stream()
            .collect(Collectors.toMap(c -> c, c -> TagKey.create(Registries.ITEM, DeadMeridian.id("loot/" + c))));

    public ScarceLoot(LootItemCondition[] conditions) {
        super(conditions);
    }

    @Override
    protected ObjectArrayList<ItemStack> doApply(ObjectArrayList<ItemStack> loot, LootContext context) {
        ObjectArrayList<ItemStack> result = MaterialLoot.add(ExtraLoot.reward(thin(loot, context), context), context);
        for (Step step : STEPS) {
            result = step.apply(result, context);
        }
        for (ItemStack stack : result) {
            if (stack.is(ModItems.GASOLINE_CAN.get())) {
                Fuel.set(stack, Fuel.roll(context.getRandom()));
            }
        }
        return result;
    }

    private static ObjectArrayList<ItemStack> thin(ObjectArrayList<ItemStack> loot, LootContext context) {
        loot.removeIf(stack -> stack.is(Items.ENCHANTED_BOOK));
        ResourceLocation id = context.getQueriedLootTableId();
        if (id.equals(AMMO_CRATE) && LootBudget.crate(context) > LootConfig.FULL_CRATES.get()
                && context.getRandom().nextDouble() >= LootConfig.SPARE_CRATE.get()) {
            loot.clear();
            return loot;
        }
        if (!id.getNamespace().equals(DeadMeridian.MOD_ID) || LootConfig.UNTOUCHED.get().contains(id.getPath())
                || id.getPath().contains("classified")) {
            return loot;
        }
        boolean container = id.getPath().startsWith("containers/");
        if (!container && !id.getPath().startsWith("chests/")) {
            return loot;
        }
        RandomSource random = context.getRandom();
        if (container && random.nextFloat() < LootConfig.EMPTY_CONTAINER.get()) {
            loot.removeIf(stack -> !stack.is(STORY));
            return loot;
        }
        LootBudget.Ledger ledger = LootBudget.ledger(context);
        double keep = LootConfig.KEEP.get() * multiplier(LootConfig.TABLE_KEEP.get(), id.getPath()) * GameProfile.loot()
                * (container ? 1.0 : CHEST_BONUS);
        ObjectArrayList<ItemStack> kept = new ObjectArrayList<>();
        for (ItemStack stack : loot) {
            if (stack.is(STORY)) {
                kept.add(stack);
                continue;
            }
            String category = category(stack);
            double chance = keep * (category == null ? 1.0 : multiplier(LootConfig.CATEGORY_KEEP.get(), category));
            if (ledger != null && ledger.spent()) {
                chance *= LootConfig.OVERFLOW.get();
            }
            if (random.nextDouble() >= chance) {
                continue;
            }
            if (stack.isStackable() && stack.getCount() > 1) {
                stack.setCount(Math.max(1, (int) Math.round(stack.getCount() * LootConfig.COUNT.get())));
            }
            if (ledger != null) {
                ledger.spend(category, stack.getCount());
            }
            kept.add(stack);
        }
        if (kept.isEmpty() && !loot.isEmpty() && !container && (ledger == null || !ledger.spent())) {
            ItemStack first = loot.get(random.nextInt(loot.size()));
            first.setCount(1);
            kept.add(first);
        }
        return kept;
    }

    public static String category(ItemStack stack) {
        for (Map.Entry<String, TagKey<Item>> entry : CATEGORIES.entrySet()) {
            if (stack.is(entry.getValue())) {
                return entry.getKey();
            }
        }
        return null;
    }

    static double multiplier(List<? extends String> rules, String key) {
        for (String rule : rules) {
            int split = rule.indexOf('=');
            if (split > 0 && rule.substring(0, split).trim().equals(key)) {
                try {
                    return Math.max(0.0, Double.parseDouble(rule.substring(split + 1).trim()));
                } catch (NumberFormatException e) {
                    return 1.0;
                }
            }
        }
        return 1.0;
    }

    @Override
    public MapCodec<? extends IGlobalLootModifier> codec() {
        return CODEC;
    }
}
