package com.eygarxion.deadmeridian.world;

import com.eygarxion.deadmeridian.accessory.AccessorySlots;
import com.eygarxion.deadmeridian.effect.InfectionEffect;
import com.eygarxion.deadmeridian.entity.Turned;
import com.eygarxion.deadmeridian.item.BiteGuardItem;
import com.eygarxion.deadmeridian.item.OutfitArmorItem;
import com.eygarxion.deadmeridian.registry.ModAttachments;
import com.eygarxion.deadmeridian.registry.ModAttributes;
import com.eygarxion.deadmeridian.registry.ModEffects;
import com.eygarxion.deadmeridian.registry.ModEntities;
import com.eygarxion.deadmeridian.registry.ModSounds;
import com.eygarxion.deadmeridian.registry.ModTags;
import com.eygarxion.deadmeridian.skill.SkillEffects;
import com.eygarxion.deadmeridian.story.Story;
import net.minecraft.core.registries.Registries;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.sounds.SoundSource;
import net.minecraft.world.Difficulty;
import net.minecraft.world.damagesource.DamageSource;
import net.minecraft.world.effect.MobEffectInstance;
import net.minecraft.world.effect.MobEffects;
import net.minecraft.world.entity.Entity;
import net.minecraft.world.entity.MobSpawnType;
import net.minecraft.world.entity.item.ItemEntity;
import net.minecraft.world.food.FoodData;
import net.minecraft.world.item.Items;
import net.minecraft.world.level.GameRules;
import net.neoforged.bus.api.EventPriority;
import net.neoforged.bus.api.SubscribeEvent;
import net.neoforged.neoforge.event.entity.living.LivingDamageEvent;
import net.neoforged.neoforge.event.entity.living.LivingDeathEvent;
import net.neoforged.neoforge.event.entity.living.LivingDropsEvent;
import net.neoforged.neoforge.event.entity.living.LivingEntityUseItemEvent;
import net.neoforged.neoforge.event.entity.living.MobEffectEvent;
import net.neoforged.neoforge.event.entity.player.PlayerEvent;
import net.neoforged.neoforge.event.tick.PlayerTickEvent;

import java.util.HashMap;
import java.util.HashSet;
import java.util.Map;
import java.util.Set;
import java.util.UUID;
import java.util.WeakHashMap;

public final class InfectionEvents {
    private static final Map<ServerPlayer, Float> LAST_EXHAUSTION = new WeakHashMap<>();
    private static final Set<UUID> PENDING_DEATH = new HashSet<>();

    private InfectionEvents() {
    }

    public static DamageSource damageSource(ServerLevel level) {
        return new DamageSource(level.registryAccess().registryOrThrow(Registries.DAMAGE_TYPE).getHolderOrThrow(ModTags.INFECTION));
    }

    @SubscribeEvent
    public static void onDamage(LivingDamageEvent.Post event) {
        if (!(event.getEntity() instanceof ServerPlayer player) || player.isCreative() || player.hasEffect(ModEffects.INFECTION)
                || Story.has(player, Story.IMMUNE)) {
            return;
        }
        Entity attacker = event.getSource().getDirectEntity();
        if (attacker == null || !attacker.getType().is(ModTags.ZOMBIES) || event.getNewDamage() <= 0.0F) {
            return;
        }
        double chance = StatusConfig.INFECTION_CHANCE.get() * difficultyShare(player.level().getDifficulty()) * GameProfile.infection();
        double cover = 1.0;
        if (OutfitArmorItem.fullSet(player, "hazmat")) {
            cover = 1.0 / 3.0;
        } else if (BiteGuardItem.absorb(player)) {
            cover = StatusConfig.BITE_GUARD_COVER.get();
        }
        if (player.getRandom().nextFloat() < chance * cover
                * SkillEffects.value(player, ModAttributes.INFECTION_CHANCE)) {
            infect(player);
        }
    }

    public static void infect(ServerPlayer player) {
        player.addEffect(new MobEffectInstance(ModEffects.INFECTION, InfectionEffect.DURATION, 0, false, true, true));
        player.serverLevel().playSound(null, player, ModSounds.INFECTED.get(), SoundSource.PLAYERS, 1.0F, 1.0F);
        PlayerVoices.sayLater(player, "infected", 30);
    }

