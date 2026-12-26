package com.eygarxion.deadmeridian.entity;

import com.eygarxion.deadmeridian.compat.BanditGuns;
import com.eygarxion.deadmeridian.entity.goal.BanditCampGoal;
import com.eygarxion.deadmeridian.entity.goal.BanditFollowLeaderGoal;
import com.eygarxion.deadmeridian.entity.goal.BanditIdleGoal;
import com.eygarxion.deadmeridian.entity.goal.BanditMeleeGoal;
import com.eygarxion.deadmeridian.entity.goal.BanditPatrolGoal;
import com.eygarxion.deadmeridian.entity.goal.CaptorGoal;
import com.eygarxion.deadmeridian.entity.goal.GateGoal;
import com.eygarxion.deadmeridian.entity.goal.GateNavigation;
import com.eygarxion.deadmeridian.registry.ModTags;
import com.eygarxion.deadmeridian.registry.ModWeapons;
import com.eygarxion.deadmeridian.world.GameProfile;
import com.eygarxion.deadmeridian.world.RescueEvents;
import com.eygarxion.deadmeridian.world.StenchEvents;
import net.minecraft.core.BlockPos;
import net.minecraft.core.Direction;
import net.minecraft.nbt.CompoundTag;
import net.minecraft.nbt.NbtUtils;
import net.minecraft.network.syncher.EntityDataAccessor;
import net.minecraft.network.syncher.EntityDataSerializers;
import net.minecraft.network.syncher.SynchedEntityData;
import net.minecraft.sounds.SoundEvent;
import net.minecraft.util.Mth;
import net.minecraft.util.RandomSource;
import net.minecraft.world.DifficultyInstance;
import net.minecraft.world.damagesource.DamageSource;
import net.minecraft.world.entity.Entity;
import net.minecraft.world.entity.EntityDimensions;
import net.minecraft.world.entity.EntityType;
import net.minecraft.world.entity.EquipmentSlot;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.entity.Mob;
import net.minecraft.world.entity.MobSpawnType;
import net.minecraft.world.entity.Pose;
import net.minecraft.world.entity.SpawnGroupData;
import net.minecraft.world.entity.ai.attributes.AttributeSupplier;
import net.minecraft.world.entity.ai.attributes.Attributes;
import net.minecraft.world.entity.ai.goal.FloatGoal;
import net.minecraft.world.entity.ai.goal.LookAtPlayerGoal;
import net.minecraft.world.entity.ai.goal.OpenDoorGoal;
import net.minecraft.world.entity.ai.goal.RandomLookAroundGoal;
import net.minecraft.world.entity.ai.goal.target.HurtByTargetGoal;
import net.minecraft.world.entity.ai.goal.target.NearestAttackableTargetGoal;
import net.minecraft.world.entity.ai.navigation.GroundPathNavigation;
import net.minecraft.world.entity.ai.navigation.PathNavigation;
import net.minecraft.world.entity.monster.Monster;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.item.Item;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.level.Level;
import net.minecraft.world.level.ServerLevelAccessor;
import net.minecraft.world.level.block.Block;
import net.minecraft.world.level.block.Blocks;
import net.minecraft.world.level.block.CampfireBlock;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.level.pathfinder.PathType;
import net.neoforged.fml.ModList;

import java.util.Comparator;
import java.util.List;
import java.util.UUID;

public class Bandit extends Monster implements Gunner {
    public static final int OUTFITS = 6;
    public static final int UNARMED = 0;
    public static final int MELEE = 1;
    public static final int PISTOL = 2;
    public static final int RIFLE = 3;
    private static final byte SITTING = 1;
    private static final byte TALKING = 2;
    private static final byte AIMING = 4;
    private static final byte GRABBING = 8;
    public static final int GUARD = 0;
    public static final int TAUNT = 1;
    public static final int AIM = 2;
    public static final int GRAB = 3;
    public static final int WATCH = 4;
    private static final boolean TACZ_LOADED = ModList.get().isLoaded("tacz");

    private static boolean tacz() {
        return TACZ_LOADED && GameProfile.on(GameProfile.TACZ_NPC_GUNS);
    }
    private static final EntityDimensions KNEELING = EntityDimensions.scalable(0.6F, 1.45F).withEyeHeight(1.27F);

