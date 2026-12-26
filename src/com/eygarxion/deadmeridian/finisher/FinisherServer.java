package com.eygarxion.deadmeridian.finisher;

import com.eygarxion.deadmeridian.compat.Downed;
import com.eygarxion.deadmeridian.network.FinisherCharge;
import com.eygarxion.deadmeridian.network.FinisherStart;
import com.eygarxion.deadmeridian.registry.ModTags;
import net.minecraft.core.BlockPos;
import net.minecraft.core.particles.BlockParticleOption;
import net.minecraft.core.particles.ItemParticleOption;
import net.minecraft.core.particles.ParticleTypes;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.sounds.SoundEvents;
import net.minecraft.sounds.SoundSource;
import net.minecraft.world.entity.EquipmentSlot;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.entity.Mob;
import net.minecraft.world.entity.item.ItemEntity;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.item.Items;
import net.minecraft.world.level.block.Blocks;
import net.minecraft.world.phys.Vec3;
import net.neoforged.bus.api.SubscribeEvent;
import net.neoforged.neoforge.event.entity.living.LivingChangeTargetEvent;
import net.neoforged.neoforge.event.entity.living.LivingDeathEvent;
import net.neoforged.neoforge.event.entity.living.LivingIncomingDamageEvent;
import net.neoforged.neoforge.event.entity.player.PlayerEvent;
import net.neoforged.neoforge.event.level.ExplosionKnockbackEvent;
import net.neoforged.neoforge.event.tick.PlayerTickEvent;
import net.neoforged.neoforge.event.tick.ServerTickEvent;
import net.neoforged.neoforge.network.PacketDistributor;

import java.util.ArrayList;
import java.util.HashMap;
import java.util.HashSet;
import java.util.List;
import java.util.Map;
import java.util.Set;
import java.util.UUID;

public final class FinisherServer {
    private static final double FAR = 6.0;
    private static final double FAIR = 0.9;
    private static final Map<UUID, Run> RUNS = new HashMap<>();
    private static final Set<Integer> VICTIMS = new HashSet<>();
    private static final List<Decoy> DECOYS = new ArrayList<>();

    private FinisherServer() {
    }

    public static boolean active(Player player) {
        return RUNS.containsKey(player.getUUID());
    }

    public static void request(ServerPlayer player, int id) {
        if (active(player) || !player.isAlive() || player.isSpectator() || Downed.is(player)) {
            return;
        }
        if (need(player) > 0) {
            sync(player);
            return;
        }
        if (!(player.level().getEntity(id) instanceof LivingEntity target) || VICTIMS.contains(target.getId()) || !Finishers.usable(player, target)) {
            return;
        }
        byte[] options = Finishers.options(target);
        int first = player.getRandom().nextInt(options.length);
        byte clip = options[first];
        FinisherSpot spot = FinisherSpot.find(player, target, FinisherClips.get(clip));
        for (int i = 1; i < options.length && spot.cost() > FAIR; i++) {
            byte other = options[(first + i) % options.length];
            FinisherSpot found = FinisherSpot.find(player, target, FinisherClips.get(other));
            if (found.cost() < spot.cost() - 0.2) {
                spot = found;
                clip = other;
            }
        }
        begin(player, target, clip, spot);
    }

    private static void begin(ServerPlayer player, LivingEntity target, byte clip, FinisherSpot spot) {
        float yaw = spot.yaw();
        player.setYRot(yaw);
        player.setYHeadRot(yaw);
        player.yBodyRot = yaw;
        boolean hadAi = target instanceof Mob mob && !mob.isNoAi();
        target.stopRiding();
        if (target instanceof Mob mob) {
            mob.setNoAi(true);
            mob.setTarget(null);
        }
        target.moveTo(spot.body().x, spot.body().y, spot.body().z, yaw + 180.0F, 0.0F);
        target.setYHeadRot(yaw + 180.0F);
        target.yBodyRot = yaw + 180.0F;
        target.setDeltaMovement(Vec3.ZERO);
        RUNS.put(player.getUUID(), new Run(target, clip, spot, hadAi));
        VICTIMS.add(target.getId());
        for (Mob mob : player.level().getEntitiesOfClass(Mob.class, player.getBoundingBox().inflate(32.0), m -> m.getTarget() == player)) {
            mob.setTarget(null);
        }
        PacketDistributor.sendToPlayersTrackingEntityAndSelf(player, new FinisherStart(player.getId(), target.getId(), clip,
                spot.stand().x, spot.stand().y, spot.stand().z, yaw, spot.gap(), spot.rise()));
    }

