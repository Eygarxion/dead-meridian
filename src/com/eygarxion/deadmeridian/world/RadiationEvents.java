package com.eygarxion.deadmeridian.world;

import com.eygarxion.deadmeridian.item.OutfitArmorItem;
import com.eygarxion.deadmeridian.network.RadiationReading;
import com.eygarxion.deadmeridian.registry.ModAttachments;
import com.eygarxion.deadmeridian.registry.ModAttributes;
import com.eygarxion.deadmeridian.registry.ModEffects;
import com.eygarxion.deadmeridian.registry.ModItems;
import com.eygarxion.deadmeridian.registry.ModTags;
import com.eygarxion.deadmeridian.skill.SkillEffects;
import com.eygarxion.deadmeridian.world.structure.FlatJigsawStructure;
import net.minecraft.core.BlockPos;
import net.minecraft.core.Registry;
import net.minecraft.core.registries.Registries;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.world.effect.MobEffectInstance;
import net.minecraft.world.effect.MobEffects;
import net.minecraft.world.level.levelgen.structure.Structure;
import net.neoforged.bus.api.SubscribeEvent;
import net.neoforged.neoforge.event.tick.PlayerTickEvent;
import net.neoforged.neoforge.network.PacketDistributor;

import java.util.HashMap;
import java.util.Map;

public final class RadiationEvents {
    private static final int[] STAGES = {60, 105, 150, 270};
    private static final int EFFECT_TICKS = 600;
    private static final int[] CAP = {-1, 1, 3, 4};
    private static final float[] DOSE = {0.18F, 140_000.0F, 720_000.0F, 2_200_000.0F};
    private static Registry<Structure> tierSource;
    private static Map<Structure, Integer> tiers = Map.of();

    private RadiationEvents() {
    }

    public static int zoneTier(ServerLevel level, BlockPos pos) {
        int tier = 0;
        for (Map.Entry<Structure, Integer> entry : structureTiers(level.registryAccess().registryOrThrow(Registries.STRUCTURE)).entrySet()) {
            if (entry.getValue() > tier && inside(level, pos, entry.getKey())) {
                tier = entry.getValue();
            }
        }
        return tier;
    }

    private static boolean inside(ServerLevel level, BlockPos pos, Structure structure) {
        boolean buried = structure instanceof FlatJigsawStructure flat
                && flat.profile().filter(p -> p.boss().isEmpty() && p.surfaceExtent() < p.extent()).isPresent();
        return (buried ? level.structureManager().getStructureWithPieceAt(pos, structure) : level.structureManager().getStructureAt(pos, structure))
                .isValid();
    }

    private static synchronized Map<Structure, Integer> structureTiers(Registry<Structure> structures) {
        if (tierSource != structures) {
            Map<Structure, Integer> found = new HashMap<>();
            for (Structure structure : structures) {
                if (structure instanceof FlatJigsawStructure flat && flat.profile().isPresent() && flat.profile().get().radiation() > 0) {
                    found.put(structure, flat.profile().get().radiation());
                }
            }
            tiers = found;
            tierSource = structures;
        }
        return tiers;
    }

    private static int stage(int seconds) {
        int stage = 0;
        while (stage < STAGES.length && seconds >= STAGES[stage]) {
            stage++;
        }
        return stage;
    }

    private static float doseRate(ServerPlayer player, int tier) {
        return DOSE[tier] * (0.85F + player.getRandom().nextFloat() * 0.3F);
    }