    private static final EntityDataAccessor<Integer> OUTFIT = SynchedEntityData.defineId(Bandit.class, EntityDataSerializers.INT);
    private static final EntityDataAccessor<Byte> STATE = SynchedEntityData.defineId(Bandit.class, EntityDataSerializers.BYTE);
    private static final EntityDataAccessor<Byte> STYLE = SynchedEntityData.defineId(Bandit.class, EntityDataSerializers.BYTE);

    private UUID squad = UUID.randomUUID();
    private UUID captive;
    private int captorRole;
    private boolean provoked;
    private boolean leader = true;
    private int voice;
    private int voicesTaken;
    private int painCooldown;
    private BlockPos home;
    private BlockPos campfire;
    private int campTicks;
    private int campCooldown = 1200;
    private Bandit cachedLeader;
    private int leaderCheck;

    private float aimO;
    private float aim;
    private float kneelO;
    private float kneel;
    private float sitO;
    private float sit;
    private float talkO;
    private float talk;
    private float recoilO;
    private float recoil;
    private float grabO;
    private float grab;

    public Bandit(EntityType<? extends Bandit> type, Level level) {
        super(type, level);
        xpReward = 10;
        setPathfindingMalus(PathType.DAMAGE_OTHER, -1.0F);
        setPathfindingMalus(PathType.DANGER_OTHER, 12.0F);
        if (getNavigation() instanceof GroundPathNavigation navigation) {
            navigation.setCanOpenDoors(true);
        }
    }

    public static AttributeSupplier.Builder createAttributes() {
        return Monster.createMonsterAttributes()
                .add(Attributes.MAX_HEALTH, 24.0)
                .add(Attributes.MOVEMENT_SPEED, 0.3)
                .add(Attributes.ATTACK_DAMAGE, 3.0)
                .add(Attributes.FOLLOW_RANGE, 40.0);
    }

    @Override
    protected void defineSynchedData(SynchedEntityData.Builder builder) {
        super.defineSynchedData(builder);
        builder.define(OUTFIT, 0);
        builder.define(STATE, (byte) 0);
        builder.define(STYLE, (byte) UNARMED);
    }

    @Override
    protected void registerGoals() {
        goalSelector.addGoal(0, new FloatGoal(this));
        goalSelector.addGoal(1, new OpenDoorGoal(this, true));
        goalSelector.addGoal(2, new GateGoal(this));
        if (tacz()) {
            BanditGuns.addGoal(this, 2);
        }
        goalSelector.addGoal(2, new CaptorGoal(this));
        goalSelector.addGoal(3, new BanditMeleeGoal(this));
        goalSelector.addGoal(3, new BanditCampGoal(this));
        goalSelector.addGoal(4, new BanditFollowLeaderGoal(this));
        goalSelector.addGoal(5, new BanditPatrolGoal(this));
        goalSelector.addGoal(6, new BanditIdleGoal(this));
        goalSelector.addGoal(7, new LookAtPlayerGoal(this, Player.class, 10.0F));
        goalSelector.addGoal(8, new RandomLookAroundGoal(this));
        targetSelector.addGoal(1, new HurtByTargetGoal(this, Bandit.class).setAlertOthers());
        targetSelector.addGoal(2, new NearestAttackableTargetGoal<>(this, Player.class, 10, true, false, this::noticeable));
        targetSelector.addGoal(3, new NearestAttackableTargetGoal<>(this, Survivor.class, 10, true, false,
                s -> ((Survivor) s).free() && !RescueEvents.decoy((Survivor) s)));
        targetSelector.addGoal(3, new NearestAttackableTargetGoal<>(this, Mob.class, 10, true, false, mob -> mob.getType().is(ModTags.ZOMBIES)));
        targetSelector.addGoal(2, new NearestAttackableTargetGoal<>(this, Soldier.class, 10, true, false, null));
    }

    @Override
    public boolean ally(Entity other) {
        return sameSide(other);
    }

    public int faction() {
        return 0;
    }

