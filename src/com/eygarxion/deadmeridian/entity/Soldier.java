package com.eygarxion.deadmeridian.entity;

import com.eygarxion.deadmeridian.compat.BanditGuns;
import com.eygarxion.deadmeridian.entity.goal.BanditFollowLeaderGoal;
import com.eygarxion.deadmeridian.entity.goal.BanditMeleeGoal;
import com.eygarxion.deadmeridian.entity.goal.GateGoal;
import com.eygarxion.deadmeridian.entity.goal.SentryGoal;
import com.eygarxion.deadmeridian.entity.goal.SoldierPatrolGoal;
import com.eygarxion.deadmeridian.registry.ModArmor;
import com.eygarxion.deadmeridian.registry.ModTags;
import com.eygarxion.deadmeridian.registry.ModWeapons;
import com.eygarxion.deadmeridian.world.GameProfile;
import com.eygarxion.deadmeridian.world.SafeZones;
import net.minecraft.core.BlockPos;
import net.minecraft.nbt.CompoundTag;
import net.minecraft.nbt.ListTag;
import net.minecraft.nbt.NbtUtils;
import net.minecraft.nbt.Tag;
import net.minecraft.network.chat.Component;
import net.minecraft.network.syncher.EntityDataAccessor;
import net.minecraft.network.syncher.EntityDataSerializers;
import net.minecraft.network.syncher.SynchedEntityData;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.util.RandomSource;
import net.minecraft.world.DifficultyInstance;
import net.minecraft.world.InteractionHand;
import net.minecraft.world.InteractionResult;
import net.minecraft.world.damagesource.DamageSource;
import net.minecraft.world.entity.Entity;
import net.minecraft.world.entity.EntityType;
import net.minecraft.world.entity.EquipmentSlot;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.entity.Mob;
import net.minecraft.world.entity.MobSpawnType;
import net.minecraft.world.entity.SpawnGroupData;
import net.minecraft.world.entity.ai.attributes.AttributeSupplier;
import net.minecraft.world.entity.ai.attributes.Attributes;
import net.minecraft.world.entity.ai.goal.FloatGoal;
import net.minecraft.world.entity.ai.goal.LookAtPlayerGoal;
import net.minecraft.world.entity.ai.goal.MoveTowardsRestrictionGoal;
import net.minecraft.world.entity.ai.goal.OpenDoorGoal;
import net.minecraft.world.entity.ai.goal.RandomLookAroundGoal;
import net.minecraft.world.entity.ai.goal.target.HurtByTargetGoal;
import net.minecraft.world.entity.ai.goal.target.NearestAttackableTargetGoal;
import net.minecraft.world.entity.monster.Monster;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.level.Level;
import net.minecraft.world.level.ServerLevelAccessor;
import net.neoforged.fml.ModList;

import java.util.ArrayList;
import java.util.HashSet;
import java.util.List;
import java.util.Set;
import java.util.UUID;

public class Soldier extends Bandit {
    private static final double CHASE = 22.0;
    public static final int DESERT = 0;
    public static final int FOREST = 1;
    public static final int NIGHT = 2;
    public static final int VOICES = 3;
    private static final String[] CAMOS = {"desert", "forest", "night"};
    private static final String[] GUNS = {"m4a1", "hk416d", "scar_l", "m4a1"};
    private static final String[] SURNAMES = {"Yılmaz", "Kaya", "Demir", "Şahin", "Çelik", "Aydın", "Öztürk", "Arslan", "Doğan", "Koç",
            "Kurt", "Polat", "Tekin", "Bulut", "Keskin", "Miller", "Hayes", "Carter", "Brooks", "Walsh", "Reyes", "Turner", "Price"};
    private static final boolean TACZ_LOADED = ModList.get().isLoaded("tacz");

    private static boolean tacz() {
        return TACZ_LOADED && GameProfile.on(GameProfile.TACZ_NPC_GUNS);
    }

    private static final EntityDataAccessor<Integer> CAMO = SynchedEntityData.defineId(Soldier.class, EntityDataSerializers.INT);

