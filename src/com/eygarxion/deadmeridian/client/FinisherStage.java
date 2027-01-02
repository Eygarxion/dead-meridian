package com.eygarxion.deadmeridian.client;

import com.eygarxion.deadmeridian.DeadMeridian;
import com.eygarxion.deadmeridian.client.rig.Casting;
import com.eygarxion.deadmeridian.client.rig.Performance;
import com.eygarxion.deadmeridian.client.rig.Puppet;
import com.eygarxion.deadmeridian.compat.Gore;
import com.eygarxion.deadmeridian.entity.Snare;
import com.eygarxion.deadmeridian.finisher.FinisherClips;
import com.eygarxion.deadmeridian.network.FinisherStart;
import com.mojang.blaze3d.vertex.PoseStack;
import net.minecraft.client.Minecraft;
import net.minecraft.client.model.EntityModel;
import net.minecraft.client.model.HumanoidModel;
import net.minecraft.client.multiplayer.ClientLevel;
import net.minecraft.client.renderer.entity.layers.CapeLayer;
import net.minecraft.client.renderer.entity.layers.ElytraLayer;
import net.minecraft.client.renderer.entity.layers.ParrotOnShoulderLayer;
import net.minecraft.client.renderer.entity.layers.RenderLayer;
import net.minecraft.core.BlockPos;
import net.minecraft.core.Direction;
import net.minecraft.util.Mth;
import net.minecraft.world.entity.Entity;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.level.Level;
import net.minecraft.world.phys.AABB;
import net.minecraft.world.phys.Vec3;
import net.minecraft.world.phys.shapes.CollisionContext;
import net.minecraft.world.phys.shapes.VoxelShape;
import net.neoforged.api.distmarker.Dist;
import net.neoforged.bus.api.EventPriority;
import net.neoforged.bus.api.SubscribeEvent;
import net.neoforged.fml.common.EventBusSubscriber;
import net.neoforged.neoforge.client.event.ClientTickEvent;
import net.neoforged.neoforge.client.event.RenderLivingEvent;
import org.joml.Matrix4f;
import org.joml.Vector3f;

import java.util.ArrayList;
import java.util.List;

public final class FinisherStage {
    private static final int REACH = 6;
    private static final int LINGER = 60;
    private static final double FAR = 6.0;
    private static final List<Show> SHOWS = new ArrayList<>();
    private static final Matrix4f CARRY = new Matrix4f();
    private static Entity carried;

    private FinisherStage() {
    }

    public static final class Show {
        public final FinisherClips.Clip clip;
        public final int performer;
        public final int victim;
        public final Vec3 origin;
        public final float yaw;
        public final Performance performance;
        private final Level level;
        private final boolean seenVictim;
        private final boolean seenPerformer;
        private float ending = 1.0F;
        private float endingO = 1.0F;
        private boolean broken;

        private Show(FinisherStart start, LivingEntity performer, LivingEntity victim) {
            clip = FinisherClips.get(start.clip());
            this.performer = start.player();
            this.victim = start.target();
            level = performer.level();
            origin = new Vec3(start.x(), start.y(), start.z());
            yaw = start.yaw();
            performance = Casting.cast(clip.script, performer, victim, start.gap(), start.rise(), yaw, blocks(performer.level(), origin));
            seenVictim = victim.noCulling;
            seenPerformer = performer.noCulling;
            victim.noCulling = true;
            performer.noCulling = true;
        }

        public float time(float partial) {
            return Math.max(0.0F, performance.ticks() - 1 + partial);
        }

        public float weight(boolean player, float partial) {
            float time = time(partial);
            float in = Mth.clamp(time / 5.0F, 0.0F, 1.0F);
            float out = player ? Mth.clamp((clip.length - time) / 7.0F, 0.0F, 1.0F) : 1.0F;
            float weight = Math.min(in, out) * Mth.lerp(partial, endingO, ending);
            return weight * weight * (3.0F - 2.0F * weight);
        }

        public boolean playing() {
            return performance.ticks() < clip.length && !broken;
        }

        private boolean fading() {
            return broken && endingO > 0.0F && performance.ticks() < clip.length;
        }

        public Vec3 world(Vector3f at) {
            Vector3f turned = at.rotateY((180.0F - yaw) * Mth.DEG_TO_RAD, new Vector3f());
            return origin.add(turned.x, turned.y, turned.z);
        }

