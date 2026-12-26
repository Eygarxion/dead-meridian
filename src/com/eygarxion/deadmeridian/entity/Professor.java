package com.eygarxion.deadmeridian.entity;

import com.eygarxion.deadmeridian.network.ProfessorSpeech;
import com.eygarxion.deadmeridian.network.ProfessorView;
import com.eygarxion.deadmeridian.registry.ModItems;
import com.eygarxion.deadmeridian.story.DnaSampleItem;
import com.eygarxion.deadmeridian.story.ProfessorZone;
import com.eygarxion.deadmeridian.story.Story;
import com.eygarxion.deadmeridian.story.StoryProgress;
import com.eygarxion.deadmeridian.story.StoryTeams;
import net.minecraft.ChatFormatting;
import net.minecraft.core.BlockPos;
import net.minecraft.nbt.CompoundTag;
import net.minecraft.nbt.NbtUtils;
import net.minecraft.network.chat.Component;
import net.minecraft.network.syncher.EntityDataAccessor;
import net.minecraft.network.syncher.EntityDataSerializers;
import net.minecraft.network.syncher.SynchedEntityData;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.sounds.SoundEvents;
import net.minecraft.sounds.SoundSource;
import net.minecraft.tags.DamageTypeTags;
import net.minecraft.world.InteractionHand;
import net.minecraft.world.InteractionResult;
import net.minecraft.world.damagesource.DamageSource;
import net.minecraft.world.effect.MobEffectInstance;
import net.minecraft.world.entity.Entity;
import net.minecraft.world.entity.EntityType;
import net.minecraft.world.entity.Mob;
import net.minecraft.world.entity.PathfinderMob;
import net.minecraft.world.entity.ai.attributes.AttributeSupplier;
import net.minecraft.world.entity.ai.attributes.Attributes;
import net.minecraft.world.entity.ai.goal.LookAtPlayerGoal;
import net.minecraft.world.entity.ai.goal.RandomLookAroundGoal;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.level.Level;
import net.neoforged.neoforge.fluids.FluidType;
import net.neoforged.neoforge.network.PacketDistributor;

import java.util.ArrayDeque;
import java.util.ArrayList;
import java.util.Deque;
import java.util.HashMap;
import java.util.List;
import java.util.Map;
import java.util.UUID;

public class Professor extends PathfinderMob {
    public static final byte ACT_TALK = 0;
    public static final byte ACT_DELIVER = 1;
    public static final byte ACT_REPLAY = 10;
    public static final int REPLAY_INTRO = 0;
    public static final int REPLAY_FINAL = 8;
    private static final int TALK_LINES = 8;
    private static final int SCOLD_LINES = 4;
    private static final int FINAL_LINES = 9;
    private static final double HEARING = 24.0;
    private static final int ZONE_REACH = 96;
    private static final String GIFT_LINE = "final7";

    private static final EntityDataAccessor<Boolean> TALKING = SynchedEntityData.defineId(Professor.class,
            EntityDataSerializers.BOOLEAN);

    private static final class Replay {
        private final Deque<String> queue = new ArrayDeque<>();
        private int next;
    }

    private final Deque<String> queue = new ArrayDeque<>();
    private final Map<UUID, Replay> replays = new HashMap<>();
    private UUID audience;
    private int nextLine;
    private int lastTalk = -1;
    private boolean gift;
    private BlockPos home;

    public Professor(EntityType<? extends Professor> type, Level level) {
        super(type, level);
        setPersistenceRequired();
    }

    public static AttributeSupplier.Builder createAttributes() {
        return Mob.createMobAttributes().add(Attributes.MAX_HEALTH, 40.0).add(Attributes.MOVEMENT_SPEED, 0.0)
                .add(Attributes.KNOCKBACK_RESISTANCE, 1.0);
    }

    @Override
    protected void defineSynchedData(SynchedEntityData.Builder builder) {
        super.defineSynchedData(builder);
        builder.define(TALKING, false);
    }

    public boolean talking() {
        return entityData.get(TALKING);
    }

    @Override
    protected void registerGoals() {
        goalSelector.addGoal(1, new LookAtPlayerGoal(this, Player.class, 10.0F, 1.0F));
        goalSelector.addGoal(2, new RandomLookAroundGoal(this));
    }

    @Override
    public boolean isInvulnerableTo(DamageSource source) {
        return !source.is(DamageTypeTags.BYPASSES_INVULNERABILITY);
    }

    @Override
    public boolean isPushable() {
        return false;
    }

    @Override
    public boolean isPushedByFluid(FluidType type) {
        return false;
    }

