package com.eygarxion.deadmeridian.world;

import com.eygarxion.deadmeridian.block.SupplyDropBlock;
import com.eygarxion.deadmeridian.block.SupplyDropBlockEntity;
import com.eygarxion.deadmeridian.network.RescueMarker;
import com.eygarxion.deadmeridian.registry.SiteBlocks;
import net.minecraft.ChatFormatting;
import net.minecraft.core.BlockPos;
import net.minecraft.core.Direction;
import net.minecraft.core.Holder;
import net.minecraft.core.HolderLookup;
import net.minecraft.core.particles.ParticleTypes;
import net.minecraft.nbt.CompoundTag;
import net.minecraft.nbt.ListTag;
import net.minecraft.nbt.NbtUtils;
import net.minecraft.nbt.Tag;
import net.minecraft.network.chat.Component;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.sounds.SoundEvents;
import net.minecraft.sounds.SoundSource;
import net.minecraft.tags.BiomeTags;
import net.minecraft.tags.BlockTags;
import net.minecraft.util.RandomSource;
import net.minecraft.world.entity.Display;
import net.minecraft.world.entity.Entity;
import net.minecraft.world.entity.EntityType;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.level.Level;
import net.minecraft.world.level.biome.Biome;
import net.minecraft.world.level.block.Block;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.level.levelgen.Heightmap;
import net.minecraft.world.level.saveddata.SavedData;
import net.neoforged.bus.api.SubscribeEvent;
import net.neoforged.neoforge.event.entity.EntityJoinLevelEvent;
import net.neoforged.neoforge.event.server.ServerStoppedEvent;
import net.neoforged.neoforge.event.tick.LevelTickEvent;
import net.neoforged.neoforge.network.PacketDistributor;

import java.util.ArrayList;
import java.util.HashMap;
import java.util.HashSet;
import java.util.Iterator;
import java.util.List;
import java.util.Map;
import java.util.Set;
import java.util.UUID;

public final class Airdrops {
    private static final String NAME = "deadmeridian_airdrops";
    private static final String TAG = "deadmeridian_airdrop";
    private static final int MARKER = -70000;
    private static final int FALL_TICKS = 240;
    private static final double FALL_STEP = 0.2;
    private static final int NEAR = 320;
    private static final int FAR = 420;
    private static final int RADIO_TICKS = 135;
    private static final Map<Integer, Display.BlockDisplay> FALLING = new HashMap<>();
    private static final Map<Integer, Set<UUID>> MARKED = new HashMap<>();

    private Airdrops() {
    }

    public static void call(ServerLevel level, BlockPos station, Player caller) {
        Schedule schedule = schedule(level);
        int min = AirdropConfig.minTicks();
        int wait = min + level.random.nextInt(Math.max(1, AirdropConfig.maxTicks() - min + 1));
        schedule.drops.add(new Drop(schedule.next++, station.immutable(), target(level, station), level.getGameTime(), level.getGameTime() + wait, false,
                caller.getUUID()));
        schedule.setDirty();
    }

    public static void opened(ServerLevel level, BlockPos pos) {
        Schedule schedule = schedule(level);
        if (schedule.drops.removeIf(drop -> drop.landed && drop.target.equals(pos) && unmark(level, drop))) {
            schedule.setDirty();
        }
    }

    @SubscribeEvent
    public static void onTick(LevelTickEvent.Post event) {
        if (!(event.getLevel() instanceof ServerLevel level) || level.dimension() != Level.OVERWORLD) {
            return;
        }
        Schedule schedule = schedule(level);
        if (schedule.drops.isEmpty()) {
            return;
        }
        long now = level.getGameTime();
        for (Iterator<Drop> iterator = schedule.drops.iterator(); iterator.hasNext(); ) {
            Drop drop = iterator.next();
            if (!drop.landed) {
                report(level, drop, now);
                if (now >= drop.due) {
                    land(level, drop);
                    schedule.setDirty();
                } else if (drop.due - now <= FALL_TICKS) {
                    descend(level, drop, now);
                }
                continue;
            }
            if (now % 20 != 0) {
                continue;
            }
            if (Chunks.ready(level, drop.target) && !level.getBlockState(drop.target).is(SiteBlocks.SUPPLY_DROP.get())) {
                unmark(level, drop);
                iterator.remove();
                schedule.setDirty();
                continue;
            }
            mark(level, drop);
            smoke(level, drop);
        }
    }