    @SubscribeEvent
    public static void onPlayerTick(PlayerTickEvent.Post event) {
        if (!(event.getEntity() instanceof ServerPlayer player) || player.tickCount % 20 != 0) {
            return;
        }
        int tier = zoneTier(player.serverLevel(), player.blockPosition());
        boolean zone = tier > 0;
        boolean shielded = OutfitArmorItem.fullSet(player, "hazmat");
        if (player.getData(ModAttachments.ACCESSORIES).has(ModItems.GEIGER_COUNTER.get())) {
            PacketDistributor.sendToPlayer(player, new RadiationReading(doseRate(player, shielded ? 0 : tier), shielded));
        }
        if (player.isCreative() || player.isSpectator()) {
            return;
        }
        int exposure = player.getData(ModAttachments.EXPOSURE);
        if (zone && !shielded) {
            int limit = CAP[tier] < STAGES.length ? STAGES[CAP[tier]] : Integer.MAX_VALUE;
            double intake = SkillEffects.value(player, ModAttributes.RADIATION_INTAKE)
                    * (player.hasEffect(ModEffects.IODINE) ? StatusConfig.IODINE_INTAKE.get() : 1.0);
            if (exposure < limit && player.getRandom().nextDouble() < intake) {
                player.setData(ModAttachments.EXPOSURE, ++exposure);
            }
            int stage = stage(exposure - 1);
            player.addEffect(new MobEffectInstance(ModEffects.RADIATION, EFFECT_TICKS, stage, false, true, true));
            if (stage == 4) {
                player.hurt(ModTags.damage(player.level(), ModTags.RADIATION), Float.MAX_VALUE);
                return;
            }
            if (stage >= 2 && exposure % 2 == 0) {
                player.hurt(ModTags.damage(player.level(), ModTags.RADIATION), stage == 2 ? 1.0F : 4.0F);
            }
        } else if (exposure > 0 && !player.hasEffect(ModEffects.RADIATION)) {
            player.setData(ModAttachments.EXPOSURE, 0);
        }
        MobEffectInstance radiation = player.getEffect(ModEffects.RADIATION);
        if (radiation != null) {
            sicken(player, radiation.getAmplifier());
        }
    }

    public static void irradiate(ServerPlayer player, int seconds) {
        if (player.isCreative() || player.isSpectator() || OutfitArmorItem.fullSet(player, "hazmat")) {
            return;
        }
        int exposure = player.getData(ModAttachments.EXPOSURE) + seconds;
        player.setData(ModAttachments.EXPOSURE, exposure);
        player.addEffect(new MobEffectInstance(ModEffects.RADIATION, EFFECT_TICKS, Math.min(3, stage(exposure)), false, true, true));
    }

    public static void surge(ServerPlayer player) {
        if (player.isCreative() || player.isSpectator()) {
            return;
        }
        MobEffectInstance current = player.getEffect(ModEffects.RADIATION);
        int level = current == null ? 0 : Math.min(3, current.getAmplifier() + 1);
        int exposure = Math.max(player.getData(ModAttachments.EXPOSURE), level == 0 ? 1 : STAGES[level - 1]);
        player.setData(ModAttachments.EXPOSURE, exposure);
        player.addEffect(new MobEffectInstance(ModEffects.RADIATION, EFFECT_TICKS, Math.max(level, Math.min(3, stage(exposure))), false, true, true));
    }

    public static void treat(ServerPlayer player) {
        MobEffectInstance current = player.getEffect(ModEffects.RADIATION);
        int exposure = player.getData(ModAttachments.EXPOSURE);
        int level = current != null ? current.getAmplifier() : exposure > 0 ? stage(exposure - 1) : -1;
        int target = level - StatusConfig.IODINE_LEVELS.get();
        player.removeEffect(ModEffects.RADIATION);
        if (target < 0) {
            player.setData(ModAttachments.EXPOSURE, 0);
        } else {
            player.setData(ModAttachments.EXPOSURE, Math.min(exposure, STAGES[target]));
            player.addEffect(new MobEffectInstance(ModEffects.RADIATION, EFFECT_TICKS, target, false, true, true));
        }
        int seconds = StatusConfig.IODINE_SECONDS.get();
        if (seconds > 0) {
            player.addEffect(new MobEffectInstance(ModEffects.IODINE, seconds * 20, 0, false, true, true));
        }
    }

    private static void sicken(ServerPlayer player, int stage) {
        boolean eased = player.hasEffect(ModEffects.PAINKILLER);
        if (stage >= 1) {
            if (!eased) {
                player.addEffect(new MobEffectInstance(MobEffects.CONFUSION, 120, 0, false, false, false));
            }
            player.addEffect(new MobEffectInstance(MobEffects.BLINDNESS, 50, 0, false, false, false));
            return;
        }
        if (!eased && player.getRandom().nextInt(15) == 0) {
            player.addEffect(new MobEffectInstance(MobEffects.CONFUSION, 140, 0, false, false, false));
        }
        if (player.getRandom().nextInt(25) == 0) {
            player.addEffect(new MobEffectInstance(MobEffects.BLINDNESS, 30, 0, false, false, false));
        }
    }
}