    @SubscribeEvent
    public static void onTick(PlayerTickEvent.Post event) {
        if (!(event.getEntity() instanceof ServerPlayer player)) {
            return;
        }
        Run run = RUNS.get(player.getUUID());
        if (run == null) {
            return;
        }
        run.ticks++;
        LivingEntity target = run.target;
        FinisherClips.Clip clip = run.clip();
        boolean gone = target.isRemoved() || target.level() != player.level();
        boolean lost = gone && !run.struck || !player.isAlive() || player.position().distanceToSqr(run.spot.stand()) > FAR * FAR;
        if (!lost) {
            if (!gone) {
                if (!run.struck) {
                    Vec3 at = run.spot.body().add(run.path(clip.victim(run.ticks)));
                    Vec3 ground = FinisherSpot.onFloor(target.level(), at, run.spot.body().y);
                    target.moveTo(ground.x, ground.y, ground.z, run.spot.yaw() + 180.0F, 0.0F);
                }
                target.setDeltaMovement(Vec3.ZERO);
                if (!target.isAlive() && !run.burst) {
                    target.deathTime = Math.min(target.deathTime, 1);
                }
            }
            for (int i = 0; i < clip.eventTicks.length; i++) {
                if (clip.eventTicks[i] + 1 == run.ticks) {
                    event(player, run, clip.eventTypes[i]);
                }
            }
            for (Mob mob : player.level().getEntitiesOfClass(Mob.class, player.getBoundingBox().inflate(16.0),
                    m -> m != target && m.getTarget() == player)) {
                mob.setTarget(null);
                mob.getNavigation().stop();
            }
        }
        if (lost || run.ticks >= clip.length) {
            finish(player, run);
        }
    }

    private static void event(ServerPlayer player, Run run, byte type) {
        LivingEntity target = run.target;
        if (!(player.level() instanceof ServerLevel level)) {
            return;
        }
        double x = target.getX();
        double y = target.getY() + target.getBbHeight() * 0.6;
        double z = target.getZ();
        switch (type) {
            case FinisherClips.SWING -> level.playSound(null, player.blockPosition(), SoundEvents.PLAYER_ATTACK_SWEEP, SoundSource.PLAYERS, 0.7F,
                    0.75F);
            case FinisherClips.HIT -> {
                level.playSound(null, target.blockPosition(), SoundEvents.PLAYER_ATTACK_STRONG, SoundSource.PLAYERS, 1.0F, 0.85F);
                level.broadcastEntityEvent(target, (byte) 2);
                level.sendParticles(ParticleTypes.CRIT, x, y, z, 8, 0.2, 0.2, 0.2, 0.2);
            }
            case FinisherClips.STOMP -> {
                level.playSound(null, target.blockPosition(), SoundEvents.PLAYER_ATTACK_KNOCKBACK, SoundSource.PLAYERS, 1.0F, 0.6F);
                level.playSound(null, target.blockPosition(), SoundEvents.GENERIC_SMALL_FALL, SoundSource.PLAYERS, 1.0F, 0.6F);
                level.broadcastEntityEvent(target, (byte) 2);
                level.sendParticles(new BlockParticleOption(ParticleTypes.BLOCK, Blocks.REDSTONE_BLOCK.defaultBlockState()), x, target.getY() + 0.2,
                        z, 12, 0.2, 0.05, 0.2, 0.1);
            }
            case FinisherClips.THUD -> {
                level.playSound(null, target.blockPosition(), SoundEvents.GENERIC_BIG_FALL, SoundSource.HOSTILE, 1.0F, 0.8F);
                level.sendParticles(new BlockParticleOption(ParticleTypes.BLOCK, level.getBlockState(target.blockPosition().below())), x,
                        target.getY() + 0.1, z, 18, 0.5, 0.05, 0.5, 0.1);
            }
            case FinisherClips.GRAB -> level.playSound(null, player.blockPosition(), SoundEvents.ARMOR_EQUIP_LEATHER.value(), SoundSource.PLAYERS,
                    1.0F, 0.8F);
            case FinisherClips.CUT -> {
                level.playSound(null, target.blockPosition(), SoundEvents.SLIME_SQUISH, SoundSource.HOSTILE, 1.0F, 0.7F);
                level.playSound(null, target.blockPosition(), SoundEvents.PLAYER_ATTACK_SWEEP, SoundSource.PLAYERS, 0.8F, 1.2F);
                level.sendParticles(ParticleTypes.ITEM_SLIME, x, y, z, 16, 0.3, 0.2, 0.3, 0.15);
            }
            case FinisherClips.STAB -> {
                level.playSound(null, target.blockPosition(), SoundEvents.TRIDENT_HIT, SoundSource.PLAYERS, 1.0F, 0.8F);
                level.broadcastEntityEvent(target, (byte) 2);
            }
            case FinisherClips.THROW -> throwDecoy(level, player, run);
            case FinisherClips.BURST -> {
                run.burst = true;
                target.deathTime = Math.max(target.deathTime, 1);
            }
            case FinisherClips.KILL -> {
                if (!run.struck) {
                    run.struck = true;
                    strike(player, target);
                }
            }
            default -> {
            }
        }
    }