    @SubscribeEvent
    public static void onJoin(EntityJoinLevelEvent event) {
        if (event.loadedFromDisk() && event.getEntity() instanceof Display.BlockDisplay && event.getEntity().getTags().contains(TAG)) {
            event.setCanceled(true);
        }
    }

    @SubscribeEvent
    public static void onStopped(ServerStoppedEvent event) {
        FALLING.clear();
        MARKED.clear();
    }

    private static void report(ServerLevel level, Drop drop, long now) {
        if (now - drop.called != RADIO_TICKS) {
            return;
        }
        ServerPlayer caller = drop.caller == null ? null : level.getServer().getPlayerList().getPlayer(drop.caller);
        Component news = Component.translatable("message.deadmeridian.drop_heard", drop.target.getX(), drop.target.getY(), drop.target.getZ());
        for (ServerPlayer player : level.players()) {
            if (player == caller) {
                player.sendSystemMessage(news.copy().withStyle(ChatFormatting.GOLD));
            } else if (within(player, drop.station, NEAR)) {
                player.sendSystemMessage((caller == null ? news.copy() : Component.translatable("chat.type.text", caller.getDisplayName(), news))
                        .withStyle(ChatFormatting.GOLD));
            }
        }
    }

    private static void descend(ServerLevel level, Drop drop, long now) {
        double height = (drop.due - now) * FALL_STEP;
        Display.BlockDisplay display = FALLING.get(drop.id);
        if (drop.due - now == FALL_TICKS) {
            tell(level, drop.target, Component.translatable("message.deadmeridian.drop_falling"));
            level.playSound(null, drop.target.above(60), SoundEvents.ELYTRA_FLYING, SoundSource.AMBIENT, 8.0F, 0.6F);
        }
        if (!Chunks.ready(level, drop.target)) {
            return;
        }
        if (display == null || display.isRemoved()) {
            display = EntityType.BLOCK_DISPLAY.create(level);
            if (display == null) {
                return;
            }
            CompoundTag tag = new CompoundTag();
            tag.put("block_state", NbtUtils.writeBlockState(SiteBlocks.SUPPLY_DROP.get().defaultBlockState()
                    .setValue(SupplyDropBlock.FALLING, true)));
            tag.putInt("teleport_duration", 2);
            tag.putFloat("view_range", 4.0F);
            display.load(tag);
            display.addTag(TAG);
            display.setPos(drop.target.getX(), drop.target.getY() + height, drop.target.getZ());
            level.addFreshEntity(display);
            FALLING.put(drop.id, display);
            return;
        }
        display.setPos(drop.target.getX(), drop.target.getY() + height, drop.target.getZ());
    }

    private static void land(ServerLevel level, Drop drop) {
        Entity display = FALLING.remove(drop.id);
        if (display != null) {
            display.discard();
        }
        level.getChunkAt(drop.target);
        if (!suits(level, drop.target, 2)) {
            unmark(level, drop);
            drop.target = nearby(level, drop.target);
        }
        BlockPos pos = drop.target;
        level.setBlock(pos,
                SiteBlocks.SUPPLY_DROP.get().defaultBlockState().setValue(SupplyDropBlock.FACING,
                        Direction.Plane.HORIZONTAL.getRandomDirection(level.random)), Block.UPDATE_ALL);
        if (level.getBlockEntity(pos) instanceof SupplyDropBlockEntity crate) {
            crate.setLootTable(SupplyDropBlockEntity.LOOT, level.random.nextLong());
            crate.setChanged();
        }
        drop.landed = true;
        level.playSound(null, pos, SoundEvents.ANVIL_LAND, SoundSource.BLOCKS, 1.5F, 0.6F);
        level.sendParticles(ParticleTypes.POOF, pos.getX() + 0.5, pos.getY() + 0.2, pos.getZ() + 0.5, 40, 1.2, 0.2, 1.2, 0.05);
        Component landed = Component.translatable("message.deadmeridian.drop_landed", pos.getX(), pos.getY(), pos.getZ());
        tell(level, pos, landed);
        ServerPlayer caller = drop.caller == null ? null : level.getServer().getPlayerList().getPlayer(drop.caller);
        if (caller != null && (caller.level() != level || !within(caller, pos, NEAR))) {
            caller.sendSystemMessage(landed.copy().withStyle(ChatFormatting.GOLD));
        }
        mark(level, drop);
    }