    @Override
    public boolean canBeLeashed() {
        return false;
    }

    @Override
    public boolean startRiding(Entity vehicle, boolean force) {
        return false;
    }

    @Override
    public boolean canChangeDimensions(Level from, Level to) {
        return false;
    }

    @Override
    public boolean fireImmune() {
        return true;
    }

    @Override
    public boolean canBeAffected(MobEffectInstance effect) {
        return false;
    }

    @Override
    public boolean removeWhenFarAway(double distance) {
        return false;
    }

    @Override
    public boolean requiresCustomPersistence() {
        return true;
    }

    @Override
    public void addAdditionalSaveData(CompoundTag tag) {
        super.addAdditionalSaveData(tag);
        if (home != null) {
            tag.put("Home", NbtUtils.writeBlockPos(home));
        }
    }

    @Override
    public void readAdditionalSaveData(CompoundTag tag) {
        super.readAdditionalSaveData(tag);
        home = NbtUtils.readBlockPos(tag, "Home").orElse(null);
    }

    @Override
    protected InteractionResult mobInteract(Player player, InteractionHand hand) {
        if (player instanceof ServerPlayer server) {
            if (StoryProgress.has(server, Story.OPENED)) {
                if (!gift) {
                    handOver(server);
                }
                open(server);
            } else {
                server.displayClientMessage(Component.translatable("message.deadmeridian.professor_ignores"), true);
            }
        }
        return InteractionResult.sidedSuccess(level().isClientSide());
    }

    public void open(ServerPlayer player) {
        int flags = StoryProgress.flags(player) | (StoryProgress.owed(player) ? Story.OWED : 0);
        PacketDistributor.sendToPlayer(player, new ProfessorView(getId(), flags, speaking()));
    }

    public boolean speaking() {
        return !queue.isEmpty() || tickCount < nextLine;
    }

    public void command(ServerPlayer player, byte action) {
        if (distanceToSqr(player) > 64.0) {
            return;
        }
        int flags = StoryProgress.flags(player);
        if ((flags & Story.OPENED) == 0 || speaking()) {
            return;
        }
        if (action >= ACT_REPLAY) {
            replay(player, action - ACT_REPLAY, flags);
            return;
        }
        if ((flags & Story.MET) == 0) {
            StoryProgress.add(player, Story.MET);
            say(player, List.of("intro0", "intro1", "intro2"));
        } else if ((flags & Story.ALL_DNA) == Story.ALL_DNA && (flags & Story.CURED) == 0) {
            finish(player, new ArrayList<>());
        } else if (action == ACT_TALK) {
            if ((flags & Story.CURED) != 0) {
                say(player, List.of("done" + random.nextInt(2)));
            } else {
                int line;
                do {
                    line = random.nextInt(TALK_LINES);
                } while (line == lastTalk);
                lastTalk = line;
                say(player, List.of("talk" + line));
            }
        } else if (action == ACT_DELIVER) {
            deliver(player, flags);
        }
        open(player);
    }

    private void deliver(ServerPlayer player, int flags) {
        boolean duplicate = false;
        for (int slot = 0; slot < player.getInventory().getContainerSize(); slot++) {
            ItemStack stack = player.getInventory().getItem(slot);
            if (!(stack.getItem() instanceof DnaSampleItem dna)) {
                continue;
            }
            int bit = 1 << dna.index();
            if ((flags & bit) != 0) {
                duplicate = true;
                continue;
            }
            stack.shrink(1);
            StoryProgress.add(player, bit);
            level().playSound(null, this, SoundEvents.BREWING_STAND_BREW, SoundSource.NEUTRAL, 0.8F, 1.1F);
            List<String> lines = new ArrayList<>(lines(dna.index() + 1));
            if (((flags | bit) & Story.ALL_DNA) == Story.ALL_DNA && (flags & Story.CURED) == 0) {
                finish(player, lines);
            } else {
                say(player, lines);
            }
            return;
        }
        say(player, List.of(duplicate ? "dup0" : "scold" + random.nextInt(SCOLD_LINES)));
    }

    private void finish(ServerPlayer player, List<String> lines) {
        lines.addAll(lines(REPLAY_FINAL));
        StoryProgress.complete(player);
        say(player, lines);
        gift = true;
    }

    private void handOver(ServerPlayer player) {
        if (!StoryProgress.owed(player)) {
            return;
        }
        if (player.getInventory().add(new ItemStack(ModItems.MERIDIAN_SERUM.get()))) {
            StoryProgress.claim(player);
            player.displayClientMessage(Component.translatable("message.deadmeridian.serum_given").withStyle(ChatFormatting.GREEN), false);
        } else {
            player.displayClientMessage(Component.translatable("message.deadmeridian.serum_full").withStyle(ChatFormatting.YELLOW), false);
        }
    }

