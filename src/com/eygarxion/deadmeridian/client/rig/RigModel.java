package com.eygarxion.deadmeridian.client.rig;

import com.eygarxion.deadmeridian.client.FinisherClient;
import com.eygarxion.deadmeridian.entity.DeadMeridianZombie;
import com.mojang.blaze3d.vertex.PoseStack;
import com.mojang.blaze3d.vertex.VertexConsumer;
import net.minecraft.client.model.EntityModel;
import net.minecraft.client.renderer.texture.OverlayTexture;
import net.minecraft.core.BlockPos;
import net.minecraft.core.Direction;
import net.minecraft.util.FastColor;
import net.minecraft.util.Mth;
import net.minecraft.world.entity.monster.Zombie;
import net.minecraft.world.level.Level;
import net.minecraft.world.phys.shapes.VoxelShape;

/** Stands between the game and a {@link Rig}: tells it about the mob and draws what it makes of that. */
public class RigModel<T extends Zombie> extends EntityModel<T> {
    /** Fills in what only this kind of mob knows. */
    public interface Reader<T> {
        void read(T mob, Cue cue);
    }

    private record Memory(Rig rig, Motion motion, int[] ticks) {
    }

    private static final int CATCH_UP = 6;
    /** Ticks a hurt mob is red for. */
    private static final int HURT = 10;
    private static final float LIFT = 1.501F;

    public final Rig rig;
    private final RigMesh mesh;
    private final Reader<T> reader;
    private final Cue cue = new Cue();
    private final BlockPos.MutableBlockPos probe = new BlockPos.MutableBlockPos();
    /** Mixed into everything but the layers on top. */
    private final int tint;
    private Motion motion;
    private float partial;
    private boolean pale;

    RigModel(Rig rig, Reader<T> reader) {
        this(rig, 0xFFFFFFFF, reader);
    }

    RigModel(Rig rig, int tint, Reader<T> reader) {
        this.rig = rig;
        mesh = new RigMesh(rig.bones, rig.pose);
        this.tint = tint;
        this.reader = reader;
    }

    /** What was remembered about this mob the last time it was drawn. */
    protected Object remembered(T mob) {
        return ((DeadMeridianZombie) mob).motion;
    }

    protected void remember(T mob, Object memory) {
        ((DeadMeridianZombie) mob).motion = memory;
    }

    protected int strikes(T mob) {
        return ((DeadMeridianZombie) mob).strikes;
    }

    protected int corpseTicks(T mob) {
        return ((DeadMeridianZombie) mob).corpseTicks();
    }

    @Override
    public void setupAnim(T mob, float limbSwing, float limbSwingAmount, float ageInTicks, float netHeadYaw, float headPitch) {
        partial = ageInTicks - mob.tickCount;
        Memory memory = remembered(mob) instanceof Memory known && known.rig == rig ? known : new Memory(rig, rig.motion(mob.getId()), new int[]{mob.tickCount - 1, mob.hurtTime});
        remember(mob, memory);
        motion = memory.motion;
        cue.drawnX = Mth.lerp(partial, mob.xo, mob.getX());
        cue.drawnY = Mth.lerp(partial, mob.yo, mob.getY());
        cue.drawnZ = Mth.lerp(partial, mob.zo, mob.getZ());
        cue.drawnYaw = Mth.rotLerp(partial, mob.yBodyRotO, mob.yBodyRot);
        cue.lookYaw = Mth.wrapDegrees(netHeadYaw);
        cue.lookPitch = headPitch;
        cue.size = mob.getScale();
        cue.tipped = FinisherClient.tipped(mob, partial);
        int behind = mob.tickCount - memory.ticks[0];
        if (behind != 0) {
            memory.ticks[0] = mob.tickCount;
            read(mob, memory);
            // after a long time out of sight one step is enough, the body starts over from where it stands now
            int steps = behind < 0 || behind > CATCH_UP ? 1 : behind;
            for (int i = steps - 1; i >= 0; i--) {
                cue.age = mob.tickCount - i;
                cue.x = mob.getX() - (mob.getX() - mob.xo) * i;
                cue.y = mob.getY() - (mob.getY() - mob.yo) * i;
                cue.z = mob.getZ() - (mob.getZ() - mob.zo) * i;
                cue.yaw = mob.yBodyRot - Mth.wrapDegrees(mob.yBodyRot - mob.yBodyRotO) * i;
                rig.tick(motion, cue, (x, y, z) -> floor(mob.level(), x, y, z));
            }
        }
        cue.age = mob.tickCount;
        // what lies there for seconds should not stay red for all of them
        pale = mob.deathTime > HURT && corpseTicks(mob) > 2 * HURT;
        rig.frame(motion, cue, partial);
    }

    private void read(T mob, Memory memory) {
        // a mob without a will does not move, so nobody ever tells it that it stands on something
        cue.ground = mob.onGround() || mob.isNoAi();
        cue.angry = mob.isAggressive();
        cue.dead = mob.deathTime > 0;
        cue.health = mob.getHealth() / mob.getMaxHealth();
        cue.strikes = strikes(mob);
        cue.hurts = motion.hurts + (mob.hurtTime > memory.ticks[1] ? 1 : 0);
        memory.ticks[1] = mob.hurtTime;
        cue.action = 0;
        cue.flag = false;
        cue.shy = false;
        cue.reach = false;
        reader.read(mob, cue);
    }

    /** The floor under a point: up to one step above the given height and not too far below it, otherwise the height itself. */
    private double floor(Level level, double x, double y, double z) {
        for (int i = 1; i >= -2; i--) {
            probe.set(Mth.floor(x), Mth.floor(y + 0.01) + i, Mth.floor(z));
            VoxelShape shape = level.getBlockState(probe).getCollisionShape(level, probe);
            if (shape.isEmpty()) {
                continue;
            }
            double top = probe.getY() + shape.max(Direction.Axis.Y, z - probe.getZ(), x - probe.getX());
            // more than a step up is a wall, more than a step down a ledge
            return top > y + 1.05 || top < y - 1.3 ? y : top;
        }
        return y;
    }

    float glow() {
        return rig.glow(motion, cue, partial, motion.seed + (cue.age + partial) / 20.0F);
    }

    @Override
    public void renderToBuffer(PoseStack stack, VertexConsumer out, int light, int overlay, int color) {
        draw(stack, out, light, pale ? OverlayTexture.NO_OVERLAY : overlay, FastColor.ARGB32.multiply(color, tint), false);
    }

    /** Moves the stack to a bone, for things that hang on it. From there on lengths are pixels, up is up and the back is +z. */
    void follow(PoseStack stack, int bone) {
        stack.translate(0.0F, LIFT, 0.0F);
        stack.scale(-Skeleton.UNIT, -Skeleton.UNIT, Skeleton.UNIT);
        stack.mulPose(rig.pose.world(bone));
    }

    void draw(PoseStack stack, VertexConsumer out, int light, int overlay, int color, boolean onlyGlowing) {
        mesh.draw(stack, LIFT, out, light, overlay, color, onlyGlowing);
    }
}