    @SubscribeEvent
    public static void onPlayerTick(PlayerTickEvent.Post event) {
        if (!(event.getEntity() instanceof ServerPlayer player)) {
            return;
        }
        if (PENDING_DEATH.remove(player.getUUID()) && player.isAlive()) {
            player.hurt(damageSource(player.serverLevel()), Float.MAX_VALUE);
            return;
        }
        MobEffectInstance infection = player.getEffect(ModEffects.INFECTION);
        if (infection == null) {
            LAST_EXHAUSTION.remove(player);
            return;
        }
        int left = infection.getDuration();
        if (left <= InfectionEffect.HUNGER_STAGE) {
            doubleHunger(player);
        }
        if (left <= InfectionEffect.BLEED_STAGE && player.tickCount % 100 == 0) {
            player.hurt(damageSource(player.serverLevel()), 1.0F);
            player.serverLevel().playSound(null, player.blockPosition(), ModSounds.INFECTION_HEARTBEAT.get(), SoundSource.PLAYERS, 0.8F, 1.0F);
        }
        if (left <= InfectionEffect.FINAL_STAGE && player.tickCount % 40 == 0 && !player.hasEffect(ModEffects.PAINKILLER)) {
            player.addEffect(new MobEffectInstance(MobEffects.MOVEMENT_SLOWDOWN, 80, 0, false, false, false));
            player.addEffect(new MobEffectInstance(MobEffects.CONFUSION, 220, 0, false, false, false));
        }
    }

    private static void doubleHunger(ServerPlayer player) {
        FoodData food = player.getFoodData();
        float now = food.getExhaustionLevel();
        Float before = LAST_EXHAUSTION.get(player);
        if (before != null && now > before) {
            food.addExhaustion(now - before);
        }
        LAST_EXHAUSTION.put(player, food.getExhaustionLevel());
    }

    @SubscribeEvent
    public static void onAte(LivingEntityUseItemEvent.Finish event) {
        if (!event.getEntity().level().isClientSide && (event.getItem().is(Items.GOLDEN_APPLE) || event.getItem().is(Items.ENCHANTED_GOLDEN_APPLE))
                && event.getEntity().removeEffect(ModEffects.INFECTION) && event.getEntity() instanceof ServerPlayer player) {
            PlayerVoices.say(player, "cured");
        }
    }

    @SubscribeEvent
    public static void onExpired(MobEffectEvent.Expired event) {
        if (event.getEntity() instanceof ServerPlayer player && event.getEffectInstance() != null
                && event.getEffectInstance().is(ModEffects.INFECTION)) {
            PENDING_DEATH.add(player.getUUID());
        }
    }

    @SubscribeEvent
    public static void onDeath(LivingDeathEvent event) {
        if (!(event.getEntity() instanceof ServerPlayer player)) {
            return;
        }
        boolean infected = player.hasEffect(ModEffects.INFECTION) || event.getSource().is(ModTags.INFECTION);
        if (!infected) {
            return;
        }
        TURNED.remove(player.getUUID());
        ServerLevel level = player.serverLevel();
        Turned turned = ModEntities.TURNED.get().create(level);
        if (turned == null) {
            return;
        }
        turned.moveTo(player.getX(), player.getY(), player.getZ(), player.getYRot(), 0.0F);
        turned.finalizeSpawn(level, level.getCurrentDifficultyAt(player.blockPosition()), MobSpawnType.CONVERSION, null);
        turned.copyFrom(player);
        if (!level.addFreshEntity(turned)) {
            return;
        }
        if (!level.getGameRules().getBoolean(GameRules.RULE_KEEPINVENTORY)) {
            turned.wearOnBack(player.getData(ModAttachments.ACCESSORIES).extractItem(AccessorySlots.BACK, 64, false));
        }
        TURNED.put(player.getUUID(), turned);
    }

    @SubscribeEvent(priority = EventPriority.LOW)
    public static void onDrops(LivingDropsEvent event) {
        if (!(event.getEntity() instanceof ServerPlayer player)) {
            return;
        }
        Turned turned = TURNED.remove(player.getUUID());
        if (turned == null || !turned.isAlive()) {
            return;
        }
        for (ItemEntity drop : event.getDrops()) {
            turned.carry(drop.getItem().copy());
        }
        event.getDrops().clear();
        event.setCanceled(true);
    }

    private static final Map<UUID, Turned> TURNED = new HashMap<>();

    private static double difficultyShare(Difficulty difficulty) {
        return switch (difficulty) {
            case EASY -> 8.0 / 15.0;
            case NORMAL -> 0.8;
            default -> 1.0;
        };
    }

    @SubscribeEvent
    public static void onLogout(PlayerEvent.PlayerLoggedOutEvent event) {
        PENDING_DEATH.remove(event.getEntity().getUUID());
        TURNED.remove(event.getEntity().getUUID());
    }
}
