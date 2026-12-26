package com.eygarxion.deadmeridian.story;

import com.eygarxion.deadmeridian.entity.Professor;
import com.eygarxion.deadmeridian.network.RescueMarker;
import com.eygarxion.deadmeridian.registry.ModEntities;
import com.eygarxion.deadmeridian.registry.ModItems;
import com.eygarxion.deadmeridian.world.RaidManager;
import com.mojang.brigadier.CommandDispatcher;
import com.mojang.logging.LogUtils;
import net.minecraft.ChatFormatting;
import net.minecraft.commands.CommandSourceStack;
import net.minecraft.commands.Commands;
import net.minecraft.core.BlockPos;
import net.minecraft.network.chat.Component;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.world.entity.EntityType;
import net.minecraft.world.entity.item.ItemEntity;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.phys.AABB;
import net.neoforged.bus.api.SubscribeEvent;
import net.neoforged.neoforge.event.RegisterCommandsEvent;
import net.neoforged.neoforge.event.entity.living.LivingChangeTargetEvent;
import net.neoforged.neoforge.event.entity.living.LivingDropsEvent;
import net.neoforged.neoforge.event.entity.player.PlayerEvent;
import net.neoforged.neoforge.network.PacketDistributor;

import java.util.HashSet;
import java.util.Map;
import java.util.Set;
import java.util.UUID;
import java.util.function.Supplier;

public final class StoryEvents {
    public static final int WAYPOINT_ID = -4242;
    private static final Set<UUID> MARKED = new HashSet<>();
    private static final int MISSING_SCANS = 6;
    private static final org.slf4j.Logger LOGGER = LogUtils.getLogger();
    private static int missing;

    private StoryEvents() {
    }

    private static Map<Supplier<? extends EntityType<?>>, String> bosses() {
        return Map.of(ModEntities.MELTDOWN, "meltdown", ModEntities.BULWARK, "bulwark", ModEntities.ABOMINATION, "abomination", ModEntities.DRIFTER,
                "drifter", ModEntities.RUNAWAY, "runaway", ModEntities.BROOD_MOTHER, "brood_mother", ModEntities.SUBJECT_ZERO, "subject_zero");
    }

    @SubscribeEvent
    public static void onDrops(LivingDropsEvent event) {
        if (RaidManager.raidBoss(event.getEntity())) {
            return;
        }
        for (Map.Entry<Supplier<? extends EntityType<?>>, String> entry : bosses().entrySet()) {
            if (event.getEntity().getType() == entry.getKey().get()) {
                drop(event, entry.getValue());
                return;
            }
        }
    }

    public static void drop(LivingDropsEvent event, String boss) {
        var entity = event.getEntity();
        ItemEntity item = new ItemEntity(entity.level(), entity.getX(), entity.getY() + 0.5, entity.getZ(),
                new ItemStack(ModItems.DNA.get(boss).get()));
        item.setUnlimitedLifetime();
        item.setGlowingTag(true);
        event.getDrops().add(item);
    }

    @SubscribeEvent
    public static void onLogin(PlayerEvent.PlayerLoggedInEvent event) {
        if (event.getEntity() instanceof ServerPlayer player) {
            StoryProgress.sync(player);
            if (StoryProgress.owed(player)) {
                player.displayClientMessage(Component.translatable("message.deadmeridian.serum_waiting").withStyle(ChatFormatting.YELLOW), false);
            }
        }
    }

    @SubscribeEvent
    public static void onTarget(LivingChangeTargetEvent event) {
        if (event.getNewAboutToBeSetTarget() instanceof Professor) {
            event.setCanceled(true);
        }
    }

    public static void ensureProfessor(ServerLevel level) {
        StoryProgress story = StoryProgress.get(level.getServer());
        BlockPos home = story.professorHome();
        if (home == null || !level.isPositionEntityTicking(home)
                || story.professor() != null && level.getEntity(story.professor()) != null
                || !level.getEntitiesOfClass(Professor.class, new AABB(home).inflate(48.0)).isEmpty()) {
            missing = 0;
            return;
        }
        if (++missing < MISSING_SCANS) {
            return;
        }
        missing = 0;
        Professor professor = ModEntities.PROFESSOR.get().create(level);
        if (professor == null) {
            return;
        }
        professor.moveTo(home.getX() + 0.5, home.getY(), home.getZ() + 0.5, 180.0F, 0.0F);
        level.addFreshEntity(professor);
        story.professor(professor.getUUID(), home);
        LOGGER.warn("[story] The professor was missing and has been restored at {} {} {}", home.getX(), home.getY(), home.getZ());
    }

    @SubscribeEvent
    public static void onLogout(PlayerEvent.PlayerLoggedOutEvent event) {
        MARKED.remove(event.getEntity().getUUID());
    }

    @SubscribeEvent
    public static void onCommands(RegisterCommandsEvent event) {
        CommandDispatcher<CommandSourceStack> dispatcher = event.getDispatcher();
        dispatcher.register(Commands.literal("dmwaypoint").then(Commands.literal("professor").executes(ctx -> {
            ServerPlayer player = ctx.getSource().getPlayerOrException();
            BlockPos pos = ProfessorZone.locate(player.server);
            if (pos == null || !StoryProgress.has(player, Story.OPENED) && !ctx.getSource().hasPermission(2)) {
                return 0;
            }
            boolean active = MARKED.add(player.getUUID());
            if (!active) {
                MARKED.remove(player.getUUID());
            }
            PacketDistributor.sendToPlayer(player, new RescueMarker(WAYPOINT_ID, pos, active));
            player.displayClientMessage(Component.translatable(active ? "message.deadmeridian.waypoint_on" : "message.deadmeridian.waypoint_off")
                    .withStyle(ChatFormatting.YELLOW), true);
            return 1;
        })));
    }
}
