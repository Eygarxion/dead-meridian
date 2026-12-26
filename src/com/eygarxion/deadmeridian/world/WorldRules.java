package com.eygarxion.deadmeridian.world;

import com.eygarxion.deadmeridian.compat.ZombieGuns;
import com.eygarxion.deadmeridian.entity.Abomination;
import com.eygarxion.deadmeridian.entity.Bandit;
import com.eygarxion.deadmeridian.entity.Bulwark;
import com.eygarxion.deadmeridian.entity.Drifter;
import com.eygarxion.deadmeridian.entity.Meltdown;
import com.eygarxion.deadmeridian.entity.Prowler;
import com.eygarxion.deadmeridian.entity.Screamer;
import com.eygarxion.deadmeridian.entity.Soldier;
import com.eygarxion.deadmeridian.entity.StoryBoss;
import com.eygarxion.deadmeridian.entity.Survivor;
import com.eygarxion.deadmeridian.entity.goal.BossBreachGoal;
import com.eygarxion.deadmeridian.entity.goal.BreakObstacleGoal;
import com.eygarxion.deadmeridian.entity.goal.FollowBloodGoal;
import com.eygarxion.deadmeridian.entity.goal.InvestigateNoiseGoal;
import com.eygarxion.deadmeridian.entity.goal.PileUpGoal;
import com.eygarxion.deadmeridian.entity.goal.SenseHiddenPlayerGoal;
import com.eygarxion.deadmeridian.entity.goal.ThrowMolotovGoal;
import com.eygarxion.deadmeridian.entity.goal.TunnelGoal;
import com.eygarxion.deadmeridian.registry.ModTags;
import net.minecraft.world.damagesource.DamageSource;
import net.minecraft.world.entity.Entity;
import net.minecraft.world.entity.EntityType;
import net.minecraft.world.entity.EquipmentSlot;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.entity.Mob;
import net.minecraft.world.entity.MobSpawnType;
import net.minecraft.world.entity.PathfinderMob;
import net.minecraft.world.entity.ai.goal.target.NearestAttackableTargetGoal;
import net.minecraft.world.entity.ai.navigation.GroundPathNavigation;
import net.minecraft.world.entity.animal.Chicken;
import net.minecraft.world.entity.animal.IronGolem;
import net.minecraft.world.entity.animal.horse.SkeletonHorse;
import net.minecraft.world.entity.animal.horse.TraderLlama;
import net.minecraft.world.entity.monster.AbstractIllager;
import net.minecraft.world.entity.monster.Drowned;
import net.minecraft.world.entity.monster.Phantom;
import net.minecraft.world.entity.monster.Ravager;
import net.minecraft.world.entity.monster.Zombie;
import net.minecraft.world.entity.npc.AbstractVillager;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.item.Items;
import net.minecraft.world.level.Level;
import net.minecraft.world.level.pathfinder.PathType;
import net.neoforged.bus.api.SubscribeEvent;
import net.neoforged.fml.ModList;
import net.neoforged.neoforge.event.entity.EntityJoinLevelEvent;
import net.neoforged.neoforge.event.entity.EntityTravelToDimensionEvent;
import net.neoforged.neoforge.event.entity.living.FinalizeSpawnEvent;
import net.neoforged.neoforge.event.entity.living.LivingIncomingDamageEvent;
import net.neoforged.neoforge.event.level.BlockEvent;
import net.neoforged.neoforge.event.tick.EntityTickEvent;

public final class WorldRules {
    private static final String DIGGER = "deadmeridian_digger";
    private static final float DIGGER_CHANCE = 0.25F;
    private static final String SKIP_DIG_ANIMATION = "ts.sa.verified";
    private static final double DROWNED_AREA = 64.0;
    private static final int DROWNED_LIMIT = 8;
    private static final float BANDIT_GUN_VS_PLAYER = 0.6F;
    private static final float BANDIT_GUN_VS_MOB = 0.35F;
    private static final float SOLDIER_GUN_VS_PLAYER = 0.85F;
    private static final float SOLDIER_GUN_VS_MOB = 0.7F;

    private WorldRules() {
    }

    @SubscribeEvent
    public static void onFinalizeSpawn(FinalizeSpawnEvent event) {
        MobSpawnType type = event.getSpawnType();
        if (type == MobSpawnType.SPAWN_EGG || type == MobSpawnType.COMMAND || type == MobSpawnType.DISPENSER) {
            event.getEntity().addTag(SKIP_DIG_ANIMATION);
        }
        if (type == MobSpawnType.NATURAL && event.getEntity().getType() == EntityType.DROWNED
                && event.getLevel().getEntitiesOfClass(Drowned.class, event.getEntity().getBoundingBox().inflate(DROWNED_AREA))
                .size() > DROWNED_LIMIT) {
            event.setSpawnCancelled(true);
        }
    }

    @SubscribeEvent
    public static void onPortal(BlockEvent.PortalSpawnEvent event) {
        event.setCanceled(true);
    }

    @SubscribeEvent
    public static void onTravel(EntityTravelToDimensionEvent event) {
        if (event.getDimension() == Level.NETHER || event.getDimension() == Level.END) {
            event.setCanceled(true);
        }
    }

