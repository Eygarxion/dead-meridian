package com.eygarxion.deadmeridian.attach;

import com.eygarxion.deadmeridian.Combat;
import com.eygarxion.deadmeridian.registry.ModTags;
import net.minecraft.core.particles.ParticleOptions;
import net.minecraft.core.particles.ParticleTypes;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.sounds.SoundEvents;
import net.minecraft.sounds.SoundSource;
import net.minecraft.world.damagesource.DamageSource;
import net.minecraft.world.effect.MobEffectInstance;
import net.minecraft.world.effect.MobEffects;
import net.minecraft.world.entity.EquipmentSlot;
import net.minecraft.world.entity.EquipmentSlotGroup;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.entity.ai.attributes.AttributeModifier;
import net.minecraft.world.entity.ai.attributes.Attributes;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.item.ArmorItem;
import net.minecraft.world.item.Item;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.item.component.ItemAttributeModifiers;
import net.neoforged.bus.api.SubscribeEvent;
import net.neoforged.neoforge.common.damagesource.DamageContainer;
import net.neoforged.neoforge.event.ItemAttributeModifierEvent;
import net.neoforged.neoforge.event.entity.living.LivingDamageEvent;
import net.neoforged.neoforge.event.entity.living.LivingIncomingDamageEvent;

public final class AttachmentEffects {
    private static final ResourceLocation HEAVY = ResourceLocation.fromNamespaceAndPath(Combat.MOD_ID, "heavy_head");
    private static final ResourceLocation PLATE = ResourceLocation.fromNamespaceAndPath(Combat.MOD_ID, "extra_plate");
    private static final ResourceLocation SHELL = ResourceLocation.fromNamespaceAndPath(Combat.MOD_ID, "hardened_shell");

    private AttachmentEffects() {
    }

    @SubscribeEvent
    public static void onModifiers(ItemAttributeModifierEvent event) {
        ItemStack stack = event.getItemStack();
        if (!Attachments.attachable(stack)) {
            return;
        }
        Attachment upgrade = Attachments.of(stack).upgradeAttachment();
        if (upgrade == null) {
            return;
        }
        if (upgrade == Attachment.HEAVY_HEAD) {
            double base = 1.0;
            for (ItemAttributeModifiers.Entry entry : event.getDefaultModifiers().modifiers()) {
                if (entry.attribute().is(Attributes.ATTACK_DAMAGE) && entry.modifier().id().equals(Item.BASE_ATTACK_DAMAGE_ID)) {
                    base += entry.modifier().amount();
                }
            }
            event.addModifier(Attributes.ATTACK_DAMAGE, new AttributeModifier(HEAVY, base * 0.2, AttributeModifier.Operation.ADD_VALUE),
                    EquipmentSlotGroup.MAINHAND);
        } else if (stack.getItem() instanceof ArmorItem armor) {
            EquipmentSlotGroup group = EquipmentSlotGroup.bySlot(armor.getEquipmentSlot());
            if (upgrade == Attachment.EXTRA_PLATE) {
                event.addModifier(Attributes.ARMOR, new AttributeModifier(PLATE.withSuffix("_" + armor.getType().getName()), 1.5,
                        AttributeModifier.Operation.ADD_VALUE), group);
            } else if (upgrade == Attachment.HARDENED_SHELL) {
                event.addModifier(Attributes.ARMOR_TOUGHNESS, new AttributeModifier(SHELL.withSuffix("_" + armor.getType().getName()), 1.5,
                        AttributeModifier.Operation.ADD_VALUE), group);
            }
        }
    }

    private static Player meleeAttacker(DamageSource source) {
        if (source.getEntity() instanceof Player player && source.getDirectEntity() == player) {
            return player;
        }
        return null;
    }

    @SubscribeEvent
    public static void onIncoming(LivingIncomingDamageEvent event) {
        DamageSource source = event.getSource();
        Player attacker = meleeAttacker(source);
        if (attacker != null) {
            ItemStack weapon = attacker.getMainHandItem();
            if (Attachments.weapon(weapon) && Attachments.has(weapon, Attachment.SERRATED_EDGE)) {
                event.getContainer().addModifier(DamageContainer.Reduction.ARMOR, (container, reduction) -> reduction * 0.6F);
            }
        }
        if (event.getEntity() instanceof Player victim && source.getEntity() instanceof LivingEntity enemy && source.getDirectEntity() == enemy
                && enemy != victim) {
            armorEffects(victim, enemy);
        }
    }