    private static void tell(ServerLevel level, BlockPos pos, Component text) {
        for (ServerPlayer player : level.players()) {
            if (within(player, pos, NEAR)) {
                player.sendSystemMessage(text.copy().withStyle(ChatFormatting.GOLD));
            }
        }
    }

    private static boolean within(ServerPlayer player, BlockPos pos, int reach) {
        double dx = player.getX() - pos.getX();
        double dz = player.getZ() - pos.getZ();
        return dx * dx + dz * dz <= (double) reach * reach;
    }

    private static void mark(ServerLevel level, Drop drop) {
        Set<UUID> marked = MARKED.computeIfAbsent(drop.id, id -> new HashSet<>());
        marked.removeIf(id -> level.getServer().getPlayerList().getPlayer(id) == null);
        for (ServerPlayer player : level.getServer().getPlayerList().getPlayers()) {
            boolean here = player.level() == level;
            boolean called = here && player.getUUID().equals(drop.caller);
            if (here && (called || within(player, drop.target, NEAR)) && marked.add(player.getUUID())) {
                PacketDistributor.sendToPlayer(player, new RescueMarker(MARKER - drop.id, drop.target, true));
            } else if (!called && (!here || !within(player, drop.target, FAR)) && marked.remove(player.getUUID())) {
                PacketDistributor.sendToPlayer(player, new RescueMarker(MARKER - drop.id, drop.target, false));
            }
        }
    }

    private static boolean unmark(ServerLevel level, Drop drop) {
        Set<UUID> marked = MARKED.remove(drop.id);
        if (marked != null) {
            for (UUID id : marked) {
                ServerPlayer player = level.getServer().getPlayerList().getPlayer(id);
                if (player != null) {
                    PacketDistributor.sendToPlayer(player, new RescueMarker(MARKER - drop.id, drop.target, false));
                }
            }
        }
        return true;
    }

    private static void smoke(ServerLevel level, Drop drop) {
        for (ServerPlayer player : level.players()) {
            if (within(player, drop.target, NEAR)) {
                for (int i = 0; i < 3; i++) {
                    level.sendParticles(player, ParticleTypes.CAMPFIRE_SIGNAL_SMOKE, true, drop.target.getX() + 0.5,
                            drop.target.getY() + 1.0 + i * 5, drop.target.getZ() + 0.5, 1, 0.15, 0.4, 0.15, 0.02);
                }
            }
        }
    }

    private static BlockPos target(ServerLevel level, BlockPos station) {
        RandomSource random = level.random;
        int min = AirdropConfig.minDistance();
        int span = AirdropConfig.maxDistance() - min;
        BlockPos spare = null;
        int loaded = 0;
        for (int i = 0; i < 48 && loaded < 6; i++) {
            double angle = random.nextDouble() * Math.PI * 2.0;
            double reach = min + 12 + random.nextDouble() * Math.max(1, span - 24);
            int x = station.getX() + (int) (Math.cos(angle) * reach);
            int z = station.getZ() + (int) (Math.sin(angle) * reach);
            if (!level.getWorldBorder().isWithinBounds(x, z) || wet(level, x, z)) {
                continue;
            }
            loaded++;
            int cornerX = (x >> 4 << 4) + 2;
            int cornerZ = (z >> 4 << 4) + 2;
            for (int slope = 1; slope <= 3; slope++) {
                for (int j = 0; j < 10; j++) {
                    BlockPos pos = surface(level, cornerX + random.nextInt(12), cornerZ + random.nextInt(12));
                    if (suits(level, pos, slope)) {
                        return pos;
                    }
                    if (spare == null && suits(level, pos, 16)) {
                        spare = pos;
                    }
                }
            }
        }
        if (spare != null) {
            return spare;
        }
        for (int ring = 1; ring <= 24; ring++) {
            for (int i = 0; i < ring * 8; i++) {
                double angle = i * Math.PI * 2.0 / (ring * 8);
                BlockPos pos = surface(level, station.getX() + (int) (Math.cos(angle) * ring * 2),
                        station.getZ() + (int) (Math.sin(angle) * ring * 2));
                if (pos.getY() <= station.getY() && suits(level, pos, 4)) {
                    return pos;
                }
            }
        }
        BlockPos top = surface(level, station.getX(), station.getZ());
        return top.getY() < level.getMaxBuildHeight() - 1 ? top : station.above();
    }

