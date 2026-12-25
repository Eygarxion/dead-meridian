package com.eygarxion.deadmeridian.client.rig;

import com.eygarxion.deadmeridian.client.FinisherClient;
import com.eygarxion.deadmeridian.entity.DeadMeridianZombie;
import com.mojang.blaze3d.systems.RenderSystem;
import com.mojang.blaze3d.vertex.PoseStack;
import com.mojang.blaze3d.vertex.VertexConsumer;
import net.minecraft.client.model.EntityModel;
import net.minecraft.client.renderer.texture.OverlayTexture;
import net.minecraft.core.BlockPos;
import net.minecraft.core.Direction;
import net.minecraft.util.Mth;
import net.minecraft.world.level.Level;
import net.minecraft.world.phys.shapes.VoxelShape;
import org.joml.Matrix4f;

/** Stands between the game and a {@link Rig}: tells it about the mob and draws what it makes of that. */
public final class RigModel<T extends DeadMeridianZombie> extends EntityModel<T> {
    /** Fills in what only this kind of mob knows. */
    public interface Reader<T> {
        void read(T mob, Cue cue);
    }

    private record Memory(Rig rig, Motion motion, int[] ticks) {
    }

    /** Beyond this many blocks the smallest cubes are left out. */
    private static final float FINE = 36.0F;
    private static final int CATCH_UP = 6;
    /** Ticks a hurt mob is red for. */
    private static final int HURT = 10;
    private static final float LIFT = 1.501F;

    public final Rig rig;
    private final Reader<T> reader;
    private final Cue cue = new Cue();
    private final BlockPos.MutableBlockPos probe = new BlockPos.MutableBlockPos();
    private final Matrix4f base = new Matrix4f();
    private final Matrix4f bone = new Matrix4f();
    private final Matrix4f back = new Matrix4f();
    private Motion motion;
    private float partial;
    private boolean pale;

    RigModel(Rig rig, Reader<T> reader) {
        this.rig = rig;
        this.reader = reader;
    }

    @Override
    public void setupAnim(T mob, float limbSwing, float limbSwingAmount, float ageInTicks, float netHeadYaw, float headPitch) {
        partial = ageInTicks - mob.tickCount;
        Memory memory = mob.motion instanceof Memory known && known.rig == rig ? known : new Memory(rig, rig.motion(mob.getId()), new int[]{mob.tickCount - 1, mob.hurtTime});
        mob.motion = memory;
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
        pale = mob.deathTime > HURT && mob.corpseTicks() > 2 * HURT;
        rig.frame(motion, cue, partial);
    }

    private void read(T mob, Memory memory) {
        // a mob without a will does not move, so nobody ever tells it that it stands on something
        cue.ground = mob.onGround() || mob.isNoAi();
        cue.angry = mob.isAggressive();
        cue.dead = mob.deathTime > 0;
        cue.health = mob.getHealth() / mob.getMaxHealth();
        cue.strikes = mob.strikes;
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
        draw(stack, out, light, pale ? OverlayTexture.NO_OVERLAY : overlay, color, false);
    }

    /** From model space, upright and looking down -z, to where the renderer has put the mob. */
    private Matrix4f place(PoseStack stack, Matrix4f into) {
        return into.set(stack.last().pose()).translate(0.0F, LIFT, 0.0F).scale(-Skeleton.UNIT, -Skeleton.UNIT, Skeleton.UNIT);
    }

    void draw(PoseStack stack, VertexConsumer out, int light, int overlay, int color, boolean onlyGlowing) {
        place(stack, base);
        // with a perspective view the eye is at the origin, so faces that look away from it can be left out
        boolean seen = RenderSystem.getProjectionMatrix().m33() == 0.0F;
        int skip = seen && base.m30() * base.m30() + base.m31() * base.m31() + base.m32() * base.m32() > FINE * FINE ? Skeleton.SMALL : 0;
        Skeleton bones = rig.bones;
        for (int i = 0; i < bones.size; i++) {
            float[] quads = bones.quads[i];
            if (quads.length == 0) {
                continue;
            }
            base.mul(rig.pose.world(i), bone);
            if (Math.abs(bone.determinant3x3()) < 1.0E-10F) {
                continue;
            }
            float ex = 0.0F;
            float ey = 0.0F;
            float ez = 0.0F;
            if (seen) {
                bone.invertAffine(back);
                ex = back.m30();
                ey = back.m31();
                ez = back.m32();
            }
            byte[] traits = bones.traits[i];
            for (int q = 0, at = 0; q < traits.length; q++, at += Skeleton.QUAD) {
                int trait = traits[q];
                if ((trait & skip) != 0 || onlyGlowing && (trait & Skeleton.GLOWS) == 0) {
                    continue;
                }
                float nx = quads[at + 20];
                float ny = quads[at + 21];
                float nz = quads[at + 22];
                if (seen && (trait & Skeleton.HOLES) == 0 && nx * (ex - quads[at]) + ny * (ey - quads[at + 1]) + nz * (ez - quads[at + 2]) <= 0.0F) {
                    continue;
                }
                quad(out, quads, at, nx, ny, nz, light, overlay, color);
            }
        }
    }

    private void quad(VertexConsumer out, float[] quads, int at, float x, float y, float z, int light, int overlay, int color) {
        float nx = bone.m00() * x + bone.m10() * y + bone.m20() * z;
        float ny = bone.m01() * x + bone.m11() * y + bone.m21() * z;
        float nz = bone.m02() * x + bone.m12() * y + bone.m22() * z;
        float length = Mth.invSqrt(nx * nx + ny * ny + nz * nz);
        nx *= length;
        ny *= length;
        nz *= length;
        for (int k = 0; k < 4; k++, at += 5) {
            float vx = quads[at];
            float vy = quads[at + 1];
            float vz = quads[at + 2];
            out.addVertex(bone.m00() * vx + bone.m10() * vy + bone.m20() * vz + bone.m30(),
                    bone.m01() * vx + bone.m11() * vy + bone.m21() * vz + bone.m31(),
                    bone.m02() * vx + bone.m12() * vy + bone.m22() * vz + bone.m32(),
                    color, quads[at + 3], quads[at + 4], overlay, light, nx, ny, nz);
        }
    }
}