    private final Set<UUID> enemies = new HashSet<>();
    private final List<BlockPos> route = new ArrayList<>();
    private int waypoint;
    private BlockPos post;
    private int postRadius;
    private boolean sentry;
    private float watchYaw;
    private int chatCooldown;
    private UUID lastListener;
    private long hostileLine;

    public Soldier(EntityType<? extends Soldier> type, Level level) {
        super(type, level);
        xpReward = 15;
    }

    public static AttributeSupplier.Builder createAttributes() {
        return Monster.createMonsterAttributes()
                .add(Attributes.MAX_HEALTH, 20.0)
                .add(Attributes.MOVEMENT_SPEED, 0.31)
                .add(Attributes.ATTACK_DAMAGE, 5.0)
                .add(Attributes.FOLLOW_RANGE, 48.0)
                .add(Attributes.KNOCKBACK_RESISTANCE, 0.2);
    }

    @Override
    protected void defineSynchedData(SynchedEntityData.Builder builder) {
        super.defineSynchedData(builder);
        builder.define(CAMO, FOREST);
    }

    @Override
    protected void registerGoals() {
        goalSelector.addGoal(0, new FloatGoal(this));
        goalSelector.addGoal(1, new OpenDoorGoal(this, true));
        goalSelector.addGoal(2, new GateGoal(this));
        if (tacz()) {
            BanditGuns.addGoal(this, 2);
        }
        goalSelector.addGoal(3, new BanditMeleeGoal(this));
        goalSelector.addGoal(4, new MoveTowardsRestrictionGoal(this, 1.0));
        goalSelector.addGoal(4, new BanditFollowLeaderGoal(this));
        goalSelector.addGoal(5, new SentryGoal(this));
        goalSelector.addGoal(5, new SoldierPatrolGoal(this));
        goalSelector.addGoal(7, new LookAtPlayerGoal(this, Player.class, 10.0F));
        goalSelector.addGoal(8, new RandomLookAroundGoal(this));
        targetSelector.addGoal(1, new HurtByTargetGoal(this, Soldier.class, Survivor.class).setAlertOthers(Soldier.class));
        targetSelector.addGoal(2, new NearestAttackableTargetGoal<>(this, Player.class, 10, true, false, p -> enemy(p.getUUID())));
        targetSelector.addGoal(2, new NearestAttackableTargetGoal<>(this, Bandit.class, 10, true, false, b -> !(b instanceof Soldier)));
        targetSelector.addGoal(3, new NearestAttackableTargetGoal<>(this, Mob.class, 10, true, false, mob -> mob.getType().is(ModTags.ZOMBIES)));
    }

    @Override
    public int faction() {
        return 1;
    }

    @Override
    public String profile() {
        return "soldier";
    }

    @Override
    public int voiceCount() {
        return VOICES;
    }

    @Override
    protected boolean camps() {
        return false;
    }

    @Override
    public float spread() {
        return 0.5F;
    }

    @Override
    public int burstPause() {
        return 46;
    }

    @Override
    public int burstSize(RandomSource random) {
        return 2 + random.nextInt(3);
    }

    @Override
    public double engageRange() {
        return 34.0;
    }

    @Override
    public boolean mayChase(LivingEntity target) {
        if (post == null) {
            return true;
        }
        if (level() instanceof ServerLevel server) {
            SafeZones.Zone zone = SafeZones.get(server).at(post);
            if (zone != null && !zone.contains(target.blockPosition())) {
                return false;
            }
        }
        return target.blockPosition().distSqr(post) < (double) (postRadius + 24) * (postRadius + 24);
    }

    @Override
    public boolean ally(Entity other) {
        return sameSide(other) || other instanceof Survivor || other instanceof Player player && !enemy(player.getUUID());
    }

    public int camo() {
        return entityData.get(CAMO);
    }

    public void setCamo(int camo) {
        entityData.set(CAMO, camo);
    }

    public boolean guard() {
        return post != null;
    }

    public BlockPos post() {
        return post;
    }

    public int postRadius() {
        return postRadius;
    }

    public void station(BlockPos center, int radius) {
        post = center;
        postRadius = radius;
        setHome(center);
        restrictTo(center, radius);
    }