    @SubscribeEvent
    public static void onDamage(LivingDamageEvent.Post event) {
        Player attacker = meleeAttacker(event.getSource());
        if (attacker == null || event.getNewDamage() <= 0) {
            return;
        }
        ItemStack weapon = attacker.getMainHandItem();
        if (!Attachments.weapon(weapon)) {
            return;
        }
        Attachment effect = Attachments.of(weapon).effectAttachment();
        LivingEntity target = event.getEntity();
        if (effect == null || !target.isAlive()) {
            return;
        }
        float roll = attacker.getRandom().nextFloat();
        switch (effect) {
            case HOOK_TEETH -> {
                if (roll < 0.35F) {
                    target.addEffect(new MobEffectInstance(AttachRegistry.LACERATION, 100, 0), attacker);
                    burst(target, ParticleTypes.DAMAGE_INDICATOR, 6);
                }
            }
            case THERMITE -> {
                if (roll < 0.30F) {
                    target.igniteForSeconds(4.0F);
                }
            }
            case NITROGEN -> {
                if (roll < 0.20F) {
                    target.setTicksFrozen(Math.max(target.getTicksFrozen(), target.getTicksRequiredToFreeze() + 60));
                    target.addEffect(new MobEffectInstance(MobEffects.MOVEMENT_SLOWDOWN, 60, 2), attacker);
                    burst(target, ParticleTypes.SNOWFLAKE, 14);
                }
            }
            case TOXIN -> {
                if (roll < 0.35F) {
                    target.addEffect(new MobEffectInstance(AttachRegistry.TOXIN, 125, 0), attacker);
                    burst(target, ParticleTypes.ITEM_SLIME, 8);
                }
            }
            case SHACKLE -> {
                if (roll < 0.40F) {
                    target.addEffect(new MobEffectInstance(MobEffects.MOVEMENT_SLOWDOWN, 80, 1), attacker);
                }
            }
            case SHOCK_COIL -> {
                if (roll < 0.15F) {
                    stun(target, attacker, 30);
                }
            }
            default -> {
            }
        }
    }

    private static void stun(LivingEntity target, LivingEntity source, int ticks) {
        target.addEffect(new MobEffectInstance(AttachRegistry.STUN, ticks, 0), source);
        burst(target, ParticleTypes.ELECTRIC_SPARK, 12);
        target.level().playSound(null, target.blockPosition(), SoundEvents.COPPER_BULB_TURN_ON, SoundSource.PLAYERS, 0.8F, 1.6F);
    }

    private static void burst(LivingEntity target, ParticleOptions particle, int count) {
        if (target.level() instanceof ServerLevel level) {
            level.sendParticles(particle, target.getX(), target.getY() + target.getBbHeight() * 0.6, target.getZ(), count, 0.3, 0.3, 0.3, 0.05);
        }
    }

    private static void armorEffects(Player victim, LivingEntity enemy) {
        int barbed = 0;
        int shock = 0;
        int spring = 0;
        int chem = 0;
        for (EquipmentSlot slot : new EquipmentSlot[]{EquipmentSlot.HEAD, EquipmentSlot.CHEST, EquipmentSlot.LEGS, EquipmentSlot.FEET}) {
            ItemStack piece = victim.getItemBySlot(slot);
            if (!Attachments.armor(piece)) {
                continue;
            }
            Attachment effect = Attachments.of(piece).effectAttachment();
            if (effect == Attachment.BARBED_WRAP) {
                barbed++;
            } else if (effect == Attachment.SHOCK_PLATE) {
                shock++;
            } else if (effect == Attachment.RECOIL_SPRING) {
                spring++;
            } else if (effect == Attachment.CHEM_POUCH) {
                chem++;
            }
        }
        float roll = victim.getRandom().nextFloat();
        if (barbed > 0 && roll < Math.min(0.6F, 0.2F * barbed)) {
            enemy.hurt(victim.damageSources().thorns(victim), 1.0F + barbed * 0.5F);
            enemy.addEffect(new MobEffectInstance(AttachRegistry.LACERATION, 80, 0), victim);
        }
        roll = victim.getRandom().nextFloat();
        if (shock > 0 && roll < Math.min(0.45F, 0.12F * shock)) {
            stun(enemy, victim, 30);
        }
        roll = victim.getRandom().nextFloat();
        if (spring > 0 && roll < Math.min(0.6F, 0.18F * spring)) {
            enemy.knockback(0.9F + 0.15F * spring, victim.getX() - enemy.getX(), victim.getZ() - enemy.getZ());
            enemy.hurtMarked = true;
        }
        roll = victim.getRandom().nextFloat();
        if (chem > 0 && roll < Math.min(0.45F, 0.12F * chem) && victim.level() instanceof ServerLevel level) {
            level.sendParticles(ParticleTypes.SNEEZE, victim.getX(), victim.getY() + 1.0, victim.getZ(), 40, 1.4, 0.6, 1.4, 0.02);
            level.playSound(null, victim.blockPosition(), SoundEvents.BREWING_STAND_BREW, SoundSource.PLAYERS, 0.8F, 0.7F);
            for (LivingEntity near : level.getEntitiesOfClass(LivingEntity.class, victim.getBoundingBox().inflate(3.5),
                    e -> e != victim && !(e instanceof Player) && (e.getType().is(ModTags.ZOMBIES) || e == enemy))) {
                near.addEffect(new MobEffectInstance(MobEffects.MOVEMENT_SLOWDOWN, 100, 1), victim);
                near.addEffect(new MobEffectInstance(MobEffects.WEAKNESS, 100, 0), victim);
            }
        }
    }
}