    private static void throwDecoy(ServerLevel level, ServerPlayer player, Run run) {
        Vec3 dir = run.spot.dir();
        Vec3 side = new Vec3(dir.z, 0.0, -dir.x);
        Vec3 hand = player.getEyePosition().add(dir.scale(0.25)).add(side.scale(0.35)).add(0.0, -0.35, 0.0);
        ItemEntity bottle = new ItemEntity(level, hand.x, hand.y, hand.z, new ItemStack(Items.GLASS_BOTTLE));
        bottle.setDeltaMovement(side.scale(0.55).add(dir.scale(0.25)).add(0.0, 0.32, 0.0));
        bottle.makeFakeItem();
        bottle.lifespan = 30;
        level.addFreshEntity(bottle);
        level.playSound(null, player.blockPosition(), SoundEvents.SNOWBALL_THROW, SoundSource.PLAYERS, 1.0F, 0.6F);
        Vec3 landing = player.position().add(side.scale(6.0)).add(dir.scale(2.0));
        DECOYS.add(new Decoy(level, landing, level.getGameTime() + 14));
    }

    @SubscribeEvent
    public static void onServerTick(ServerTickEvent.Post event) {
        DECOYS.removeIf(decoy -> {
            if (decoy.level.getGameTime() < decoy.when) {
                return false;
            }
            decoy.level.playSound(null, BlockPos.containing(decoy.at), SoundEvents.GLASS_BREAK, SoundSource.BLOCKS, 1.2F, 1.0F);
            decoy.level.sendParticles(new ItemParticleOption(ParticleTypes.ITEM, new ItemStack(Items.GLASS_BOTTLE)), decoy.at.x, decoy.at.y + 0.2,
                    decoy.at.z, 10, 0.2, 0.1, 0.2, 0.1);
            return true;
        });
    }

    private static void strike(ServerPlayer player, LivingEntity target) {
        if (target instanceof Mob mob) {
            mob.setNoAi(false);
        }
        target.invulnerableTime = 0;
        target.hurt(player.damageSources().playerAttack(player), Math.max(target.getHealth() + target.getAbsorptionAmount() + 50.0F, 1000.0F));
        ItemStack weapon = player.getMainHandItem();
        if (!weapon.isEmpty()) {
            weapon.hurtAndBreak(1, player, EquipmentSlot.MAINHAND);
        }
        player.getPersistentData().putInt(Finishers.NEED, Finishers.KILLS);
        sync(player);
        if (player.level() instanceof ServerLevel level) {
            level.sendParticles(new BlockParticleOption(ParticleTypes.BLOCK, Blocks.REDSTONE_BLOCK.defaultBlockState()),
                    target.getX(), target.getY() + target.getBbHeight() * 0.7, target.getZ(), 30, 0.25, 0.3, 0.25, 0.15);
            level.playSound(null, target.blockPosition(), SoundEvents.PLAYER_ATTACK_CRIT, SoundSource.PLAYERS, 1.0F, 0.8F);
            level.playSound(null, target.blockPosition(), SoundEvents.ZOMBIE_DEATH, SoundSource.HOSTILE, 0.8F, 0.7F);
        }
    }