    public void standGuard(BlockPos spot, float yaw) {
        sentry = true;
        watchYaw = yaw;
        station(spot, 3);
        setCamo(FOREST);
        equip(getRandom());
        setPersistenceRequired();
    }

    public boolean sentry() {
        return sentry;
    }

    public float watchYaw() {
        return watchYaw;
    }

    public List<BlockPos> route() {
        return route;
    }

    public void setRoute(List<BlockPos> points) {
        route.clear();
        route.addAll(points);
        waypoint = 0;
    }

    public BlockPos nextWaypoint(boolean advance) {
        if (route.isEmpty()) {
            return null;
        }
        if (advance) {
            waypoint = (waypoint + 1) % route.size();
        }
        return route.get(waypoint % route.size());
    }

    public boolean enemy(UUID player) {
        return enemies.contains(player) || level() instanceof ServerLevel server && post != null && SafeZones.get(server).hostile(post, player);
    }

    public void declareEnemy(Player player) {
        if (!enemies.add(player.getUUID())) {
            return;
        }
        long now = level().getGameTime();
        if (now - hostileLine > 200) {
            hostileLine = now;
            speak("hostile" + getRandom().nextInt(2), 2.0F);
        }
    }

    @Override
    public SpawnGroupData finalizeSpawn(ServerLevelAccessor level, DifficultyInstance difficulty, MobSpawnType spawnType, SpawnGroupData groupData) {
        RandomSource random = level.getRandom();
        if (spawnType == MobSpawnType.SPAWN_EGG || spawnType == MobSpawnType.COMMAND) {
            setCamo(level.getLevel().isNight() ? NIGHT : random.nextBoolean() ? DESERT : FOREST);
        }
        int rank = random.nextFloat() < 0.15F ? 3 : random.nextFloat() < 0.3F ? 2 : random.nextFloat() < 0.5F ? 1 : 0;
        setCustomName(Component.translatable("entity.deadmeridian.soldier.rank" + rank).append(" " + SURNAMES[random.nextInt(SURNAMES.length)]));
        setCustomNameVisible(false);
        return super.finalizeSpawn(level, difficulty, spawnType, groupData);
    }

    @Override
    public void join(Bandit chief) {
        super.join(chief);
        if (chief instanceof Soldier leader) {
            setCamo(leader.camo());
            equip(getRandom());
            if (leader.post != null) {
                station(leader.post, leader.postRadius);
            }
        }
    }

    @Override
    protected void equip(RandomSource random) {
        String camo = CAMOS[Math.floorMod(camo(), CAMOS.length)];
        for (EquipmentSlot slot : List.of(EquipmentSlot.HEAD, EquipmentSlot.CHEST, EquipmentSlot.LEGS, EquipmentSlot.FEET)) {
            String piece = switch (slot) {
                case HEAD -> "helmet";
                case CHEST -> "chestplate";
                case LEGS -> "leggings";
                default -> "boots";
            };
            ModArmor.PIECES.stream().filter(p -> p.getId().getPath().equals(camo + "_" + piece)).findFirst()
                    .ifPresent(p -> setItemSlot(slot, new ItemStack(p.get())));
            setDropChance(slot, 0.04F);
        }
        if (tacz()) {
            setItemSlot(EquipmentSlot.MAINHAND, BanditGuns.build(level(), GUNS[random.nextInt(GUNS.length)]));
            setStyle(RIFLE);
        } else {
            setItemSlot(EquipmentSlot.MAINHAND, new ItemStack(ModWeapons.MACHETE.get()));
            setStyle(MELEE);
        }
        setDropChance(EquipmentSlot.MAINHAND, 0.03F);
    }

    @Override
    public boolean hurt(DamageSource source, float amount) {
        if (!level().isClientSide && !sentry && source.getEntity() instanceof Player player && !player.isSpectator()) {
            declareEnemy(player);
            for (Soldier mate : level().getEntitiesOfClass(Soldier.class, getBoundingBox().inflate(48.0), Soldier::isAlive)) {
                mate.declareEnemy(player);
            }
            if (post != null && level() instanceof ServerLevel server) {
                SafeZones.get(server).markHostile(post, player.getUUID());
            }
        }
        return super.hurt(source, amount);
    }