    public boolean sameSide(Entity other) {
        return other instanceof Bandit bandit && bandit.faction() == faction();
    }

    public String profile() {
        return "bandit";
    }

    public int voiceCount() {
        return BanditChatter.VOICES;
    }

    protected boolean camps() {
        return true;
    }

    @Override
    public void tick() {
        super.tick();
        if (level().isClientSide) {
            aimO = aim;
            kneelO = kneel;
            sitO = sit;
            talkO = talk;
            recoilO = recoil;
            grabO = grab;
            grab = approach(grab, grabbing() ? 1.0F : 0.0F, 0.12F);
            aim = approach(aim, aiming() ? 1.0F : 0.0F, 0.17F);
            kneel = approach(kneel, getPose() == Pose.CROUCHING ? 1.0F : 0.0F, 0.15F);
            sit = approach(sit, sitting() ? 1.0F : 0.0F, 0.09F);
            talk = approach(talk, talking() ? 1.0F : 0.0F, 0.08F);
            recoil *= 0.5F;
        }
    }

    private static float approach(float value, float target, float step) {
        return value < target ? Math.min(target, value + step) : Math.max(target, value - step);
    }

    public float aimAmount(float partialTick) {
        return Mth.lerp(partialTick, aimO, aim);
    }

    public float kneelAmount(float partialTick) {
        return Mth.lerp(partialTick, kneelO, kneel);
    }

    public float sitAmount(float partialTick) {
        return Mth.lerp(partialTick, sitO, sit);
    }

    public float talkAmount(float partialTick) {
        return Mth.lerp(partialTick, talkO, talk);
    }

    public float grabAmount(float partialTick) {
        return Mth.lerp(partialTick, grabO, grab);
    }

    public float recoilAmount(float partialTick) {
        return Mth.lerp(partialTick, recoilO, recoil);
    }

    @Override
    public void handleEntityEvent(byte id) {
        if (id == RECOIL_EVENT) {
            recoil = 1.0F;
            recoilO = 1.0F;
        } else {
            super.handleEntityEvent(id);
        }
    }

    @Override
    protected EntityDimensions getDefaultDimensions(Pose pose) {
        return pose == Pose.CROUCHING ? KNEELING : super.getDefaultDimensions(pose);
    }

    public int outfit() {
        return entityData.get(OUTFIT);
    }

    public int style() {
        return entityData.get(STYLE);
    }

    public boolean sitting() {
        return (entityData.get(STATE) & SITTING) != 0;
    }

    public boolean talking() {
        return (entityData.get(STATE) & TALKING) != 0;
    }

    public boolean grabbing() {
        return (entityData.get(STATE) & GRABBING) != 0;
    }

    public void setGrabbing(boolean value) {
        flag(GRABBING, value);
    }

    public UUID captive() {
        return captive;
    }

    public int captorRole() {
        return captorRole;
    }

    public void guard(Survivor victim, int role) {
        captive = victim.getUUID();
        captorRole = role;
        home = victim.blockPosition();
    }

    public void release() {
        captive = null;
        setGrabbing(false);
    }

    public void provoke() {
        provoked = true;
    }

    private boolean noticeable(LivingEntity target) {
        if (captive == null || provoked) {
            return true;
        }
        if (distanceToSqr(target) < 8.0 * 8.0) {
            provoked = true;
            return true;
        }
        return false;
    }

    public boolean aiming() {
        return (entityData.get(STATE) & AIMING) != 0;
    }

    @Override
    public void setSitting(boolean value) {
        flag(SITTING, value);
    }

    @Override
    public void setTalking(boolean value) {
        flag(TALKING, value);
    }

    @Override
    public void setAiming(boolean value) {
        flag(AIMING, value);
    }

    @Override
    public void setKneeling(boolean value) {
        Pose pose = value ? Pose.CROUCHING : Pose.STANDING;
        if (getPose() != pose) {
            setPose(pose);
        }
    }

    private void flag(byte bit, boolean value) {
        byte state = entityData.get(STATE);
        byte next = (byte) (value ? state | bit : state & ~bit);
        if (next != state) {
            entityData.set(STATE, next);
        }
    }