    private static List<String> lines(int record) {
        List<String> lines = new ArrayList<>();
        if (record == REPLAY_INTRO) {
            lines.addAll(List.of("intro0", "intro1", "intro2"));
        } else if (record == REPLAY_FINAL) {
            for (int i = 0; i < FINAL_LINES; i++) {
                lines.add("final" + i);
            }
        } else if (record > 0 && record <= Story.BOSSES.size()) {
            String boss = Story.BOSSES.get(record - 1);
            for (int i = 0; ProfessorLines.DURATION.containsKey(boss + i); i++) {
                lines.add(boss + i);
            }
        }
        return lines;
    }

    private static boolean unlocked(int record, int flags) {
        if (record == REPLAY_INTRO) {
            return (flags & Story.MET) != 0;
        }
        if (record == REPLAY_FINAL) {
            return (flags & Story.CURED) != 0;
        }
        return record > 0 && record <= Story.BOSSES.size() && (flags & 1 << record - 1) != 0;
    }

    private void replay(ServerPlayer player, int record, int flags) {
        if (!unlocked(record, flags)) {
            return;
        }
        Replay replay = new Replay();
        replay.queue.addAll(lines(record));
        replay.next = tickCount;
        replays.put(player.getUUID(), replay);
    }

    private void say(ServerPlayer speaker, List<String> keys) {
        queue.clear();
        queue.addAll(keys);
        audience = StoryTeams.group(speaker);
        replays.clear();
        nextLine = tickCount;
        gift = false;
    }

    @Override
    public void aiStep() {
        super.aiStep();
        if (!(level() instanceof ServerLevel server)) {
            return;
        }
        if (tickCount % 100 == 7) {
            anchor(server);
        }
        boolean busy = speaking();
        if (busy != talking()) {
            entityData.set(TALKING, busy);
        }
        if (!replays.isEmpty()) {
            replays.entrySet().removeIf(entry -> !step(server, entry.getKey(), entry.getValue()));
        }
        if (queue.isEmpty() || tickCount < nextLine) {
            return;
        }
        String key = queue.poll();
        nextLine = tickCount + ProfessorLines.duration(key);
        ProfessorSpeech speech = new ProfessorSpeech(getId(), key);
        boolean give = gift && GIFT_LINE.equals(key);
        for (ServerPlayer player : server.players()) {
            if (player.distanceToSqr(this) <= HEARING * HEARING && StoryTeams.group(player).equals(audience)) {
                PacketDistributor.sendToPlayer(player, speech);
                if (give) {
                    handOver(player);
                }
            }
        }
        if (give || queue.isEmpty()) {
            gift = false;
        }
    }

    private boolean step(ServerLevel level, UUID id, Replay replay) {
        if (!(level.getPlayerByUUID(id) instanceof ServerPlayer player) || player.distanceToSqr(this) > HEARING * HEARING) {
            return false;
        }
        if (tickCount < replay.next) {
            return true;
        }
        if (replay.queue.isEmpty()) {
            return false;
        }
        String key = replay.queue.poll();
        replay.next = tickCount + ProfessorLines.duration(key);
        PacketDistributor.sendToPlayer(player, new ProfessorSpeech(getId(), key));
        return true;
    }

    private void anchor(ServerLevel level) {
        if (home == null) {
            home = blockPosition();
        }
        if (distanceToSqr(home.getX() + 0.5, home.getY(), home.getZ() + 0.5) > 9.0) {
            teleportTo(home.getX() + 0.5, home.getY(), home.getZ() + 0.5);
        }
        if (level.dimension() != Level.OVERWORLD) {
            return;
        }
        BlockPos site = ProfessorZone.locate(level.getServer());
        if (site == null || Math.abs(site.getX() - home.getX()) > ZONE_REACH || Math.abs(site.getZ() - home.getZ()) > ZONE_REACH) {
            return;
        }
        StoryProgress story = StoryProgress.get(level.getServer());
        UUID known = story.professor();
        if (getUUID().equals(known)) {
            if (!home.equals(story.professorHome())) {
                story.professor(getUUID(), home);
            }
        } else if (known != null && level.getEntity(known) instanceof Professor other && other.isAlive()) {
            discard();
        } else {
            story.professor(getUUID(), home);
        }
    }

    @Override
    public Component getDisplayName() {
        return super.getDisplayName().copy().withStyle(ChatFormatting.GOLD);
    }
}