    @Override
    public void setTarget(LivingEntity target) {
        LivingEntity previous = getTarget();
        super.setTarget(target);
        if (level().isClientSide || previous == target) {
            return;
        }
        if (previous == null && target instanceof Bandit) {
            BanditChatter.event(this, BanditChatter.Event.SPOT);
        } else if (previous instanceof Bandit && target == null) {
            BanditChatter.event(this, previous.isAlive() ? BanditChatter.Event.LOST : BanditChatter.Event.VICTORY);
        }
    }

    @Override
    protected InteractionResult mobInteract(Player player, InteractionHand hand) {
        if (hand != InteractionHand.MAIN_HAND) {
            return InteractionResult.PASS;
        }
        if (level().isClientSide) {
            return InteractionResult.SUCCESS;
        }
        if (enemy(player.getUUID()) || getTarget() != null) {
            return InteractionResult.CONSUME;
        }
        if (chatCooldown > 0) {
            return InteractionResult.CONSUME;
        }
        chatCooldown = 70;
        boolean greet = !player.getUUID().equals(lastListener);
        lastListener = player.getUUID();
        String key = greet ? "greet" + getRandom().nextInt(2) : "chat" + getRandom().nextInt(4);
        getNavigation().stop();
        getLookControl().setLookAt(player, 30.0F, 30.0F);
        speak(key, 1.0F);
        player.displayClientMessage(Component.empty().append(getDisplayName()).append(": ")
                .append(Component.translatable("subtitles.deadmeridian.soldier." + key)), true);
        return InteractionResult.CONSUME;
    }

    @Override
    protected void customServerAiStep() {
        super.customServerAiStep();
        if (chatCooldown > 0) {
            chatCooldown--;
        }
        if (post != null && tickCount % 20 == 3 && getTarget() != null) {
            double reach = postRadius + CHASE;
            if (getTarget().distanceToSqr(post.getX() + 0.5, post.getY(), post.getZ() + 0.5) > reach * reach) {
                setTarget(null);
                getNavigation().stop();
            }
        }
    }

    @Override
    public boolean isPreventingPlayerRest(Player player) {
        return enemy(player.getUUID());
    }

    @Override
    protected boolean shouldDespawnInPeaceful() {
        return false;
    }

    @Override
    public void addAdditionalSaveData(CompoundTag tag) {
        super.addAdditionalSaveData(tag);
        tag.putInt("Camo", camo());
        ListTag list = new ListTag();
        for (UUID id : enemies) {
            list.add(NbtUtils.createUUID(id));
        }
        tag.put("Enemies", list);
        ListTag points = new ListTag();
        for (BlockPos pos : route) {
            points.add(NbtUtils.writeBlockPos(pos));
        }
        tag.put("Route", points);
        tag.putInt("Waypoint", waypoint);
        if (post != null) {
            tag.put("Post", NbtUtils.writeBlockPos(post));
            tag.putInt("PostRadius", postRadius);
        }
        if (sentry) {
            tag.putFloat("WatchYaw", watchYaw);
        }
    }

    @Override
    public void readAdditionalSaveData(CompoundTag tag) {
        super.readAdditionalSaveData(tag);
        setCamo(tag.getInt("Camo"));
        enemies.clear();
        for (Tag id : tag.getList("Enemies", Tag.TAG_INT_ARRAY)) {
            enemies.add(NbtUtils.loadUUID(id));
        }
        route.clear();
        for (Tag pos : tag.getList("Route", Tag.TAG_INT_ARRAY)) {
            NbtUtils.readBlockPos(wrap(pos), "P").ifPresent(route::add);
        }
        waypoint = tag.getInt("Waypoint");
        if (tag.contains("Post")) {
            NbtUtils.readBlockPos(tag, "Post").ifPresent(pos -> station(pos, tag.getInt("PostRadius")));
        }
        sentry = tag.contains("WatchYaw") && post != null;
        watchYaw = tag.getFloat("WatchYaw");
    }

    private static CompoundTag wrap(Tag tag) {
        CompoundTag compound = new CompoundTag();
        compound.put("P", tag);
        return compound;
    }
}