    @Override
    public boolean armed() {
        return tacz() && style() >= PISTOL && BanditGuns.holding(this);
    }

    @Override
    public void burstEnded() {
        if (getRandom().nextFloat() < 0.15F) {
            BanditChatter.event(this, BanditChatter.Event.RELOAD);
        }
    }

    public boolean isLeader() {
        return leader;
    }

    public void setHome(BlockPos pos) {
        home = pos;
    }

    protected void setStyle(int style) {
        entityData.set(STYLE, (byte) style);
    }

    public BlockPos home() {
        return home != null ? home : blockPosition();
    }

    public BlockPos campfire() {
        return campfire;
    }

    public void pitchCamp(BlockPos pos, int ticks) {
        campfire = pos;
        campTicks = ticks;
    }

    public Bandit chief() {
        Bandit chief = leader();
        return chief != null ? chief : this;
    }

    private void tickCamp() {
        if (campfire == null) {
            if (campCooldown > 0) {
                campCooldown--;
            } else if (getTarget() == null && getNavigation().isDone() && getRandom().nextInt(level().isNight() ? 200 : 600) == 0) {
                lightCamp();
            }
            return;
        }
        BlockState fire = level().getBlockState(campfire);
        if (!fire.is(Blocks.CAMPFIRE)) {
            campfire = null;
            campCooldown = 2400;
            return;
        }
        if (getTarget() != null || --campTicks <= 0 || distanceToSqr(campfire.getCenter()) > 32.0 * 32.0) {
            level().setBlock(campfire, fire.setValue(CampfireBlock.LIT, false), Block.UPDATE_ALL);
            campfire = null;
            campCooldown = 3600 + getRandom().nextInt(3600);
        }
    }

    private void lightCamp() {
        BlockPos old = BlockPos.findClosestMatch(blockPosition(), 10, 3, p -> level().getBlockState(p).is(Blocks.CAMPFIRE)).orElse(null);
        BlockPos spot = old;
        for (int attempt = 0; spot == null && attempt < 10; attempt++) {
            BlockPos at = blockPosition().offset(getRandom().nextInt(7) - 3, 0, getRandom().nextInt(7) - 3);
            if (clearing(at)) {
                spot = at;
            }
        }
        if (spot == null) {
            campCooldown = 600;
            return;
        }
        if (old == null) {
            level().setBlock(spot, Blocks.CAMPFIRE.defaultBlockState(), Block.UPDATE_ALL);
        } else {
            level().setBlock(spot, level().getBlockState(spot).setValue(CampfireBlock.LIT, true), Block.UPDATE_ALL);
        }
        pitchCamp(spot, 3600 + getRandom().nextInt(3600));
    }

    private boolean clearing(BlockPos at) {
        for (int dx = -2; dx <= 2; dx++) {
            for (int dz = -2; dz <= 2; dz++) {
                BlockPos p = at.offset(dx, 0, dz);
                BlockState here = level().getBlockState(p);
                if (!here.getCollisionShape(level(), p).isEmpty() || !here.getFluidState().isEmpty()
                        || !level().getBlockState(p.below()).isFaceSturdy(level(), p.below(), Direction.UP)) {
                    return false;
                }
            }
        }
        return level().canSeeSky(at);
    }

    public UUID squadId() {
        return squad;
    }

    public int voice() {
        return voice;
    }

    public void speak(String key, float volume) {
        BanditChatter.send(this, key, volume);
    }

    public List<Bandit> squadmates(double range) {
        return level().getEntitiesOfClass(Bandit.class, getBoundingBox().inflate(range), b -> b != this && b.isAlive() && squad.equals(b.squad));
    }

    public Bandit leader() {
        if (leader) {
            return null;
        }
        if (--leaderCheck <= 0 || cachedLeader != null && !cachedLeader.isAlive()) {
            leaderCheck = 40;
            List<Bandit> mates = squadmates(32.0);
            cachedLeader = mates.stream().filter(Bandit::isLeader).findFirst().orElse(null);
            if (cachedLeader == null && mates.stream().noneMatch(b -> b.getUUID().compareTo(getUUID()) < 0)) {
                leader = true;
            } else if (cachedLeader == null) {
                cachedLeader = mates.stream().min(Comparator.comparing(Bandit::getUUID)).orElse(null);
            }
        }
        return cachedLeader;
    }

