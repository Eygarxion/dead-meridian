package com.helcar.deadmeridian.arsenal.attach;

import com.helcar.deadmeridian.arsenal.Arsenal;
import com.helcar.kiyamet.registry.Legacy;
import net.minecraft.core.component.DataComponentType;
import net.minecraft.core.registries.Registries;
import net.minecraft.network.chat.Component;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.world.effect.MobEffect;
import net.minecraft.world.effect.MobEffectCategory;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.entity.Mob;
import net.minecraft.world.entity.ai.attributes.AttributeModifier;
import net.minecraft.world.entity.ai.attributes.Attributes;
import net.minecraft.world.flag.FeatureFlags;
import net.minecraft.world.inventory.MenuType;
import net.minecraft.world.item.CreativeModeTab;
import net.minecraft.world.item.Item;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.item.Rarity;
import net.neoforged.bus.api.IEventBus;
import net.neoforged.neoforge.registries.DeferredHolder;
import net.neoforged.neoforge.registries.DeferredItem;
import net.neoforged.neoforge.registries.DeferredRegister;
import java.util.EnumMap;
import java.util.Map;
import java.util.function.Supplier;


public final class ArsenalRegistry {
    private static final String ID = Arsenal.MOD_ID;
    private static final DeferredRegister.Items ITEMS = DeferredRegister.createItems(ID);
    private static final DeferredRegister.DataComponents COMPONENTS = DeferredRegister.createDataComponents(ID);
    private static final DeferredRegister<MenuType<?>> MENUS = DeferredRegister.create(Registries.MENU, ID);
    private static final DeferredRegister<MobEffect> EFFECTS = DeferredRegister.create(Registries.MOB_EFFECT, ID);
    private static final DeferredRegister<CreativeModeTab> TABS = DeferredRegister.create(Registries.CREATIVE_MODE_TAB, ID);

    public static final Supplier<DataComponentType<Attachments>> ATTACHMENTS = COMPONENTS.registerComponentType("attachments",
            builder -> builder.persistent(Attachments.CODEC).networkSynchronized(Attachments.STREAM_CODEC));
    public static final Map<Attachment, DeferredItem<AttachmentItem>> ITEM_MAP = new EnumMap<>(Attachment.class);
    public static final DeferredHolder<MenuType<?>, MenuType<AttachMenu>> ATTACH_MENU = MENUS.register("attach",
            () -> new MenuType<>(AttachMenu::new, FeatureFlags.VANILLA_SET));
    public static final DeferredHolder<MobEffect, MobEffect> LACERATION = EFFECTS.register("laceration",
            () -> new DamageEffect(0x8A1010, 20, 1.0F));
    public static final DeferredHolder<MobEffect, MobEffect> TOXIN = EFFECTS.register("toxin",
            () -> new DamageEffect(0x5E8A1E, 25, 1.0F));
    public static final DeferredHolder<MobEffect, MobEffect> STUN = EFFECTS.register("stun",
            () -> new StunEffect()
                    .addAttributeModifier(Attributes.MOVEMENT_SPEED, ResourceLocation.fromNamespaceAndPath(ID, "stun_speed"), -1.0, AttributeModifier.Operation.ADD_MULTIPLIED_TOTAL)
                    .addAttributeModifier(Attributes.ATTACK_DAMAGE, ResourceLocation.fromNamespaceAndPath(ID, "stun_damage"), -1.0, AttributeModifier.Operation.ADD_MULTIPLIED_TOTAL));

    static {
        for (Attachment attachment : Attachment.values()) {
            ITEM_MAP.put(attachment, ITEMS.register(attachment.id(), () -> new AttachmentItem(attachment,
                    new Item.Properties().stacksTo(16).rarity(attachment.effect() ? Rarity.UNCOMMON : Rarity.COMMON))));
        }
    }

    public static final DeferredHolder<CreativeModeTab, CreativeModeTab> TAB = TABS.register("arsenal", () -> CreativeModeTab.builder()
            .title(Component.translatable("itemGroup.deadmeridian.arsenal"))
            .icon(() -> new ItemStack(ITEM_MAP.get(Attachment.SHOCK_COIL).get()))
            .displayItems((params, output) -> {
                for (Attachment attachment : Attachment.values()) {
                    output.accept(ITEM_MAP.get(attachment).get());
                }
            })
            .build());

    private ArsenalRegistry() {
    }

    public static void register(IEventBus bus) {
        ITEMS.register(bus);
        COMPONENTS.register(bus);
        MENUS.register(bus);
        EFFECTS.register(bus);
        TABS.register(bus);
        Legacy.alias("deadmeridian_arsenal", ITEMS, EFFECTS, COMPONENTS, MENUS);
    }

    static final class DamageEffect extends MobEffect {
        private final int interval;
        private final float damage;

        DamageEffect(int color, int interval, float damage) {
            super(MobEffectCategory.HARMFUL, color);
            this.interval = interval;
            this.damage = damage;
        }

        @Override
        public boolean shouldApplyEffectTickThisTick(int duration, int amplifier) {
            return duration % interval == 0;
        }

        @Override
        public boolean applyEffectTick(LivingEntity entity, int amplifier) {
            entity.hurt(entity.damageSources().magic(), damage * (amplifier + 1));
            return true;
        }
    }

    static final class StunEffect extends MobEffect {
        StunEffect() {
            super(MobEffectCategory.HARMFUL, 0xC8D8FF);
        }

        @Override
        public boolean shouldApplyEffectTickThisTick(int duration, int amplifier) {
            return true;
        }

        @Override
        public boolean applyEffectTick(LivingEntity entity, int amplifier) {
            if (entity instanceof Mob mob) {
                mob.getNavigation().stop();
            }
            return true;
        }
    }
}