    private static BlockPos nearby(ServerLevel level, BlockPos centre) {
        for (int slope = 2; slope <= 16; slope *= 2) {
            for (int i = 0; i < 24; i++) {
                BlockPos pos = surface(level, centre.getX() + level.random.nextInt(25) - 12, centre.getZ() + level.random.nextInt(25) - 12);
                if (suits(level, pos, slope)) {
                    return pos;
                }
            }
        }
        return surface(level, centre.getX(), centre.getZ());
    }

    private static boolean wet(ServerLevel level, int x, int z) {
        Holder<Biome> biome = level.getChunkSource().getGenerator().getBiomeSource()
                .getNoiseBiome(x >> 2, level.getSeaLevel() >> 2, z >> 2, level.getChunkSource().randomState().sampler());
        return biome.is(BiomeTags.IS_OCEAN) || biome.is(BiomeTags.IS_RIVER);
    }

    private static BlockPos surface(ServerLevel level, int x, int z) {
        level.getChunk(x >> 4, z >> 4);
        return new BlockPos(x, level.getHeight(Heightmap.Types.MOTION_BLOCKING_NO_LEAVES, x, z), z);
    }

    private static boolean suits(ServerLevel level, BlockPos pos, int slope) {
        if (!level.getWorldBorder().isWithinBounds(pos) || pos.getY() >= level.getMaxBuildHeight() - 2) {
            return false;
        }
        BlockState floor = level.getBlockState(pos.below());
        if (!floor.isFaceSturdy(level, pos.below(), Direction.UP) || floor.is(BlockTags.LEAVES) || floor.is(BlockTags.LOGS)
                || !floor.getFluidState().isEmpty() || !level.getBlockState(pos).canBeReplaced() || !level.getFluidState(pos).isEmpty()
                || !level.getBlockState(pos.above()).canBeReplaced()) {
            return false;
        }
        int open = 0;
        for (Direction side : Direction.Plane.HORIZONTAL) {
            BlockPos next = surface(level, pos.getX() + side.getStepX(), pos.getZ() + side.getStepZ());
            if (Math.abs(next.getY() - pos.getY()) <= slope && level.getFluidState(next.below()).isEmpty()) {
                open++;
            }
        }
        return open >= 3;
    }

    private static Schedule schedule(ServerLevel level) {
        return level.getDataStorage().computeIfAbsent(new SavedData.Factory<>(Schedule::new, Schedule::load), NAME);
    }

    private static final class Drop {
        private final int id;
        private final BlockPos station;
        private BlockPos target;
        private final long called;
        private final long due;
        private boolean landed;
        private final UUID caller;

        private Drop(int id, BlockPos station, BlockPos target, long called, long due, boolean landed, UUID caller) {
            this.id = id;
            this.station = station;
            this.target = target;
            this.called = called;
            this.due = due;
            this.landed = landed;
            this.caller = caller;
        }
    }

    private static final class Schedule extends SavedData {
        private final List<Drop> drops = new ArrayList<>();
        private int next;

        private static Schedule load(CompoundTag tag, HolderLookup.Provider registries) {
            Schedule schedule = new Schedule();
            schedule.next = tag.getInt("next");
            for (Tag entry : tag.getList("drops", Tag.TAG_COMPOUND)) {
                CompoundTag drop = (CompoundTag) entry;
                schedule.drops.add(new Drop(drop.getInt("id"), BlockPos.of(drop.getLong("station")), BlockPos.of(drop.getLong("target")),
                        drop.getLong("called"), drop.getLong("due"), drop.getBoolean("landed"),
                        drop.hasUUID("caller") ? drop.getUUID("caller") : null));
            }
            return schedule;
        }

        @Override
        public CompoundTag save(CompoundTag tag, HolderLookup.Provider registries) {
            ListTag saved = new ListTag();
            for (Drop drop : drops) {
                CompoundTag entry = new CompoundTag();
                entry.putInt("id", drop.id);
                entry.putLong("station", drop.station.asLong());
                entry.putLong("target", drop.target.asLong());
                entry.putLong("called", drop.called);
                entry.putLong("due", drop.due);
                entry.putBoolean("landed", drop.landed);
                if (drop.caller != null) {
                    entry.putUUID("caller", drop.caller);
                }
                saved.add(entry);
            }
            tag.put("drops", saved);
            tag.putInt("next", next);
            return tag;
        }
    }
}
