package com.eygarxion.deadmeridian.entity;

import com.eygarxion.deadmeridian.DeadMeridian;
import com.eygarxion.deadmeridian.block.MultiDecorBlock;
import com.eygarxion.deadmeridian.block.Sleepable;
import com.eygarxion.deadmeridian.compat.BanditGuns;
import com.eygarxion.deadmeridian.entity.goal.GateGoal;
import com.eygarxion.deadmeridian.entity.goal.GateNavigation;
import com.eygarxion.deadmeridian.entity.goal.SurvivorCaptiveGoal;
import com.eygarxion.deadmeridian.entity.goal.SurvivorFollowGoal;
import com.eygarxion.deadmeridian.entity.goal.SurvivorMeleeGoal;
import com.eygarxion.deadmeridian.entity.goal.SurvivorStayGoal;
import com.eygarxion.deadmeridian.item.MeleeWeaponItem;
import com.eygarxion.deadmeridian.network.SurvivorSpeech;
import com.eygarxion.deadmeridian.network.SurvivorView;
import com.eygarxion.deadmeridian.registry.ModAttachments;
import com.eygarxion.deadmeridian.registry.ModEntities;
import com.eygarxion.deadmeridian.registry.ModItems;
import com.eygarxion.deadmeridian.registry.ModTags;
import com.eygarxion.deadmeridian.registry.ModWeapons;
import com.eygarxion.deadmeridian.world.Belongings;
import com.eygarxion.deadmeridian.world.Genders;
import com.eygarxion.deadmeridian.world.RescueEvents;
import com.eygarxion.deadmeridian.world.SafeZones;
import net.minecraft.ChatFormatting;
import net.minecraft.core.BlockPos;
import net.minecraft.core.component.DataComponents;
import net.minecraft.core.particles.ParticleTypes;
import net.minecraft.core.registries.BuiltInRegistries;
import net.minecraft.nbt.CompoundTag;
import net.minecraft.nbt.ListTag;
import net.minecraft.nbt.NbtUtils;
import net.minecraft.nbt.Tag;
import net.minecraft.network.chat.Component;
import net.minecraft.network.syncher.EntityDataAccessor;
import net.minecraft.network.syncher.EntityDataSerializers;
import net.minecraft.network.syncher.SynchedEntityData;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.sounds.SoundEvent;
import net.minecraft.sounds.SoundEvents;
import net.minecraft.tags.ItemTags;
import net.minecraft.util.Mth;
import net.minecraft.util.RandomSource;
import net.minecraft.world.DifficultyInstance;
import net.minecraft.world.InteractionHand;
import net.minecraft.world.InteractionResult;
import net.minecraft.world.SimpleContainer;
import net.minecraft.world.SimpleMenuProvider;
import net.minecraft.world.damagesource.DamageSource;
import net.minecraft.world.entity.Entity;
import net.minecraft.world.entity.EntityType;
import net.minecraft.world.entity.EquipmentSlot;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.entity.Mob;
import net.minecraft.world.entity.MobSpawnType;
import net.minecraft.world.entity.PathfinderMob;
import net.minecraft.world.entity.Pose;
import net.minecraft.world.entity.SpawnGroupData;
import net.minecraft.world.entity.ai.attributes.AttributeInstance;
import net.minecraft.world.entity.ai.attributes.AttributeSupplier;
import net.minecraft.world.entity.ai.attributes.Attributes;
import net.minecraft.world.entity.ai.goal.AvoidEntityGoal;
import net.minecraft.world.entity.ai.goal.FloatGoal;
import net.minecraft.world.entity.ai.goal.Goal;
import net.minecraft.world.entity.ai.goal.LookAtPlayerGoal;
import net.minecraft.world.entity.ai.goal.MoveTowardsRestrictionGoal;
import net.minecraft.world.entity.ai.goal.OpenDoorGoal;
import net.minecraft.world.entity.ai.goal.RandomLookAroundGoal;
import net.minecraft.world.entity.ai.goal.WaterAvoidingRandomStrollGoal;
import net.minecraft.world.entity.ai.goal.target.HurtByTargetGoal;
import net.minecraft.world.entity.ai.goal.target.NearestAttackableTargetGoal;
import net.minecraft.world.entity.ai.navigation.GroundPathNavigation;
import net.minecraft.world.entity.ai.navigation.PathNavigation;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.inventory.ChestMenu;
import net.minecraft.world.inventory.MenuType;
import net.minecraft.world.item.AxeItem;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.item.SwordItem;
import net.minecraft.world.item.trading.Merchant;
import net.minecraft.world.item.trading.MerchantOffer;
import net.minecraft.world.item.trading.MerchantOffers;
import net.minecraft.world.level.Level;
import net.minecraft.world.level.ServerLevelAccessor;
import net.minecraft.world.level.block.HorizontalDirectionalBlock;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.level.block.state.properties.BedPart;
import net.minecraft.world.level.block.state.properties.BlockStateProperties;
import net.minecraft.world.level.pathfinder.PathType;
import net.minecraft.world.phys.AABB;
import net.neoforged.fml.ModList;
import net.neoforged.neoforge.event.EventHooks;
import net.neoforged.neoforge.network.PacketDistributor;

import java.util.EnumSet;
import java.util.HashMap;
import java.util.List;
import java.util.Map;
import java.util.UUID;

public class Survivor extends PathfinderMob implements Gunner, Merchant {
    public enum Act {NONE, COWER, SURRENDER, DEFEND, STRUGGLE, TIED, HURT, BEG}

    public enum Mode {WANDER, FOLLOW, STAY}

    public static final int LOOKS = 7;
    public static final int MALE_LOOKS = 4;
    public static final int MALE_VOICES = 3;
    public static final int CHILDHOOD = 24000 * 3;
    public static final int ACT_PROPOSE = 8;
    public static final int ACT_BABY = 9;
    public static final int ACT_PLAY = 10;
    public static final int ACT_TRADE = 11;
    public static final int ACT_CLOSE = 12;
    public static final int ACT_HUG = 13;
    public static final int ACT_KEEPSAKE = 14;
    public static final int FLAG_MALE = 1;
    public static final int FLAG_SPOUSE = 2;
    public static final int FLAG_CHILD = 4;
    public static final int FLAG_ROMANCE = 8;
    public static final int FLAG_EXPECTING = 16;
    public static final int PERSONALITY_SHIFT = 5;
    public static final int FLAG_KEEPSAKE = 128;
    public static final int PERSONALITIES = 4;
    private int personality = -1;
    private static final String[] MALE_NAMES = {"Can", "Emre", "Kerem", "Mert", "Burak", "Arda", "Deniz", "Onur", "Tolga", "Kaan", "Baran", "Ozan",
            "Daniel", "Lucas", "Noah", "Ethan", "Leo", "Adam", "Marcus", "Victor", "Owen", "Isaac", "Jonah", "Elias"};
    public static final int UNARMED = 0;
    public static final int MELEE = 1;
    public static final int PISTOL = 2;
    public static final int RIFLE = 3;
    public static final int[] TIERS = {0, 100, 300, 600, 900};
    public static final int MAX_TRUST = 1000;
    public static final int ACT_GREET = 0;
    public static final int ACT_CHAT = 1;
    public static final int ACT_FLIRT = 2;
    public static final int ACT_GIFT = 3;
    public static final int ACT_FOLLOW = 4;
    public static final int ACT_STAY = 5;
    public static final int ACT_WANDER = 6;
    public static final int ACT_INVENTORY = 7;
    private static final boolean TACZ = ModList.get().isLoaded("tacz");
    private static final byte SITTING = 1;
    private static final byte TALKING = 2;
    private static final byte AIMING = 4;
    private static final byte KNEELING = 8;
    private static final String[] NAMES = {"Elena", "Grace", "Mira", "Rachel", "Amara", "Yuna", "Sara", "Defne", "Zeynep", "Ada", "Nora", "Leyla",
            "Ece", "Maya", "Iris", "Selin", "Eva", "Asya", "Lara", "Naz", "Julia", "Hannah", "Chloe", "Ela", "Duru", "Melis", "Ivy", "Emma"};