        public Vec3 end(float part) {
            float turn = yaw * Mth.DEG_TO_RAD;
            float ahead = clip.endAhead * part;
            float side = clip.endSide * part;
            return origin.add(-Mth.sin(turn) * ahead - Mth.cos(turn) * side, 0.0, Mth.cos(turn) * ahead - Mth.sin(turn) * side);
        }

        public Matrix4f shift(LivingEntity entity, boolean player, float partial) {
            float unit = 16.0F / (player ? performance.performer : performance.victim).scale;
            Vec3 drawn = entity.getPosition(partial);
            float turn = Mth.rotLerp(partial, entity.yBodyRotO, entity.yBodyRot);
            Matrix4f shift = new Matrix4f().rotationY((turn - 180.0F) * Mth.DEG_TO_RAD)
                    .translate((float) (origin.x - drawn.x) * unit, (float) (origin.y - drawn.y) * unit, (float) (origin.z - drawn.z) * unit)
                    .rotateY((180.0F - yaw) * Mth.DEG_TO_RAD);
            Matrix4f base = new Matrix4f(player ? performance.performer.base() : performance.victim.base());
            base.setTranslation(base.m30() * unit, base.m31() * unit, base.m32() * unit);
            return shift.mul(base);
        }

        private boolean tick(ClientLevel level) {
            if (level != this.level) {
                broken = true;
                return true;
            }
            performance.tick();
            endingO = ending;
            Entity body = level.getEntity(victim);
            Entity player = level.getEntity(performer);
            int ticks = performance.ticks();
            LivingEntity target = body instanceof LivingEntity living && !living.isRemoved() ? living : null;
            if (player == null || player.isRemoved() || !((LivingEntity) player).isAlive() || player.position().distanceToSqr(origin) > FAR * FAR
                    || (target == null ? ticks <= clip.kill + 2 : ticks > clip.kill + 25 && target.isAlive())) {
                broken = true;
            }
            if (broken && (target == null || target.isAlive())) {
                ending = Math.max(0.0F, ending - 0.2F);
                if (endingO <= 0.0F) {
                    return finish(player, target);
                }
            } else if (target == null) {
                return !playing() && finish(player, null);
            } else if (ticks > 1) {
                follow(target);
            }
            if (ticks > clip.length && player != null) {
                player.noCulling = seenPerformer;
            }
            return ticks > clip.length + (target != null && Gore.hasBody(target) ? 0 : LINGER) && finish(player, target);
        }

        private void follow(LivingEntity target) {
            Vec3 at = world(performance.victim(1.0F));
            double floor = Math.min(at.y, target.getY() + 0.6);
            Vec3 was = target.position();
            target.lerpTo(at.x, floor, at.z, target.getYRot(), target.getXRot(), 1);
            target.setPos(at.x, floor, at.z);
            target.xo = target.xOld = was.x;
            target.yo = target.yOld = was.y;
            target.zo = target.zOld = was.z;
        }

        private boolean finish(Entity player, Entity target) {
            if (player != null) {
                player.noCulling = seenPerformer;
            }
            if (target != null) {
                target.noCulling = seenVictim;
            }
            return true;
        }
    }

    private static float[] blocks(Level level, Vec3 origin) {
        List<AABB> found = new ArrayList<>();
        BlockPos middle = BlockPos.containing(origin);
        for (BlockPos pos : BlockPos.betweenClosed(middle.offset(-REACH, -4, -REACH), middle.offset(REACH, 3, REACH))) {
            VoxelShape shape = level.getBlockState(pos).getCollisionShape(level, pos, CollisionContext.empty());
            if (shape.isEmpty() || buried(level, pos)) {
                continue;
            }
            for (AABB box : shape.toAabbs()) {
                found.add(box.move(pos));
            }
        }
        float[] boxes = new float[found.size() * 6];
        int at = 0;
        for (AABB box : found) {
            boxes[at++] = (float) (box.minX - origin.x);
            boxes[at++] = (float) (box.minY - origin.y);
            boxes[at++] = (float) (box.minZ - origin.z);
            boxes[at++] = (float) (box.maxX - origin.x);
            boxes[at++] = (float) (box.maxY - origin.y);
            boxes[at++] = (float) (box.maxZ - origin.z);
        }
        return boxes;
    }

    private static boolean buried(Level level, BlockPos pos) {
        for (Direction side : Direction.values()) {
            BlockPos next = pos.relative(side);
            if (side != Direction.DOWN && !level.getBlockState(next).isCollisionShapeFullBlock(level, next)) {
                return false;
            }
        }
        return true;
    }

