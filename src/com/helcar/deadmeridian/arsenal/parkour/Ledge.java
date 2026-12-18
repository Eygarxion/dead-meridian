package com.helcar.deadmeridian.arsenal.parkour;

import net.minecraft.core.BlockPos;
import net.minecraft.core.Direction;
import net.minecraft.util.Mth;
import net.minecraft.world.entity.Pose;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.level.Level;
import net.minecraft.world.phys.AABB;
import net.minecraft.world.phys.Vec3;
import net.minecraft.world.phys.shapes.VoxelShape;


public final class Ledge {
    private static final double MIN_LEDGE = 1.9;
    private static final double[] REACH = {0.0, 0.7, 1.15};

    public record Grip(Vec3 hang, double surface) {
    }

    private Ledge() {
    }

    public static Direction facing(float yaw) {
        return Direction.fromYRot(yaw);
    }

    public static double top(Level level, BlockPos pos) {
        VoxelShape shape = level.getBlockState(pos).getCollisionShape(level, pos);
        return shape.isEmpty() ? -1.0 : shape.max(Direction.Axis.Y);
    }

    public static boolean free(Level level, BlockPos pos) {
        return level.getBlockState(pos).getCollisionShape(level, pos).isEmpty();
    }

    public static double surface(Level level, int x, int z, double from, double to) {
        int y = Mth.floor(from);
        int max = Mth.floor(to);
        while (y <= max && free(level, new BlockPos(x, y, z))) {
            y++;
        }
        if (y > max) {
            return Double.NaN;
        }
        double surface = Double.NaN;
        while (y <= max + 2) {
            BlockPos pos = new BlockPos(x, y, z);
            double top = top(level, pos);
            if (top < 0) {
                break;
            }
            surface = y + top;
            if (top < 1.0) {
                break;
            }
            y++;
        }
        return surface;
    }

    public static boolean clear(Level level, int x, int z, double surface, int blocks) {
        int base = Mth.floor(surface + 0.01);
        if (surface - base > 0.01 && !free(level, new BlockPos(x, base, z)) && top(level, new BlockPos(x, base, z)) > surface - base + 0.01) {
            return false;
        }
        for (int i = surface - base > 0.01 ? 1 : 0; i <= blocks; i++) {
            if (!free(level, new BlockPos(x, base + i, z))) {
                return false;
            }
        }
        return true;
    }

    public static double ground(Level level, double x, double feet, double z) {
        int bx = Mth.floor(x);
        int bz = Mth.floor(z);
        for (int y = Mth.floor(feet); y > Mth.floor(feet) - 6; y--) {
            BlockPos pos = new BlockPos(bx, y, bz);
            double best = Double.NaN;
            for (AABB box : level.getBlockState(pos).getCollisionShape(level, pos).toAabbs()) {
                double top = y + box.maxY;
                if (x >= bx + box.minX && x <= bx + box.maxX && z >= bz + box.minZ && z <= bz + box.maxZ && top <= feet + 0.01 && !(top <= best)) {
                    best = top;
                }
            }
            if (!Double.isNaN(best)) {
                return best;
            }
        }
        return feet - 6;
    }

    private static double near(Level level, int x, int z, double low, double top, Direction face, double across) {
        Direction.Axis axis = face.getAxis();
        double near = Double.NaN;
        for (int y = Mth.floor(low); y <= Mth.floor(top - 0.01); y++) {
            BlockPos pos = new BlockPos(x, y, z);
            for (AABB box : level.getBlockState(pos).getCollisionShape(level, pos).toAabbs()) {
                AABB at = box.move(pos);
                if (at.maxY <= low || at.minY >= top) {
                    continue;
                }
                Direction.Axis side = axis == Direction.Axis.X ? Direction.Axis.Z : Direction.Axis.X;
                if (at.max(side) <= across - 0.29 || at.min(side) >= across + 0.29) {
                    continue;
                }
                double edge = face.getAxisDirection() == Direction.AxisDirection.POSITIVE ? at.min(axis) : -at.max(axis);
                if (!(edge >= near)) {
                    near = edge;
                }
            }
        }
        return near;
    }

    public static Grip grip(Player player, Direction face) {
        Level level = player.level();
        double px = player.getX();
        double feet = player.getY();
        double pz = player.getZ();
        boolean alongX = face.getAxis() == Direction.Axis.X;
        int sign = face.getAxisDirection().getStep();
        double ground = ground(level, px, feet, pz);
        if (feet - ground < 0.35) {
            return null;
        }
        for (double reach : REACH) {
            int bx = Mth.floor(px + face.getStepX() * reach);
            int bz = Mth.floor(pz + face.getStepZ() * reach);
            double top = surface(level, bx, bz, feet - 0.3, feet + 2.3);
            if (Double.isNaN(top) || top - feet < 0.4 || top - feet > 2.3 || top - ground < MIN_LEDGE || !clear(level, bx, bz, top, 1)) {
                continue;
            }
            double hangY = Math.max(top - 2.05, ground);
            double near = near(level, bx, bz, hangY, top, face, alongX ? pz : px);
            double gap = near - (sign * (alongX ? px : pz) + 0.3);
            if (Double.isNaN(near) || gap > 0.75 || gap < -0.05) {
                continue;
            }
            double stand = sign * (near - 0.305);
            Vec3 hang = alongX ? new Vec3(stand, hangY, pz) : new Vec3(px, hangY, stand);
            if (level.noCollision(player, player.getDimensions(Pose.STANDING).makeBoundingBox(hang))) {
                return new Grip(hang, top);
            }
        }
        return null;
    }
}
