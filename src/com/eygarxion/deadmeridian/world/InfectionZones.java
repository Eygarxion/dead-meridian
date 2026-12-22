package com.eygarxion.deadmeridian.world;

import com.eygarxion.deadmeridian.DeadMeridian;
import com.eygarxion.deadmeridian.item.OutfitArmorItem;
import com.eygarxion.deadmeridian.registry.ModAttributes;
import com.eygarxion.deadmeridian.registry.ModEffects;
import com.eygarxion.deadmeridian.registry.ModTags;
import com.eygarxion.deadmeridian.skill.SkillEffects;
import com.eygarxion.deadmeridian.story.Story;
import net.minecraft.core.BlockPos;
import net.minecraft.core.registries.Registries;
import net.minecraft.resources.ResourceKey;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.world.level.levelgen.structure.Structure;
import net.neoforged.bus.api.SubscribeEvent;
import net.neoforged.neoforge.event.entity.player.PlayerEvent;
import net.neoforged.neoforge.event.tick.PlayerTickEvent;
import java.util.HashMap;
import java.util.Map;
import java.util.UUID;


public final class InfectionZones {
    public static final ResourceKey<Structure> HATCHERY = ResourceKey.create(Registries.STRUCTURE, DeadMeridian.id("hatchery"));
    public static final int GRACE_SECONDS = 12;
    public static final int REACH = 2;
    public static final int DEPTH = 3;
    public static final int DENSITY = 8;

    private static final Map<UUID, Integer> EXPOSURE = new HashMap<>();

    private InfectionZones() {
    }

    public static boolean inside(ServerLevel level, BlockPos pos) {
        Structure hatchery = level.registryAccess().registryOrThrow(Registries.STRUCTURE).get(HATCHERY);
        if (hatchery == null || !level.structureManager().getStructureAt(pos, hatchery).isValid()) {
            return false;
        }
        BlockPos.MutableBlockPos at = new BlockPos.MutableBlockPos();
        int found = 0;
        for (int dy = 0; dy >= -DEPTH; dy--) {
            for (int dx = -REACH; dx <= REACH; dx++) {
                for (int dz = -REACH; dz <= REACH; dz++) {
                    at.set(pos.getX() + dx, pos.getY() + dy, pos.getZ() + dz);
                    if (level.getBlockState(at).is(ModTags.INFECTION_SOURCE)) {
                        found++;
                    }
                }
            }
        }
        return found >= DENSITY;
    }

    @SubscribeEvent
    public static void onPlayerTick(PlayerTickEvent.Post event) {
        if (!(event.getEntity() instanceof ServerPlayer player) || player.tickCount % 20 != 11) {
            return;
        }
        UUID id = player.getUUID();
        if (player.isCreative() || player.isSpectator() || player.hasEffect(ModEffects.INFECTION) || Story.has(player, Story.IMMUNE)
                || !inside(player.serverLevel(), player.blockPosition())) {
            EXPOSURE.computeIfPresent(id, (key, value) -> value > 1 ? value - 1 : null);
            return;
        }
        int seconds = EXPOSURE.merge(id, 1, Integer::sum);
        double grace = GRACE_SECONDS * (OutfitArmorItem.fullSet(player, "hazmat") ? 3.0 : 1.0)
                / Math.max(0.1, SkillEffects.value(player, ModAttributes.INFECTION_CHANCE));
        if (seconds >= grace) {
            EXPOSURE.remove(id);
            InfectionEvents.infect(player);
        }
    }

    @SubscribeEvent
    public static void onLogout(PlayerEvent.PlayerLoggedOutEvent event) {
        EXPOSURE.remove(event.getEntity().getUUID());
    }
}