    @Override
    protected void customServerAiStep() {
        super.customServerAiStep();
        BanditChatter.tick(this);
        StenchEvents.lure(this);
        if (leader && camps()) {
            tickCamp();
        }
        if (painCooldown > 0) {
            painCooldown--;
        }
        if (getTarget() != null && tickCount % 20 == 0) {
            for (Bandit mate : squadmates(24.0)) {
                if (mate.getTarget() == null) {
                    mate.setTarget(getTarget());
                }
            }
        }
    }

    @Override
    public SpawnGroupData finalizeSpawn(ServerLevelAccessor level, DifficultyInstance difficulty, MobSpawnType spawnType, SpawnGroupData groupData) {
        SpawnGroupData data = super.finalizeSpawn(level, difficulty, spawnType, groupData);
        RandomSource random = level.getRandom();
        entityData.set(OUTFIT, random.nextInt(OUTFITS));
        voice = random.nextInt(voiceCount());
        voicesTaken = 1 << voice;
        home = blockPosition();
        equip(random);
        setPersistenceRequired();
        if (spawnType == MobSpawnType.SPAWN_EGG || spawnType == MobSpawnType.COMMAND) {
            recruit(level, random, 1 + random.nextInt(3), difficulty);
        }
        return data;
    }

    public void recruit(ServerLevelAccessor level, RandomSource random, int count, DifficultyInstance difficulty) {
        for (int i = 0; i < count; i++) {
            if (!(getType().create(level.getLevel()) instanceof Bandit mate)) {
                return;
            }
            double angle = random.nextDouble() * Math.PI * 2.0;
            mate.moveTo(getX() + Math.cos(angle) * 1.5, getY(), getZ() + Math.sin(angle) * 1.5, random.nextFloat() * 360.0F, 0.0F);
            mate.finalizeSpawn(level, difficulty, MobSpawnType.STRUCTURE, null);
            mate.join(this);
            level.addFreshEntityWithPassengers(mate);
        }
    }

    public void issueSidearm() {
        if (tacz()) {
            setItemSlot(EquipmentSlot.MAINHAND, BanditGuns.build(level(), "glock_17"));
            entityData.set(STYLE, (byte) PISTOL);
        }
    }

    public void join(Bandit chief) {
        squad = chief.squad;
        leader = false;
        voice = BanditChatter.pick(chief.voicesTaken, voiceCount(), getRandom());
        chief.voicesTaken |= 1 << voice;
        home = chief.home();
    }

    protected void equip(RandomSource random) {
        float roll = random.nextFloat();
        int tier = roll < 0.5F ? 0 : roll < 0.8F ? 1 : roll < 0.95F ? 2 : 3;
        if (tacz() && random.nextFloat() < 0.8F) {
            String gun = BanditGuns.pick(random, tier);
            setItemSlot(EquipmentSlot.MAINHAND, BanditGuns.build(level(), gun));
            entityData.set(STYLE, (byte) (BanditGuns.pistol(gun) ? PISTOL : RIFLE));
        } else {
            setItemSlot(EquipmentSlot.MAINHAND, melee(random, tier));
            entityData.set(STYLE, (byte) MELEE);
        }
        setDropChance(EquipmentSlot.MAINHAND, 0.06F);
    }

    private static ItemStack melee(RandomSource random, int tier) {
        List<Item> weapons = tier >= 2
                ? List.of(ModWeapons.MACHETE.get(), ModWeapons.CROWBAR.get(), ModWeapons.SPIKED_BAT.get(), ModWeapons.FIRE_AXE.get())
                : List.of(ModWeapons.BASEBALL_BAT.get(), ModWeapons.METAL_PIPE.get(), ModWeapons.HUNTING_KNIFE.get(), ModWeapons.CLEAVER.get(),
                ModWeapons.HAMMER.get());
        return new ItemStack(weapons.get(random.nextInt(weapons.size())));
    }