    private static final EntityDataAccessor<Integer> LOOK = SynchedEntityData.defineId(Survivor.class, EntityDataSerializers.INT);
    private static final EntityDataAccessor<Byte> STYLE = SynchedEntityData.defineId(Survivor.class, EntityDataSerializers.BYTE);
    private static final EntityDataAccessor<Byte> STATE = SynchedEntityData.defineId(Survivor.class, EntityDataSerializers.BYTE);
    private static final EntityDataAccessor<Byte> ACT = SynchedEntityData.defineId(Survivor.class, EntityDataSerializers.BYTE);
    private static final EntityDataAccessor<Boolean> MALE = SynchedEntityData.defineId(Survivor.class, EntityDataSerializers.BOOLEAN);

    private final SimpleContainer inventory = new Pack();
    private final Map<UUID, Bond> bonds = new HashMap<>();
    private Mode mode = Mode.WANDER;
    private int role;
    private UUID engagedBy;
    private int engagedUntil;
    private UUID pendingBy;
    private int pendingAction;
    private BlockPos bed;
    private static final int WOKEN_TICKS = 1200;
    private int wokenUntil;
    private Player customer;
    private MerchantOffers offers;
    private long stockDay = -1L;
    private int[] sold = new int[0];
    private UUID leader;
    private BlockPos post;
    private BlockPos home;
    private int mumble = 600;
    private int painCooldown;
    private int alertCooldown;
    private int healCooldown;
    private int askCooldown;
    private String lastLine = "";
    private int growth;
    private UUID spouse;
    private UUID babyParent;
    private UUID keepsakeFrom;
    private long babyDue;

    private float aimO, aim, kneelO, kneel, sitO, sit, talkO, talk, recoilO, recoil, actO, act;
    private Act shownAct = Act.NONE;

    private final class Pack extends SimpleContainer implements Belongings {
        private Pack() {
            super(9);
        }

        @Override
        public boolean stillValid(Player player) {
            return isAlive() && player.distanceToSqr(Survivor.this) < 64.0;
        }
    }

    private static final class Bond {
        int trust;
        long chatAt = -100000L;
        long flirtAt = -100000L;
        long greetDay = -1L;
        long giftDay = -1L;
        int gifts;
        long presentDay = -1L;
        long playAt = -100000L;
        long hugAt = -100000L;
        long nightDay = -1L;
    }

    public Survivor(EntityType<? extends Survivor> type, Level level) {
        super(type, level);
        xpReward = 0;
        setPathfindingMalus(PathType.DAMAGE_OTHER, -1.0F);
        setPathfindingMalus(PathType.DANGER_OTHER, 12.0F);
        if (getNavigation() instanceof GroundPathNavigation navigation) {
            navigation.setCanOpenDoors(true);
        }
        inventory.addListener(container -> updateWeapon());
    }

    public static AttributeSupplier.Builder createAttributes() {
        return PathfinderMob.createMobAttributes()
                .add(Attributes.MAX_HEALTH, 26.0)
                .add(Attributes.MOVEMENT_SPEED, 0.3)
                .add(Attributes.ATTACK_DAMAGE, 2.0)
                .add(Attributes.FOLLOW_RANGE, 32.0);
    }

    @Override
    protected void defineSynchedData(SynchedEntityData.Builder builder) {
        super.defineSynchedData(builder);
        builder.define(LOOK, 0);
        builder.define(STYLE, (byte) UNARMED);
        builder.define(STATE, (byte) 0);
        builder.define(ACT, (byte) 0);
        builder.define(MALE, false);
    }

    @Override
    protected void registerGoals() {
        goalSelector.addGoal(0, new FloatGoal(this));
        goalSelector.addGoal(1, new SurvivorCaptiveGoal(this));
        goalSelector.addGoal(1, new AttendGoal());
        goalSelector.addGoal(2, new OpenDoorGoal(this, true));
        goalSelector.addGoal(2, new GateGoal(this));
        if (TACZ) {
            BanditGuns.addGoal(this, 2);
        }
        goalSelector.addGoal(3, new SurvivorMeleeGoal(this));
        goalSelector.addGoal(3, new AvoidEntityGoal<>(this, Mob.class, 9.0F, 1.0, 1.3, m -> fleeFrom((Mob) m)));
        goalSelector.addGoal(4, new SleepGoal());
        goalSelector.addGoal(4, new SurvivorFollowGoal(this));
        goalSelector.addGoal(5, new SurvivorStayGoal(this));
        goalSelector.addGoal(6, new MoveTowardsRestrictionGoal(this, 0.8));
        goalSelector.addGoal(7, new WaterAvoidingRandomStrollGoal(this, 0.7) {
            @Override
            public boolean canUse() {
                return mode == Mode.WANDER && super.canUse();
            }
        });
        goalSelector.addGoal(8, new LookAtPlayerGoal(this, Player.class, 8.0F));
        goalSelector.addGoal(9, new RandomLookAroundGoal(this));
        targetSelector.addGoal(1, new HurtByTargetGoal(this, Player.class, Survivor.class, Soldier.class));
        targetSelector.addGoal(2, new NearestAttackableTargetGoal<>(this, Bandit.class, 10, true, false,
                b -> armed() && free() && !(b instanceof Soldier)));
        targetSelector.addGoal(3, new NearestAttackableTargetGoal<>(this, Mob.class, 10, true, false,
                m -> m.getType().is(ModTags.ZOMBIES) && fighter() && free() && distanceToSqr(m) < 20.0 * 20.0));
    }

    private boolean fleeFrom(Mob mob) {
        return free() && !fighter() && (mob.getType().is(ModTags.ZOMBIES) || mob instanceof Bandit && !(mob instanceof Soldier));
    }