    @SubscribeEvent
    public static void onIncomingDamage(LivingIncomingDamageEvent event) {
        DamageSource source = event.getSource();
        if (source.is(ModTags.GUN_BULLETS) && event.getEntity().getType().is(ModTags.BOSSES)) {
            event.setAmount(event.getAmount() * ProgressionConfig.BOSS_BULLET_DAMAGE.get().floatValue());
        }
        if (source.getEntity() instanceof Survivor && (event.getEntity() instanceof Player || event.getEntity() instanceof Survivor)) {
            event.setCanceled(true);
            return;
        }
        if (source.getEntity() instanceof Soldier soldier) {
            LivingEntity victim = event.getEntity();
            if (victim instanceof Soldier || victim instanceof Survivor || victim instanceof Player player && !soldier.enemy(player.getUUID())) {
                event.setCanceled(true);
                return;
            }
            if (source.getDirectEntity() != soldier) {
                event.setAmount(event.getAmount() * (victim instanceof Player ? SOLDIER_GUN_VS_PLAYER : SOLDIER_GUN_VS_MOB));
            }
            return;
        }
        if (source.getEntity() instanceof Survivor && event.getEntity() instanceof Soldier) {
            event.setCanceled(true);
            return;
        }
        if (source.getEntity() instanceof Bandit bandit && event.getEntity() instanceof Bandit other && bandit.sameSide(other)) {
            event.setCanceled(true);
            return;
        }
        if (source.getEntity() instanceof Bandit && source.getDirectEntity() != source.getEntity()) {
            event.setAmount(event.getAmount() * (event.getEntity() instanceof Player ? BANDIT_GUN_VS_PLAYER : BANDIT_GUN_VS_MOB));
        }
    }

    @SubscribeEvent
    public static void onMobTick(EntityTickEvent.Post event) {
        if (event.getEntity() instanceof Mob mob && !mob.level().isClientSide && mob.getType().is(ModTags.CLIMBERS)) {
            PileUpGoal.settle(mob);
        }
    }

    @SubscribeEvent
    public static void onJoin(EntityJoinLevelEvent event) {
        if (event.getLevel().isClientSide()) {
            return;
        }
        Entity entity = event.getEntity();
        if (entity instanceof AbstractVillager || entity instanceof TraderLlama
                || entity instanceof IronGolem && !((IronGolem) entity).isPlayerCreated()) {
            event.setCanceled(true);
            return;
        }
        if (entity instanceof AbstractIllager || entity instanceof Ravager) {
            event.setCanceled(true);
            return;
        }
        if (entity instanceof SkeletonHorse horse && horse.isTrap()) {
            event.setCanceled(true);
            return;
        }
        if (entity instanceof Phantom && !event.loadedFromDisk() && event.getLevel().dimension() == Level.OVERWORLD) {
            event.setCanceled(true);
            return;
        }
        if (entity instanceof Zombie zombie) {
            zombie.setPathfindingMalus(PathType.DAMAGE_OTHER, 0.0F);
            zombie.setPathfindingMalus(PathType.DANGER_OTHER, 0.0F);
        }
        if (entity instanceof Zombie zombie && (zombie.getType() == EntityType.ZOMBIE || zombie.getType() == EntityType.HUSK)) {
            if (!event.loadedFromDisk() && zombie.getY() < TunnelGoal.CEILING && zombie.getMainHandItem().isEmpty()
                    && zombie.getRandom().nextFloat() < DIGGER_CHANCE) {
                boolean iron = zombie.getRandom().nextFloat() < 0.3F;
                zombie.setItemSlot(EquipmentSlot.MAINHAND, new ItemStack(iron ? Items.IRON_PICKAXE : Items.STONE_PICKAXE));
                zombie.setDropChance(EquipmentSlot.MAINHAND, 0.08F);
                zombie.getPersistentData().putBoolean(DIGGER, true);
            }
            if (zombie.getPersistentData().getBoolean(DIGGER)) {
                zombie.goalSelector.addGoal(1, new TunnelGoal(zombie));
            }
        }
        if (entity instanceof Zombie zombie && zombie.getType() == EntityType.ZOMBIE) {
            zombie.goalSelector.addGoal(3, new ThrowMolotovGoal(zombie));
            if (ModList.get().isLoaded("tacz") && GameProfile.on(GameProfile.TACZ_NPC_GUNS)) {
                ZombieGuns.addGoal(zombie);
            }
        }
        if (entity instanceof Zombie zombie) {
            if (zombie.isBaby()) {
                zombie.setBaby(false);
            }
            if (zombie.getVehicle() instanceof Chicken chicken) {
                zombie.stopRiding();
                chicken.discard();
            }
        }
        if (entity instanceof PathfinderMob mob && mob.getType().is(ModTags.ZOMBIES)) {
            mob.targetSelector.addGoal(2, new NearestAttackableTargetGoal<>(mob, LivingEntity.class, 10, true, false,
                    target -> target instanceof Bandit || target instanceof Survivor));
            mob.goalSelector.addGoal(4, new FollowBloodGoal(mob, 1.0));
            mob.goalSelector.addGoal(5, new InvestigateNoiseGoal(mob, 1.0));
            mob.setPathfindingMalus(PathType.WATER, 16.0F);
            mob.setPathfindingMalus(PathType.WATER_BORDER, 6.0F);
            if (!(mob instanceof Screamer)) {
                mob.targetSelector.addGoal(4, new SenseHiddenPlayerGoal(mob));
            }
            if (mob.getType().is(ModTags.CLIMBERS)) {
                mob.goalSelector.addGoal(2, new PileUpGoal(mob));
            }
            if (mob.getNavigation() instanceof GroundPathNavigation navigation && !(mob instanceof Prowler)) {
                navigation.setCanOpenDoors(true);
                mob.goalSelector.addGoal(1, new BreakObstacleGoal(mob));
                if (mob instanceof Abomination || mob instanceof Bulwark || mob instanceof Drifter || mob instanceof Meltdown
                        || mob instanceof StoryBoss) {
                    mob.goalSelector.addGoal(1, new BossBreachGoal(mob));
                }
            }
        }
    }
}
