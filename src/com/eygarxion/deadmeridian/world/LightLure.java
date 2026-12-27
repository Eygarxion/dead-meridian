package com.eygarxion.deadmeridian.world;

import com.eygarxion.deadmeridian.registry.ModTags;
import net.minecraft.core.BlockPos;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.util.RandomSource;
import net.minecraft.world.InteractionHand;
import net.minecraft.world.entity.Mob;
import net.minecraft.world.item.BlockItem;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.level.Level;
import net.minecraft.world.level.LightLayer;
import net.minecraft.world.phys.Vec3;
import net.neoforged.bus.api.SubscribeEvent;
import net.neoforged.neoforge.event.tick.PlayerTickEvent;

import java.util.List;

public final class LightLure {
    private static final int INTERVAL = 60;
    private static final int BRIGHT = 11;
    private static final int HELD_LIGHT = 10;
    private static final double OUTDOOR_RANGE = 40.0;
    private static final double INDOOR_RANGE = 18.0;
    private static final double IGNORE_CLOSER = 10.0;
    private static final int MAX_LURED = 4;
    private static final float LURE_CHANCE = 0.4F;

    private LightLure() {
    }

    @SubscribeEvent
    public static void onPlayerTick(PlayerTickEvent.Post event) {
        if (!(event.getEntity() instanceof ServerPlayer player) || (player.tickCount + player.getId()) % INTERVAL != 0) {
            return;
        }
        if (player.isCreative() || player.isSpectator() || !player.isAlive() || Disguise.hidden(player)) {
            return;
        }
        ServerLevel level = player.serverLevel();
        if (level.dimension() != Level.OVERWORLD || level.isDay()) {
            return;
        }
        BlockPos eyes = BlockPos.containing(player.getEyePosition());
        if (level.getBrightness(LightLayer.BLOCK, eyes) < BRIGHT && !holdsLight(player)) {
            return;
        }
        double range = level.canSeeSky(eyes) ? OUTDOOR_RANGE : INDOOR_RANGE;
        Vec3 source = player.position();
        List<Mob> mobs = level.getEntitiesOfClass(Mob.class, player.getBoundingBox().inflate(range, 16.0, range),
                m -> m.isAlive() && m.getTarget() == null && m.getType().is(ModTags.ZOMBIES) && !(m instanceof Noise.Listener)
                        && m.distanceToSqr(source) > IGNORE_CLOSER * IGNORE_CLOSER && Noise.peek(m) == null);
        RandomSource random = level.getRandom();
        int lured = 0;
        for (Mob mob : mobs) {
            if (lured >= MAX_LURED) {
                break;
            }
            if (random.nextFloat() < LURE_CHANCE) {
                Noise.lure(mob, source.add(random.nextGaussian() * 3.0, 0.0, random.nextGaussian() * 3.0));
                lured++;
            }
        }
    }

    private static boolean holdsLight(ServerPlayer player) {
        for (InteractionHand hand : InteractionHand.values()) {
            ItemStack stack = player.getItemInHand(hand);
            if (stack.getItem() instanceof BlockItem item && item.getBlock().defaultBlockState().getLightEmission() >= HELD_LIGHT) {
                return true;
            }
        }
        return false;
    }
}
