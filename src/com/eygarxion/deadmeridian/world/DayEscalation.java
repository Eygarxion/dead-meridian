package com.eygarxion.deadmeridian.world;

import com.eygarxion.deadmeridian.DeadMeridian;
import com.eygarxion.deadmeridian.entity.Abomination;
import com.eygarxion.deadmeridian.entity.Bulwark;
import com.eygarxion.deadmeridian.entity.Drifter;
import com.eygarxion.deadmeridian.entity.Meltdown;
import com.eygarxion.deadmeridian.entity.StoryBoss;
import com.eygarxion.deadmeridian.registry.ModTags;
import com.eygarxion.deadmeridian.world.population.PopulationConfig;
import com.eygarxion.deadmeridian.world.population.Populations;
import net.minecraft.ChatFormatting;
import net.minecraft.core.Holder;
import net.minecraft.network.chat.Component;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.world.entity.Entity;
import net.minecraft.world.entity.Mob;
import net.minecraft.world.entity.ai.attributes.Attribute;
import net.minecraft.world.entity.ai.attributes.AttributeInstance;
import net.minecraft.world.entity.ai.attributes.AttributeModifier;
import net.minecraft.world.entity.ai.attributes.Attributes;
import net.minecraft.world.level.Level;
import net.neoforged.bus.api.SubscribeEvent;
import net.neoforged.neoforge.event.entity.EntityJoinLevelEvent;
import net.neoforged.neoforge.event.tick.LevelTickEvent;


public final class DayEscalation {
    private static final int STEP = 10;
    private static final long DUSK = 13000L;
    private static final ResourceLocation HEALTH = DeadMeridian.id("day_health");
    private static final ResourceLocation DAMAGE = DeadMeridian.id("day_damage");
    private static final ResourceLocation FOLLOW = DeadMeridian.id("day_follow");
    private static final ResourceLocation STURDY = DeadMeridian.id("day_sturdy");

    private DayEscalation() {
    }

    public static int day(Level level) {
        return (int) (level.getDayTime() / 24000L);
    }

    public static float factor(Level level) {
        return Math.min(1.0F, (float) day(level) / PopulationConfig.FULL_DAY.get());
    }

    public static double curve(Level level) {
        double t = factor(level);
        return t * t * (3 - 2 * t);
    }

    public static double density(Level level) {
        double start = PopulationConfig.START_DENSITY.get();
        return (start + (PopulationConfig.MAX_DENSITY.get() - start) * curve(level)) * GameProfile.density();
    }

    public static double specialChance(Level level) {
        double start = PopulationConfig.START_SPECIALS.get();
        return start + (PopulationConfig.MAX_SPECIALS.get() - start) * curve(level);
    }

    @SubscribeEvent
    public static void onJoin(EntityJoinLevelEvent event) {
        Entity entity = event.getEntity();
        if (event.loadedFromDisk() || event.getLevel().isClientSide() || !(entity instanceof Mob mob) || !mob.getType().is(ModTags.ZOMBIES)) {
            return;
        }
        if (mob instanceof Abomination || mob instanceof Bulwark || mob instanceof Drifter || mob instanceof Meltdown || mob instanceof StoryBoss
                || mob.getPersistentData().getBoolean(Populations.FIXED)) {
            return;
        }
        float f = Threat.near(mob.level(), mob.position());
        if (f <= 0.0F) {
            return;
        }
        boost(mob, Attributes.MAX_HEALTH, HEALTH, ProgressionConfig.ZOMBIE_HEALTH.get() * f, AttributeModifier.Operation.ADD_MULTIPLIED_BASE);
        boost(mob, Attributes.ATTACK_DAMAGE, DAMAGE, ProgressionConfig.ZOMBIE_DAMAGE.get() * f, AttributeModifier.Operation.ADD_MULTIPLIED_BASE);
        boost(mob, Attributes.FOLLOW_RANGE, FOLLOW, ProgressionConfig.ZOMBIE_FOLLOW.get() * f, AttributeModifier.Operation.ADD_MULTIPLIED_BASE);
        boost(mob, Attributes.KNOCKBACK_RESISTANCE, STURDY, 0.2 * f, AttributeModifier.Operation.ADD_VALUE);
        mob.setHealth(mob.getMaxHealth());
    }

    private static void boost(Mob mob, Holder<Attribute> attribute, ResourceLocation id, double amount, AttributeModifier.Operation operation) {
        AttributeInstance instance = mob.getAttribute(attribute);
        if (instance != null && !instance.hasModifier(id)) {
            instance.addPermanentModifier(new AttributeModifier(id, amount, operation));
        }
    }

    @SubscribeEvent
    public static void onLevelTick(LevelTickEvent.Post event) {
        if (!(event.getLevel() instanceof ServerLevel level) || level.dimension() != Level.OVERWORLD || level.getDayTime() % 24000L != DUSK) {
            return;
        }
        int day = day(level);
        int full = PopulationConfig.FULL_DAY.get();
        if (day > 0 && day % STEP == 0 && day <= full) {
            Component message = Component.translatable(day < full ? "message.deadmeridian.escalation" : "message.deadmeridian.escalation.max", day + 1)
                    .withStyle(ChatFormatting.DARK_RED);
            level.players().forEach(player -> player.sendSystemMessage(message));
        }
    }
}