    public static Show start(FinisherStart start) {
        ClientLevel level = Minecraft.getInstance().level;
        if (level == null || !(level.getEntity(start.player()) instanceof LivingEntity performer)
                || !(level.getEntity(start.target()) instanceof LivingEntity victim)) {
            return null;
        }
        SHOWS.removeIf(show -> show.performer == start.player() && show.clip.length <= show.performance.ticks() || show.victim == start.target());
        PackModels.rest();
        Show show = new Show(start, performer, victim);
        SHOWS.add(show);
        return show;
    }

    public static Show ofVictim(Entity entity) {
        return ofVictim(entity.getId());
    }

    private static Show ofVictim(int id) {
        for (int i = SHOWS.size() - 1; i >= 0; i--) {
            if (SHOWS.get(i).victim == id) {
                return SHOWS.get(i);
            }
        }
        return null;
    }

    public static boolean stages(int victim) {
        return ofVictim(victim) != null;
    }

    public static Show ofPerformer(Entity entity) {
        for (int i = SHOWS.size() - 1; i >= 0; i--) {
            Show show = SHOWS.get(i);
            if (show.performer == entity.getId() && (show.playing() || show.fading())) {
                return show;
            }
        }
        return null;
    }

    public static boolean casts(Entity entity) {
        return !SHOWS.isEmpty() && (ofVictim(entity) != null || ofPerformer(entity) != null);
    }

    public static float tipped(Entity entity, float partial) {
        Show show = SHOWS.isEmpty() ? null : ofVictim(entity);
        return show == null ? 0.0F : show.weight(false, partial);
    }

    public static void pose(LivingEntity entity, EntityModel<?> model, float partial) {
        if (SHOWS.isEmpty() || !(model instanceof HumanoidModel<?> body)) {
            return;
        }
        Show show = ofPerformer(entity);
        boolean player = show != null;
        if (!player) {
            show = ofVictim(entity);
        }
        if (show == null) {
            return;
        }
        float weight = show.weight(player, partial);
        if (weight > 0.0F) {
            Matrix4f before = back(body);
            show.performance.frame(show.time(partial));
            Puppet.pose(body, player ? show.performance.performer : show.performance.victim, show.shift(entity, player, partial), weight);
            carried = entity;
            back(body).mul(before.invert(), CARRY);
        }
    }

    private static Matrix4f back(HumanoidModel<?> model) {
        PoseStack stack = new PoseStack();
        model.body.translateAndRotate(stack);
        return stack.last().pose();
    }

    public static boolean carries(Entity entity, RenderLayer<?, ?> layer) {
        return carried == entity && (layer instanceof ElytraLayer<?, ?> || layer instanceof CapeLayer || layer instanceof ParrotOnShoulderLayer<?>);
    }

    public static void carry(PoseStack stack) {
        stack.mulPose(CARRY);
    }

    @EventBusSubscriber(modid = DeadMeridian.MOD_ID, value = Dist.CLIENT)
    public static final class Events {
        private Events() {
        }

        @SubscribeEvent(priority = EventPriority.HIGH)
        public static void onTick(ClientTickEvent.Post event) {
            Minecraft mc = Minecraft.getInstance();
            if (mc.level == null) {
                SHOWS.clear();
                return;
            }
            if (!mc.isPaused() && mc.level.tickRateManager().runsNormally()) {
                SHOWS.removeIf(show -> show.tick(mc.level));
            }
        }

        @SubscribeEvent(priority = EventPriority.HIGHEST)
        public static void onRenderPre(RenderLivingEvent.Pre<?, ?> event) {
            Show show = SHOWS.isEmpty() ? null : ofVictim(event.getEntity());
            if (show == null) {
                return;
            }
            event.getEntity().deathTime = 0;
            event.getEntity().hurtTime = 0;
            if (event.getEntity() instanceof Snare snare) {
                float time = show.time(event.getPartialTick());
                Vector3f end = new Vector3f();
                show.performance.frame(time);
                snare.cinematicReach = show.performance.tongue(time, end);
                snare.cinematicTongue = show.world(end);
            }
        }

        @SubscribeEvent
        public static void onRenderPost(RenderLivingEvent.Post<?, ?> event) {
            Puppet.rest(event.getRenderer().getModel());
            carried = null;
        }
    }
}