    public boolean fighter() {
        return style() != UNARMED;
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
            actO = act;
            aim = approach(aim, aiming() ? 1.0F : 0.0F, 0.17F);
            kneel = approach(kneel, kneeling() ? 1.0F : 0.0F, 0.15F);
            sit = approach(sit, sitting() ? 1.0F : 0.0F, 0.08F);
            talk = approach(talk, talking() ? 1.0F : 0.0F, 0.08F);
            recoil *= 0.5F;
            Act current = captivePose();
            if (current != Act.NONE) {
                if (current != shownAct && act > 0.0F && shownAct != Act.NONE) {
                    act = approach(act, 0.0F, 0.1F);
                    if (act <= 0.0F) {
                        shownAct = current;
                    }
                } else {
                    shownAct = current;
                    act = approach(act, 1.0F, 0.08F);
                }
            } else {
                act = approach(act, 0.0F, 0.06F);
                if (act <= 0.0F) {
                    shownAct = Act.NONE;
                }
            }
        }
    }

    private static float approach(float value, float target, float step) {
        return value < target ? Math.min(target, value + step) : Math.max(target, value - step);
    }

    public float aimAmount(float t) {
        return Mth.lerp(t, aimO, aim);
    }

    public float kneelAmount(float t) {
        return Mth.lerp(t, kneelO, kneel);
    }

    public float sitAmount(float t) {
        return Mth.lerp(t, sitO, sit);
    }

    public float talkAmount(float t) {
        return Mth.lerp(t, talkO, talk);
    }

    public float recoilAmount(float t) {
        return Mth.lerp(t, recoilO, recoil);
    }

    public float actAmount(float t) {
        return Mth.lerp(t, actO, act);
    }

    public Act shownAct() {
        return shownAct;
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

    public int look() {
        return entityData.get(LOOK);
    }

    public int style() {
        return entityData.get(STYLE);
    }

    public Act captivePose() {
        return Act.values()[Mth.clamp(entityData.get(ACT), 0, Act.values().length - 1)];
    }

    public boolean free() {
        return captivePose() == Act.NONE;
    }

    public void setCaptive(Act pose) {
        entityData.set(ACT, (byte) pose.ordinal());
        if (pose != Act.NONE) {
            getNavigation().stop();
            setTarget(null);
        }
    }

    private boolean state(byte bit) {
        return (entityData.get(STATE) & bit) != 0;
    }

    private void flag(byte bit, boolean value) {
        byte s = entityData.get(STATE);
        byte next = (byte) (value ? s | bit : s & ~bit);
        if (next != s) {
            entityData.set(STATE, next);
        }
    }

    public boolean sitting() {
        return state(SITTING);
    }

    public boolean talking() {
        return state(TALKING);
    }

    public boolean aiming() {
        return state(AIMING);
    }

    public boolean kneeling() {
        return state(KNEELING);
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
        flag(KNEELING, value);
    }

    @Override
    public boolean armed() {
        return TACZ && style() >= PISTOL && BanditGuns.holding(this);
    }

    @Override
    public boolean holdFire() {
        return !free();
    }

    public Mode mode() {
        return mode;
    }

    public Player leader() {
        return leader == null ? null : level().getPlayerByUUID(leader);
    }

    public BlockPos post() {
        return post;
    }

    public SimpleContainer inventory() {
        return inventory;
    }

    public int trust(Player player) {
        Bond bond = bonds.get(player.getUUID());
        return bond == null ? 0 : bond.trust;
    }

    public static int tier(int trust) {
        int tier = 0;
        for (int i = 0; i < TIERS.length; i++) {
            if (trust >= TIERS[i]) {
                tier = i;
            }
        }
        return tier;
    }

    private Bond bond(Player player) {
        return bonds.computeIfAbsent(player.getUUID(), id -> new Bond());
    }

    public int personality() {
        if (personality < 0) {
            personality = getRandom().nextInt(PERSONALITIES);
        }
        return personality;
    }

    public void addTrust(Player player, int amount) {
        Bond bond = bond(player);
        if (amount > 0) {
            float factor = switch (personality()) {
                case 0 -> 1.6F;
                case 1 -> 0.75F;
                case 2 -> 1.25F;
                default -> 1.0F;
            };
            amount = Math.max(1, Math.round(amount * factor));
        } else if (amount < 0 && personality() == 2) {
            amount = Math.min(-1, amount / 2);
        }
        bond.trust = Mth.clamp(bond.trust + amount, -300, MAX_TRUST);
    }

    private long day() {
        return level().getDayTime() / 24000L;
    }

    public static boolean armed(Player player) {
        ItemStack stack = player.getMainHandItem();
        if (stack.isEmpty()) {
            return false;
        }
        ResourceLocation id = BuiltInRegistries.ITEM.getKey(stack.getItem());
        return stack.is(ItemTags.SWORDS) || stack.is(ItemTags.AXES)
                || id.getNamespace().equals("tacz") && id.getPath().contains("gun")
                || id.getNamespace().equals(DeadMeridian.MOD_ID) && ModWeapons.ITEMS.getEntries().stream().anyMatch(e -> e.get() == stack.getItem());
    }

    public void speakKey(String key, float volume) {
        if (child()) {
            return;
        }
        say(key, volume);
    }

    public boolean older() {
        return growth > 0 && growth < CHILDHOOD / 2;
    }

    public void speakChild(String category) {
        String grown = category + "_old";
        if (older() && SurvivorLines.hasChild(grown) && getRandom().nextFloat() < 0.6F) {
            category = grown;
        }
        String key = SurvivorLines.pickChild(category, getRandom());
        for (int i = 0; i < 4 && key != null && key.equals(lastKey); i++) {
            key = SurvivorLines.pickChild(category, getRandom());
        }
        if (key == null || muted) {
            return;
        }
        lastKey = key;
        lastLine = "survivor.child." + key;
        byte voice = (byte) (120 + (male() ? 0 : 2) + Math.floorMod(look(), 2));
        PacketDistributor.sendToPlayersTrackingEntity(this, new SurvivorSpeech(getId(), voice, key, 1.0F));
        talkUntil = tickCount + SurvivorLines.duration(key);
    }

    public void speak(String category, float volume) {
        if (child()) {
            return;
        }
        String key = SurvivorLines.pick(category, getRandom(), male());
        for (int i = 0; i < 4 && key != null && key.equals(lastKey); i++) {
            key = SurvivorLines.pick(category, getRandom(), male());
        }
        if (key == null) {
            return;
        }
        say(key, volume);
    }

    private void say(String key, float volume) {
        if (muted) {
            return;
        }
        lastKey = key;
        lastLine = (male() ? "survivor.male." : "survivor.line.") + key;
        if (level() instanceof ServerLevel) {
            byte voice = (byte) (male() ? 100 + Math.floorMod(look(), MALE_VOICES) : look());
            PacketDistributor.sendToPlayersTrackingEntity(this, new SurvivorSpeech(getId(), voice, key, volume));
            setTalking(free() && getTarget() == null);
            talkUntil = tickCount + SurvivorLines.duration(key);
        }
    }

    private int talkUntil;
    private int quietUntil;
    private boolean muted;
    private String lastKey = "";

    @Override
    public SpawnGroupData finalizeSpawn(ServerLevelAccessor level, DifficultyInstance difficulty, MobSpawnType spawnType, SpawnGroupData groupData) {
        SpawnGroupData data = super.finalizeSpawn(level, difficulty, spawnType, groupData);
        RandomSource random = level.getRandom();
        entityData.set(LOOK, random.nextInt(LOOKS));
        setCustomName(Component.literal(NAMES[random.nextInt(NAMES.length)]));
        if (spawnType == MobSpawnType.SPAWN_EGG && random.nextFloat() < 0.4F) {
            setMale(true);
        }
        home = blockPosition();
        restrictTo(home, 24);
        setPersistenceRequired();
        return data;
    }

    public void setLook(int look) {
        entityData.set(LOOK, Math.floorMod(look, male() ? MALE_LOOKS : LOOKS));
    }

    public boolean male() {
        return entityData.get(MALE);
    }

    public void setMale(boolean male) {
        entityData.set(MALE, male);
        RandomSource random = getRandom();
        entityData.set(LOOK, random.nextInt(male ? MALE_LOOKS : LOOKS));
        String[] names = male ? MALE_NAMES : NAMES;
        setCustomName(Component.literal(names[random.nextInt(names.length)]));
    }

    public void settle(BlockPos center, int radius) {
        home = center;
        mode = Mode.WANDER;
        restrictTo(center, radius);
    }

    public boolean child() {
        return growth > 0;
    }

    private void applyAge() {
        AttributeInstance scale = getAttribute(Attributes.SCALE);
        if (scale != null) {
            scale.setBaseValue(child() ? 0.55 : 1.0);
        }
    }

    public boolean romance(Player player) {
        int gender = player.getData(ModAttachments.GENDER);
        return !child() && gender >= 0 && male() != (gender == 1);
    }

    private int flags(Player player) {
        int flags = male() ? FLAG_MALE : 0;
        if (spouse != null && spouse.equals(player.getUUID())) {
            flags |= FLAG_SPOUSE;
        }
        if (child()) {
            flags |= FLAG_CHILD;
        }
        if (romance(player) && (spouse == null || spouse.equals(player.getUUID()))) {
            flags |= FLAG_ROMANCE;
        }
        if (babyDue > 0) {
            flags |= FLAG_EXPECTING;
        }
        if (!getOffhandItem().isEmpty()) {
            flags |= FLAG_KEEPSAKE;
        }
        return flags | personality() << PERSONALITY_SHIFT;
    }

    @Override
    protected InteractionResult mobInteract(Player player, InteractionHand hand) {
        if (hand != InteractionHand.MAIN_HAND || !isAlive()) {
            return InteractionResult.PASS;
        }
        if (level().isClientSide) {
            return InteractionResult.SUCCESS;
        }
        ServerPlayer sp = (ServerPlayer) player;
        if (!free()) {
            if (RescueEvents.captorsNear(this)) {
                speak("captive_wait", 1.0F);
            } else {
                rescue(sp);
            }
            return InteractionResult.CONSUME;
        }
        if (getTarget() != null) {
            return InteractionResult.CONSUME;
        }
        if (child() && isSleeping()) {
            tuckIn(sp);
            return InteractionResult.CONSUME;
        }
        if (isSleeping()) {
            stopSleeping();
            wokenUntil = tickCount + WOKEN_TICKS;
            getLookControl().setLookAt(player);
            return InteractionResult.CONSUME;
        }
        getLookControl().setLookAt(player);
        getNavigation().stop();
        view(sp);
        return InteractionResult.CONSUME;
    }

    public void rescue(ServerPlayer player) {
        setCaptive(Act.NONE);
        addTrust(player, 250);
        speak("thanks", 1.2F);
        ItemStack gift = RescueEvents.reward(getRandom());
        if (!player.getInventory().add(gift)) {
            player.drop(gift, false);
        }
        home = blockPosition();
        restrictTo(home, 24);
        RescueEvents.resolved(this, player);
    }

    public void view(ServerPlayer player) {
        engagedBy = player.getUUID();
        engagedUntil = tickCount + ATTENTION;
        int trust = trust(player);
        int shown = leader != null && leader.equals(player.getUUID()) ? mode.ordinal() : Mode.WANDER.ordinal();
        PacketDistributor.sendToPlayer(player, new SurvivorView(getId(), getName().getString(), trust, (byte) tier(trust),
                shown | flags(player) << 2, lastLine));
    }

    public void command(ServerPlayer player, int action) {
        if (!isAlive() || !free() || player.distanceToSqr(this) > 64.0) {
            return;
        }
        Bond bond = bond(player);
        long now = level().getGameTime();
        int tier = tier(bond.trust);
        getLookControl().setLookAt(player);
        if (action == ACT_CLOSE) {
            if (player.getUUID().equals(engagedBy)) {
                engagedBy = null;
            }
            return;
        }
        if (tickCount < quietUntil && (action == ACT_GREET || action == ACT_CHAT || action == ACT_PLAY)) {
            pendingBy = player.getUUID();
            pendingAction = action;
            view(player);
            return;
        }
        muted = tickCount < quietUntil;
        try {
            act(player, action, bond, now, tier);
        } finally {
            muted = false;
        }
        quietUntil = Math.max(quietUntil, talkUntil + 30);
    }

    private void act(ServerPlayer player, int action, Bond bond, long now, int tier) {
        if (player.getData(ModAttachments.GENDER) < 0) {
            Genders.ask(player);
        }
        if (child()) {
            childAct(player, action, bond, now);
            return;
        }
        switch (action) {
            case ACT_PROPOSE -> {
                ItemStack ring = player.getMainHandItem();
                if (!romance(player) || spouse != null || tier < 4 || !ring.is(ModItems.ENGAGEMENT_RING.get())) {
                    speak("propose_no", 1.0F);
                    break;
                }
                if (!player.getAbilities().instabuild) {
                    ring.shrink(1);
                }
                spouse = player.getUUID();
                addTrust(player, MAX_TRUST);
                speak("propose_yes", 1.2F);
                player.sendSystemMessage(Component.translatable("message.deadmeridian.survivor.married", getName()));
            }
            case ACT_BABY -> {
                if (spouse == null || !spouse.equals(player.getUUID()) || babyDue > 0) {
                    break;
                }
                babyDue = now + 24000L;
                babyParent = player.getUUID();
                speak("baby", 1.0F);
                player.sendSystemMessage(Component.translatable("message.deadmeridian.survivor.expecting", getName()));
            }
            case ACT_GREET -> {
                if (bond.greetDay != day()) {
                    bond.greetDay = day();
                    addTrust(player, 2);
                }
                if (tier == 0 && !male()) {
                    speakKey(armed(player) ? "greet_stranger1" : "greet_stranger0", 1.0F);
                } else {
                    speak(tier >= 3 ? "greet_close" : tier >= 1 ? "greet_friend" : "greet_stranger", 1.0F);
                }
            }
            case ACT_CHAT -> {
                if (now - bond.chatAt < 2400L) {
                    speak("chat_busy", 1.0F);
                    break;
                }
                bond.chatAt = now;
                addTrust(player, tier == 0 ? 3 + getRandom().nextInt(3) : 4 + getRandom().nextInt(4));
                speak(tier >= 3 ? "chat_close" : tier >= 1 ? "chat_friend" : "chat_stranger", 1.0F);
            }
            case ACT_FLIRT -> {
                if (!romance(player)) {
                    speak("flirt_reject", 1.0F);
                    break;
                }
                if (bond.trust < TIERS[2]) {
                    addTrust(player, -12);
                    speak("flirt_reject", 1.0F);
                    break;
                }
                if (now - bond.flirtAt < 6000L) {
                    speak("flirt_shy", 1.0F);
                    break;
                }
                bond.flirtAt = now;
                float chance = Mth.clamp((bond.trust - 200) / 700.0F, 0.15F, 0.9F);
                if (getRandom().nextFloat() < chance) {
                    addTrust(player, 8 + getRandom().nextInt(5));
                    speak("flirt_yes", 1.0F);
                } else {
                    addTrust(player, -4);
                    speak("flirt_shy", 1.0F);
                }
            }
            case ACT_GIFT -> gift(player, bond);
            case ACT_FOLLOW -> {
                if (tier < 1) {
                    speak("follow_no", 1.0F);
                    break;
                }
                mode = Mode.FOLLOW;
                leader = player.getUUID();
                restrictTo(BlockPos.ZERO, -1);
                speak("follow_yes", 1.0F);
            }
            case ACT_STAY -> {
                if (tier < 1) {
                    speak("follow_no", 1.0F);
                    break;
                }
                mode = Mode.STAY;
                leader = player.getUUID();
                post = blockPosition();
                speak("stay", 1.0F);
            }
            case ACT_WANDER -> {
                mode = Mode.WANDER;
                leader = null;
                home = blockPosition();
                restrictTo(home, 24);
                speak("wander", 1.0F);
            }
            case ACT_TRADE -> {
                trade(player, tier);
                return;
            }
            case ACT_INVENTORY -> {
                if (spouse == null || !spouse.equals(player.getUUID())) {
                    speak("inventory_no", 1.0F);
                    break;
                }
                player.openMenu(new SimpleMenuProvider((id, inv, p) -> new ChestMenu(MenuType.GENERIC_9x1, id, inv, inventory, 1), getName()));
                return;
            }
            default -> {
                return;
            }
        }
        view(player);
    }

    private void gift(ServerPlayer player, Bond bond) {
        ItemStack held = player.getMainHandItem();
        if (held.isEmpty()) {
            return;
        }
        int value = GiftValue.of(held, bond.trust);
        boolean stackable = GiftValue.wholeStack(held);
        ItemStack given = stackable ? held.copy() : held.copyWithCount(1);
        if (!player.getAbilities().instabuild) {
            held.shrink(given.getCount());
        }
        if (bond.giftDay != day()) {
            bond.giftDay = day();
            bond.gifts = 0;
        }
        float fatigue = (float) Math.pow(0.55, bond.gifts);
        bond.gifts++;
        int delta = value <= 0 ? value : Math.max(1, Math.round(value * fatigue));
        addTrust(player, delta);
        ItemStack rest = inventory.addItem(given);
        if (!rest.isEmpty()) {
            spawnAtLocation(rest);
        }
        String line;
        if (value <= 0) {
            line = "gift_bad";
        } else if (fatigue < 0.3F) {
            line = "gift_tired";
        } else if (GiftValue.weapon(given)) {
            line = "gift_weapon";
        } else if (value >= 60) {
            line = "gift_great";
        } else if (value >= 20) {
            line = "gift_good";
        } else {
            line = "gift_meh";
        }
        speak(line, 1.0F);
    }

    private void childAct(ServerPlayer player, int action, Bond bond, long now) {
        switch (action) {
            case ACT_GREET -> {
                if (bond.greetDay != day()) {
                    bond.greetDay = day();
                    addTrust(player, 2);
                }
                speakChild("child_greet");
            }
            case ACT_CHAT -> {
                if (now - bond.chatAt < 1200L) {
                    speakChild("child_busy");
                    break;
                }
                bond.chatAt = now;
                addTrust(player, 3);
                speakChild("child_chat");
            }
            case ACT_PLAY -> {
                if (now - bond.playAt < 2400L) {
                    speakChild("child_busy");
                    break;
                }
                bond.playAt = now;
                addTrust(player, 8 + getRandom().nextInt(5));
                getJumpControl().jump();
                if (level() instanceof ServerLevel server) {
                    server.sendParticles(ParticleTypes.HEART, getX(), getY() + 1.0, getZ(), 4, 0.3, 0.3, 0.3, 0.0);
                }
                speakChild("child_play");
            }
            case ACT_GIFT -> {
                ItemStack held = player.getMainHandItem();
                if (held.has(DataComponents.FOOD)) {
                    held.shrink(1);
                    heal(2.0F);
                    if (bond.giftDay != day()) {
                        bond.giftDay = day();
                        addTrust(player, 6);
                    }
                    speakChild("child_gift");
                }
            }
            case ACT_HUG -> {
                if (now - bond.hugAt < 1200L) {
                    speakChild("child_busy");
                    break;
                }
                bond.hugAt = now;
                addTrust(player, 4 + getRandom().nextInt(3));
                getNavigation().stop();
                if (level() instanceof ServerLevel server) {
                    server.sendParticles(ParticleTypes.HEART, getX(), getY() + 0.9, getZ(), 3, 0.25, 0.2, 0.25, 0.0);
                }
                speakChild("child_hug");
            }
            case ACT_KEEPSAKE -> {
                ItemStack held = player.getMainHandItem();
                if (held.isEmpty()) {
                    break;
                }
                if (!getOffhandItem().isEmpty()) {
                    speakChild("child_keepsake_full");
                    break;
                }
                ItemStack keep = player.getAbilities().instabuild ? held.copyWithCount(1) : held.split(1);
                setItemSlot(EquipmentSlot.OFFHAND, keep);
                setDropChance(EquipmentSlot.OFFHAND, 2.0F);
                keepsakeFrom = player.getUUID();
                addTrust(player, 10);
                speakChild("child_keepsake");
            }
            case ACT_FOLLOW -> {
                if (tier(bond.trust) < 1) {
                    speakChild("child_busy");
                    break;
                }
                mode = Mode.FOLLOW;
                leader = player.getUUID();
                restrictTo(BlockPos.ZERO, -1);
                speakChild("child_follow");
            }
            case ACT_STAY -> {
                if (tier(bond.trust) < 1) {
                    speakChild("child_busy");
                    break;
                }
                mode = Mode.STAY;
                leader = player.getUUID();
                post = blockPosition();
                speakChild("child_stay");
            }
            case ACT_WANDER -> {
                mode = Mode.WANDER;
                leader = null;
                home = blockPosition();
                restrictTo(home, 16);
                speakChild("child_wander");
            }
            default -> {
            }
        }
        view(player);
    }

    private void tuckIn(ServerPlayer player) {
        Bond bond = bond(player);
        if (bond.nightDay != day()) {
            bond.nightDay = day();
            addTrust(player, 4);
            if (level() instanceof ServerLevel server) {
                server.sendParticles(ParticleTypes.HEART, getX(), getY() + 0.5, getZ(), 2, 0.2, 0.1, 0.2, 0.0);
            }
            speakChild("child_sleep");
            player.displayClientMessage(Component.translatable("message.deadmeridian.survivor.tucked", getName()), true);
        } else {
            player.displayClientMessage(Component.translatable("message.deadmeridian.survivor.asleep", getName()), true);
        }
    }

    private void birth() {
        if (!(level() instanceof ServerLevel server)) {
            return;
        }
        Survivor baby = ModEntities.SURVIVOR.get().create(server);
        if (baby == null) {
            return;
        }
        baby.moveTo(getX(), getY(), getZ(), getYRot(), 0.0F);
        EventHooks.finalizeMobSpawn(baby, server, server.getCurrentDifficultyAt(blockPosition()), MobSpawnType.BREEDING, null);
        baby.setMale(getRandom().nextBoolean());
        baby.growth = CHILDHOOD;
        baby.applyAge();
        baby.settle(home != null ? home : blockPosition(), 16);
        baby.setPersistenceRequired();
        if (babyParent != null) {
            Bond bond = new Bond();
            bond.trust = TIERS[2];
            baby.bonds.put(babyParent, bond);
        }
        server.addFreshEntity(baby);
        Player parent = babyParent == null ? null : server.getPlayerByUUID(babyParent);
        if (parent != null) {
            parent.sendSystemMessage(Component.translatable("message.deadmeridian.survivor.born", baby.getName(), getName()));
        }
        babyParent = null;
    }

    public void updateWeapon() {
        if (level().isClientSide) {
            return;
        }
        if (child()) {
            setItemSlot(EquipmentSlot.MAINHAND, ItemStack.EMPTY);
            entityData.set(STYLE, (byte) UNARMED);
            return;
        }
        ItemStack best = ItemStack.EMPTY;
        int bestScore = 0;
        int bestStyle = UNARMED;
        for (int i = 0; i < inventory.getContainerSize(); i++) {
            ItemStack stack = inventory.getItem(i);
            int style = GiftValue.style(stack);
            if (style == UNARMED) {
                continue;
            }
            int score = style >= PISTOL ? (TACZ ? 100 + (style == RIFLE ? 20 : 0) : 0) : (int) (GiftValue.damage(stack) * 5);
            if (score > bestScore) {
                bestScore = score;
                best = stack;
                bestStyle = style;
            }
        }
        if (!ItemStack.matches(getMainHandItem(), best)) {
            setItemSlot(EquipmentSlot.MAINHAND, best.copyWithCount(1));
        }
        setDropChance(EquipmentSlot.MAINHAND, 0.0F);
        entityData.set(STYLE, (byte) (best.isEmpty() ? UNARMED : bestStyle));
    }

    @Override
    protected void customServerAiStep() {
        super.customServerAiStep();
        if (pendingBy != null && tickCount >= quietUntil) {
            UUID id = pendingBy;
            pendingBy = null;
            if (level().getPlayerByUUID(id) instanceof ServerPlayer player) {
                command(player, pendingAction);
            }
        }
        if (growth > 0 && --growth == 0) {
            applyAge();
            updateWeapon();
            grownUp();
        }
        if (babyDue > 0 && level().getGameTime() >= babyDue) {
            babyDue = 0;
            birth();
        }
        if (painCooldown > 0) {
            painCooldown--;
        }
        if (alertCooldown > 0) {
            alertCooldown--;
        }
        if (askCooldown > 0) {
            askCooldown--;
        }
        if (talking() && tickCount > talkUntil) {
            setTalking(false);
        }
        if (!free()) {
            return;
        }
        Player boss = leader();
        if (mode == Mode.FOLLOW && boss != null) {
            Pose want = boss.isCrouching() ? Pose.CROUCHING : Pose.STANDING;
            if (getPose() != want) {
                setPose(want);
            }
            if (fighter() && tickCount % 10 == 0 && getTarget() == null) {
                LivingEntity threat = boss.getLastHurtByMob();
                if (threat == null || !threat.isAlive() || threat instanceof Player) {
                    threat = boss.getLastHurtMob();
                }
                if (threat != null && threat.isAlive() && !(threat instanceof Player) && !(threat instanceof Survivor)
                        && distanceToSqr(threat) < 24.0 * 24.0) {
                    setTarget(threat);
                }
            }
        } else if (getPose() == Pose.CROUCHING) {
            setPose(Pose.STANDING);
        }
        if (--mumble <= 0) {
            mumble = 1400 + getRandom().nextInt(2200);
            if (getTarget() == null && level().getNearestPlayer(this, 12.0) != null) {
                speak("mumble", 0.8F);
            }
        }
        if (--healCooldown <= 0) {
            healCooldown = 100;
            if (getHealth() < getMaxHealth() * 0.6F && getTarget() == null) {
                heal();
            }
        }
        if (getHealth() < getMaxHealth() * 0.4F && askCooldown == 0 && boss != null && distanceToSqr(boss) < 100.0) {
            askCooldown = 2400;
            speak("bandage", 1.0F);
        }
        if (tickCount % 200 == 0 && boss != null && distanceToSqr(boss) < 64.0) {
            present(boss);
        }
    }

    private void heal() {
        for (int i = 0; i < inventory.getContainerSize(); i++) {
            ItemStack stack = inventory.getItem(i);
            float amount = stack.is(ModItems.FIRST_AID_KIT.get()) ? 20.0F : stack.is(ModItems.BANDAGE.get()) ? 6.0F
                    : stack.is(ModItems.PAINKILLERS.get()) ? 4.0F : 0.0F;
            if (amount > 0.0F) {
                stack.shrink(1);
                heal(amount);
                speak("heal", 0.8F);
                return;
            }
        }
    }

    private void present(Player player) {
        Bond bond = bonds.get(player.getUUID());
        if (bond == null || bond.trust < TIERS[3] || bond.presentDay == day() || getRandom().nextFloat() > 0.25F) {
            return;
        }
        bond.presentDay = day();
        ItemStack gift = RescueEvents.reward(getRandom());
        speak("present", 1.0F);
        if (!player.getInventory().add(gift)) {
            player.drop(gift, false);
        }
    }

    @Override
    public void setTarget(LivingEntity target) {
        LivingEntity previous = getTarget();
        super.setTarget(target);
        if (!level().isClientSide && previous == null && target != null && alertCooldown == 0) {
            alertCooldown = 400;
            speak(target instanceof Bandit ? "bandits" : "zombie", 1.4F);
        }
    }

    @Override
    public boolean hurt(DamageSource source, float amount) {
        if (source.getEntity() instanceof Survivor) {
            return false;
        }
        boolean hurt = super.hurt(source, amount);
        if (hurt && !level().isClientSide && isAlive()) {
            if (source.getEntity() instanceof Player player && !player.isCreative()) {
                addTrust(player, -120);
                speak("hurt_by_player", 1.2F);
                painCooldown = 40;
            } else if (painCooldown == 0) {
                painCooldown = 30 + getRandom().nextInt(30);
                speak("pain", 1.0F);
            }
        }
        return hurt;
    }

    @Override
    public void die(DamageSource source) {
        if (!level().isClientSide && !dead) {
            speak("death", 1.3F);
            Player boss = leader();
            if (boss != null) {
                boss.sendSystemMessage(Component.translatable("message.deadmeridian.survivor.died", getName())
                        .withStyle(ChatFormatting.GRAY, ChatFormatting.ITALIC));
            }
            for (int i = 0; i < inventory.getContainerSize(); i++) {
                ItemStack stack = inventory.removeItemNoUpdate(i);
                if (!stack.isEmpty()) {
                    spawnAtLocation(stack);
                }
            }
            RescueEvents.failed(this);
        }
        super.die(source);
    }

    @Override
    public boolean removeWhenFarAway(double distance) {
        return false;
    }

    @Override
    public boolean isLeftHanded() {
        return false;
    }

    @Override
    public boolean isAlliedTo(Entity other) {
        return other instanceof Survivor || other instanceof Player && trust((Player) other) >= TIERS[1] || super.isAlliedTo(other);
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
    public void addAdditionalSaveData(CompoundTag tag) {
        super.addAdditionalSaveData(tag);
        tag.putInt("Look", look());
        tag.putByte("Act", entityData.get(ACT));
        tag.putString("Mode", mode.name());
        if (leader != null) {
            tag.putUUID("Leader", leader);
        }
        if (post != null) {
            tag.put("Post", NbtUtils.writeBlockPos(post));
        }
        if (home != null) {
            tag.put("Home", NbtUtils.writeBlockPos(home));
        }
        tag.putInt("Role", role);
        tag.putLong("StockDay", stockDay);
        tag.putIntArray("Sold", sold);
        if (bed != null) {
            tag.put("Bed", NbtUtils.writeBlockPos(bed));
        }
        tag.put("Inventory", inventory.createTag(registryAccess()));
        ListTag list = new ListTag();
        bonds.forEach((id, bond) -> {
            CompoundTag b = new CompoundTag();
            b.putUUID("Player", id);
            b.putInt("Trust", bond.trust);
            b.putLong("Greet", bond.greetDay);
            b.putLong("GiftDay", bond.giftDay);
            b.putInt("Gifts", bond.gifts);
            b.putLong("Present", bond.presentDay);
            b.putLong("Night", bond.nightDay);
            list.add(b);
        });
        tag.put("Bonds", list);
        tag.putBoolean("Male", male());
        tag.putInt("Growth", growth);
        tag.putInt("Personality", personality());
        if (spouse != null) {
            tag.putUUID("Spouse", spouse);
        }
        if (babyParent != null) {
            tag.putUUID("BabyParent", babyParent);
        }
        tag.putLong("BabyDue", babyDue);
        if (keepsakeFrom != null) {
            tag.putUUID("KeepsakeFrom", keepsakeFrom);
        }
    }

    @Override
    public void readAdditionalSaveData(CompoundTag tag) {
        super.readAdditionalSaveData(tag);
        entityData.set(LOOK, tag.getInt("Look"));
        entityData.set(ACT, tag.getByte("Act"));
        try {
            mode = Mode.valueOf(tag.getString("Mode"));
        } catch (IllegalArgumentException e) {
            mode = Mode.WANDER;
        }
        leader = tag.hasUUID("Leader") ? tag.getUUID("Leader") : null;
        post = NbtUtils.readBlockPos(tag, "Post").orElse(null);
        home = NbtUtils.readBlockPos(tag, "Home").orElse(null);
        role = tag.getInt("Role");
        stockDay = tag.contains("StockDay") ? tag.getLong("StockDay") : -1L;
        sold = tag.getIntArray("Sold");
        bed = NbtUtils.readBlockPos(tag, "Bed").orElse(null);
        if (home != null && mode == Mode.WANDER) {
            restrictTo(home, 24);
        }
        inventory.fromTag(tag.getList("Inventory", Tag.TAG_COMPOUND), registryAccess());
        bonds.clear();
        for (Tag t : tag.getList("Bonds", Tag.TAG_COMPOUND)) {
            CompoundTag b = (CompoundTag) t;
            Bond bond = new Bond();
            bond.trust = b.getInt("Trust");
            bond.greetDay = b.getLong("Greet");
            bond.giftDay = b.getLong("GiftDay");
            bond.gifts = b.getInt("Gifts");
            bond.presentDay = b.getLong("Present");
            bond.nightDay = b.contains("Night") ? b.getLong("Night") : -1L;
            bonds.put(b.getUUID("Player"), bond);
        }
        entityData.set(MALE, tag.getBoolean("Male"));
        growth = tag.getInt("Growth");
        personality = tag.contains("Personality") ? tag.getInt("Personality") : -1;
        spouse = tag.hasUUID("Spouse") ? tag.getUUID("Spouse") : null;
        babyParent = tag.hasUUID("BabyParent") ? tag.getUUID("BabyParent") : null;
        keepsakeFrom = tag.hasUUID("KeepsakeFrom") ? tag.getUUID("KeepsakeFrom") : null;
        babyDue = tag.getLong("BabyDue");
        applyAge();
        updateWeapon();
    }

    public List<ItemStack> items() {
        return inventory.getItems();
    }

    public static boolean meleeItem(ItemStack stack) {
        return stack.getItem() instanceof SwordItem || stack.getItem() instanceof MeleeWeaponItem || stack.getItem() instanceof AxeItem;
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

    public int role() {
        return role;
    }

    public void setRole(int role) {
        this.role = role;
        if (role > 0 && getCustomName() != null) {
            setCustomName(Component.translatable("survivor.deadmeridian.role." + Trades.ROLES[role], getCustomName()));
        }
    }

    public BlockPos bed() {
        return bed;
    }

    private void trade(ServerPlayer player, int tier) {
        if (customer != null && customer != player) {
            speak("busy", 1.0F);
            return;
        }
        if (SafeZones.get(player.serverLevel()).hostile(blockPosition(), player.getUUID())) {
            player.displayClientMessage(Component.translatable("message.deadmeridian.survivor.no_trade").withStyle(ChatFormatting.RED), true);
            return;
        }
        long today = day();
        MerchantOffers fresh = Trades.offers(role, tier, getRandom());
        if (today != stockDay || sold.length != fresh.size()) {
            stockDay = today;
            sold = new int[fresh.size()];
        }
        for (int i = 0; i < fresh.size(); i++) {
            for (int k = 0; k < sold[i]; k++) {
                fresh.get(i).increaseUses();
            }
        }
        offers = fresh;
        setTradingPlayer(player);
        player.closeContainer();
        openTradingScreen(player, getDisplayName(), 0);
    }

    @Override
    public void setTradingPlayer(Player player) {
        customer = player;
    }

    @Override
    public Player getTradingPlayer() {
        return customer;
    }

    @Override
    public MerchantOffers getOffers() {
        if (offers == null) {
            offers = new MerchantOffers();
        }
        return offers;
    }

    @Override
    public void overrideOffers(MerchantOffers replacement) {
        offers = replacement;
    }

    @Override
    public void notifyTrade(MerchantOffer offer) {
        offer.increaseUses();
        int index = getOffers().indexOf(offer);
        if (index >= 0 && index < sold.length) {
            sold[index]++;
        }
        if (customer != null) {
            addTrust(customer, 1);
        }
        playSound(SoundEvents.ITEM_PICKUP, 0.6F, 1.0F);
    }

    @Override
    public void notifyTradeUpdated(ItemStack stack) {
    }

    @Override
    public int getVillagerXp() {
        return 0;
    }

    @Override
    public void overrideXp(int xp) {
    }

    @Override
    public boolean showProgressBar() {
        return false;
    }

    @Override
    public SoundEvent getNotifyTradeSound() {
        return SoundEvents.ITEM_PICKUP;
    }

    @Override
    public boolean isClientSide() {
        return level().isClientSide();
    }

    private boolean bedFree(BlockPos pos) {
        for (Survivor other : level().getEntitiesOfClass(Survivor.class, getBoundingBox().inflate(48.0), s -> s != this)) {
            if (pos.equals(other.bed)) {
                return false;
            }
        }
        for (LivingEntity sleeper : level().getEntitiesOfClass(LivingEntity.class,
                new AABB(pos).inflate(2.0), e -> e != this && e.isSleeping())) {
            if (sleeper.getSleepingPos().map(pos::equals).orElse(false)) {
                return false;
            }
        }
        return true;
    }

    private boolean sleepable(BlockPos pos) {
        return Sleepable.is(level().getBlockState(pos));
    }

    private BlockPos anchor(BlockPos pos, BlockState state) {
        if (state.getBlock() instanceof MultiDecorBlock multi) {
            return multi.originOf(pos, state);
        }
        if (state.hasProperty(BlockStateProperties.BED_PART)
                && state.getValue(BlockStateProperties.BED_PART) == BedPart.FOOT) {
            return pos.relative(state.getValue(HorizontalDirectionalBlock.FACING));
        }
        return pos;
    }

    private BlockPos findBed() {
        BlockPos center = home != null ? home : blockPosition();
        BlockPos best = null;
        double nearest = Double.MAX_VALUE;
        for (BlockPos pos : BlockPos.betweenClosed(center.offset(-BED_REACH, -3, -BED_REACH), center.offset(BED_REACH, 3, BED_REACH))) {
            BlockState state = level().getBlockState(pos);
            if (!Sleepable.is(state)) {
                continue;
            }
            BlockPos spot = anchor(pos.immutable(), state);
            double distance = spot.distSqr(blockPosition());
            if (distance < nearest && bedFree(spot)) {
                nearest = distance;
                best = spot;
            }
        }
        return best;
    }

    private boolean bedtime() {
        if (level().isNight()) {
            return true;
        }
        long time = level().getDayTime() % 24000L;
        return child() && time >= 11500L;
    }

    private static final int BED_REACH = 40;
    private static final int ATTENTION = 600;

    private Player attending() {
        UUID id = customer != null ? customer.getUUID() : engagedBy;
        if (id == null || customer == null && tickCount > engagedUntil) {
            return null;
        }
        Player player = level().getPlayerByUUID(id);
        return player != null && player.distanceToSqr(this) < 100.0 ? player : null;
    }

    private final class AttendGoal extends Goal {
        private AttendGoal() {
            setFlags(EnumSet.of(Flag.MOVE, Flag.LOOK));
        }

        @Override
        public boolean canUse() {
            return free() && getTarget() == null && !isSleeping() && attending() != null;
        }

        @Override
        public void start() {
            getNavigation().stop();
        }

        @Override
        public void tick() {
            Player player = attending();
            if (player != null) {
                getNavigation().stop();
                getLookControl().setLookAt(player, 30.0F, 30.0F);
            }
        }
    }

    private final class SleepGoal extends Goal {
        private int cooldown;
        private int walking;

        private SleepGoal() {
            setFlags(EnumSet.of(Flag.MOVE, Flag.LOOK, Flag.JUMP));
        }

        private boolean awake() {
            return !bedtime() || mode != Mode.WANDER || !free() || getTarget() != null || customer != null || tickCount < wokenUntil;
        }

        @Override
        public boolean canUse() {
            if (awake() || --cooldown > 0) {
                return false;
            }
            cooldown = 200;
            if (bed == null || !sleepable(bed) || !bedFree(bed)) {
                bed = findBed();
            }
            return bed != null;
        }

        @Override
        public boolean canContinueToUse() {
            return !awake() && bed != null && sleepable(bed) && walking < 600;
        }

        @Override
        public void start() {
            walking = 0;
            getNavigation().moveTo(bed.getX() + 0.5, bed.getY(), bed.getZ() + 0.5, 0.7);
        }

        @Override
        public void tick() {
            if (isSleeping()) {
                return;
            }
            walking++;
            if (distanceToSqr(bed.getX() + 0.5, bed.getY(), bed.getZ() + 0.5) < 3.0) {
                getNavigation().stop();
                if (Sleepable.occupied(level(), bed, Survivor.this)) {
                    bed = null;
                    return;
                }
                startSleeping(bed);
            } else if (getNavigation().isDone() && walking % 40 == 0) {
                getNavigation().moveTo(bed.getX() + 0.5, bed.getY(), bed.getZ() + 0.5, 0.7);
            }
        }

        @Override
        public void stop() {
            if (isSleeping()) {
                stopSleeping();
            }
            if (walking >= 600) {
                bed = null;
                cooldown = 1200;
            }
        }
    }

    private void grownUp() {
        if (keepsakeFrom == null || getOffhandItem().isEmpty()) {
            return;
        }
        Player giver = level().getPlayerByUUID(keepsakeFrom);
        if (giver != null) {
            giver.sendSystemMessage(Component.translatable("message.deadmeridian.survivor.keepsake_kept", getName(),
                    getOffhandItem().getHoverName()));
        }
    }
}