    @Override
    public boolean removeWhenFarAway(double distance) {
        return false;
    }

    @Override
    public void addAdditionalSaveData(CompoundTag tag) {
        super.addAdditionalSaveData(tag);
        tag.putInt("Outfit", outfit());
        tag.putByte("Style", (byte) style());
        tag.putUUID("Squad", squad);
        tag.putBoolean("Leader", leader);
        tag.putByte("Voice", (byte) voice);
        if (captive != null) {
            tag.putUUID("Captive", captive);
            tag.putByte("CaptorRole", (byte) captorRole);
        }
        if (home != null) {
            tag.put("Home", NbtUtils.writeBlockPos(home));
        }
        if (campfire != null) {
            tag.put("Campfire", NbtUtils.writeBlockPos(campfire));
            tag.putInt("CampTicks", campTicks);
        }
    }

    @Override
    public void readAdditionalSaveData(CompoundTag tag) {
        super.readAdditionalSaveData(tag);
        entityData.set(OUTFIT, tag.getInt("Outfit"));
        entityData.set(STYLE, tag.getByte("Style"));
        if (tag.hasUUID("Squad")) {
            squad = tag.getUUID("Squad");
        }
        leader = tag.getBoolean("Leader");
        captive = tag.hasUUID("Captive") ? tag.getUUID("Captive") : null;
        captorRole = tag.getByte("CaptorRole");
        voice = tag.contains("Voice") ? tag.getByte("Voice") : Math.floorMod(getUUID().hashCode(), voiceCount());
        home = NbtUtils.readBlockPos(tag, "Home").orElse(null);
        campfire = NbtUtils.readBlockPos(tag, "Campfire").orElse(null);
        campTicks = tag.getInt("CampTicks");
    }

    @Override
    public boolean isLeftHanded() {
        return false;
    }

    @Override
    public boolean isAlliedTo(Entity other) {
        return sameSide(other) || super.isAlliedTo(other);
    }

    @Override
    public boolean hurt(DamageSource source, float amount) {
        if (sameSide(source.getEntity())) {
            return false;
        }
        boolean hurt = super.hurt(source, amount);
        if (hurt && !level().isClientSide && isAlive()) {
            if (painCooldown == 0) {
                painCooldown = 30 + getRandom().nextInt(30);
                speak(getRandom().nextBoolean() ? "pain0" : "pain1", 1.0F);
            }
            if (source.getEntity() instanceof Player) {
                provoked = true;
                for (Bandit mate : squadmates(32.0)) {
                    mate.provoked = true;
                }
            }
            if (source.getEntity() instanceof LivingEntity attacker && !sameSide(attacker) && !attacker.getType().is(ModTags.ZOMBIES)) {
                BanditChatter.event(this, BanditChatter.Event.CONTACT);
            }
        }
        return hurt;
    }

    @Override
    public void die(DamageSource source) {
        if (!level().isClientSide && !isRemoved() && !dead) {
            speak("pain2", 1.2F);
            BanditChatter.died(this);
        }
        super.die(source);
    }

    @Override
    public void setTarget(LivingEntity target) {
        LivingEntity previous = getTarget();
        super.setTarget(target);
        if (level().isClientSide || previous == target) {
            return;
        }
        if (previous == null && target instanceof Player) {
            BanditChatter.event(this, BanditChatter.Event.SPOT);
        } else if (previous == null && target != null && target.getType().is(ModTags.ZOMBIES)) {
            BanditChatter.event(this, BanditChatter.Event.ZOMBIES);
        } else if (previous instanceof Player && target == null) {
            BanditChatter.event(this, previous.isAlive() ? BanditChatter.Event.LOST : BanditChatter.Event.VICTORY);
        }
    }

    @Override
    protected SoundEvent getHurtSound(DamageSource source) {
        return null;
    }

    @Override
    protected SoundEvent getDeathSound() {
        return null;
    }

    @Override
    protected PathNavigation createNavigation(Level level) {
        return new GateNavigation(this, level);
    }

    @Override
    protected void doPush(Entity entity) {
        if (entity instanceof Survivor || entity instanceof Bandit) {
            return;
        }
        super.doPush(entity);
    }
}