    private static void finish(ServerPlayer player, Run run) {
        RUNS.remove(player.getUUID());
        VICTIMS.remove(run.target.getId());
        if (!run.struck && run.target instanceof Mob mob && run.hadAi) {
            mob.setNoAi(false);
        }
    }

    @SubscribeEvent
    public static void onIncoming(LivingIncomingDamageEvent event) {
        if (event.getEntity() instanceof Player player && active(player) && event.getSource().getEntity() instanceof Mob) {
            event.setCanceled(true);
        }
        if (VICTIMS.contains(event.getEntity().getId()) && !(event.getSource().getEntity() instanceof Player)) {
            event.setCanceled(true);
        }
    }

    @SubscribeEvent
    public static void onBlast(ExplosionKnockbackEvent event) {
        if (event.getAffectedEntity() instanceof Player player && active(player)) {
            event.setKnockbackVelocity(Vec3.ZERO);
        }
    }

    @SubscribeEvent
    public static void onTarget(LivingChangeTargetEvent event) {
        if (event.getNewAboutToBeSetTarget() instanceof Player player && active(player)) {
            event.setCanceled(true);
        }
    }

    @SubscribeEvent
    public static void onLogout(PlayerEvent.PlayerLoggedOutEvent event) {
        if (event.getEntity() instanceof ServerPlayer player) {
            Run run = RUNS.get(player.getUUID());
            if (run != null) {
                finish(player, run);
            }
        }
    }

    public static int need(Player player) {
        return player.getPersistentData().getInt(Finishers.NEED);
    }

    private static void sync(ServerPlayer player) {
        PacketDistributor.sendToPlayer(player, new FinisherCharge(need(player)));
    }

    @SubscribeEvent
    public static void onDeath(LivingDeathEvent event) {
        LivingEntity victim = event.getEntity();
        if (VICTIMS.contains(victim.getId()) || !victim.getType().is(ModTags.ZOMBIES)
                || !(event.getSource().getEntity() instanceof ServerPlayer player)) {
            return;
        }
        int need = need(player);
        if (need > 0) {
            player.getPersistentData().putInt(Finishers.NEED, need - 1);
            sync(player);
        }
    }

    @SubscribeEvent
    public static void onClone(PlayerEvent.Clone event) {
        event.getEntity().getPersistentData().putInt(Finishers.NEED, need(event.getOriginal()));
    }

    @SubscribeEvent
    public static void onLogin(PlayerEvent.PlayerLoggedInEvent event) {
        event.getEntity().getPersistentData().remove(Finishers.FREE);
        if (event.getEntity() instanceof ServerPlayer player) {
            sync(player);
        }
    }

    @SubscribeEvent
    public static void onRespawn(PlayerEvent.PlayerRespawnEvent event) {
        if (event.getEntity() instanceof ServerPlayer player) {
            sync(player);
        }
    }

    private record Decoy(ServerLevel level, Vec3 at, long when) {
    }

    private static final class Run {
        final LivingEntity target;
        final byte clip;
        final FinisherSpot spot;
        final boolean hadAi;
        int ticks;
        boolean struck;
        boolean burst;

        Run(LivingEntity target, byte clip, FinisherSpot spot, boolean hadAi) {
            this.target = target;
            this.clip = clip;
            this.spot = spot;
            this.hadAi = hadAi;
        }

        FinisherClips.Clip clip() {
            return FinisherClips.get(clip);
        }

        Vec3 path(float[] step) {
            Vec3 dir = spot.dir();
            return new Vec3(dir.z * step[0] - dir.x * step[1], 0.0, -dir.x * step[0] - dir.z * step[1]);
        }
    }
}
