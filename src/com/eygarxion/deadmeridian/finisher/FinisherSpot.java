package com.eygarxion.deadmeridian.finisher;

import net.minecraft.core.BlockPos;
import net.minecraft.core.Direction;
import net.minecraft.util.Mth;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.level.Level;
import net.minecraft.world.phys.AABB;
import net.minecraft.world.phys.Vec3;
import net.minecraft.world.phys.shapes.VoxelShape;

import java.util.List;

record FinisherSpot(Vec3 stand, Vec3 body, Vec3 dir, float gap, double cost) {
    private static final int[] TURNS = {0, 12, -12, 25, -25, 40, -40, 58, -58, 78, -78};
    private static final double STEP = 0.6;
    private static final double DROP = 1.1;
    private static final double POOR = 6.0;

    float yaw() {
        return (float) (Mth.atan2(dir.z, dir.x) * Mth.RAD_TO_DEG) - 90.0F;
    }

    float rise() {
        return (float) (body.y - stand.y);
    }

    static FinisherSpot find(Player player, LivingEntity target, FinisherClips.Clip clip) {
        Level level = player.level();
        Vec3 from = player.position();
        Vec3 body = onFloor(level, target.position(), target.getY());
        Vec3 straight = body.subtract(from).multiply(1.0, 0.0, 1.0);
        straight = straight.lengthSqr() < 1.0E-4 ? Vec3.directionFromRotation(0.0F, player.getYRot()) : straight.normalize();
        FinisherSpot best = null;
        double least = Double.MAX_VALUE;
        for (int turn : TURNS) {
            Vec3 dir = straight.yRot(turn * Mth.DEG_TO_RAD);
            Vec3 stand = onFloor(level, body.subtract(dir.scale(clip.gap)), body.y);
            double cost = Math.abs(turn) / 70.0 + 1.5 * (1.0 - open(target, body, dir, clip.room) / clip.room)
                    + 4.0 * blocked(level, stand, dir, clip.steps()) + 3.0 * blocked(level, body, dir.reverse(), clip.path());
            if (cost < least && Math.abs(stand.y - body.y) <= DROP && walkable(player, from, stand)) {
                least = cost;
                best = new FinisherSpot(stand, body, dir, clip.gap, cost);
            }
        }
        if (best != null) {
            return best;
        }
        Vec3 stand = onFloor(level, from, from.y);
        Vec3 pulled = onFloor(level, stand.add(straight.scale(clip.gap)), stand.y);
        if (Math.abs(pulled.y - stand.y) <= DROP && level.noCollision(target, box(target, pulled))) {
            return new FinisherSpot(stand, pulled, straight, clip.gap, POOR);
        }
        double far = Mth.clamp(body.subtract(stand).horizontalDistance(), 0.8, clip.gap);
        return new FinisherSpot(stand, stand.add(straight.scale(far)).with(Direction.Axis.Y, body.y), straight, (float) far, POOR * 2.0);
    }

    private static AABB box(LivingEntity entity, Vec3 at) {
        return entity.getDimensions(entity.getPose()).makeBoundingBox(at).deflate(0.02);
    }

    private static boolean walkable(Player player, Vec3 from, Vec3 to) {
        double rise = to.y - from.y;
        if (rise > STEP || rise < -DROP) {
            return false;
        }
        double high = Math.max(from.y, to.y);
        for (int i = 1; i <= 4; i++) {
            Vec3 at = from.lerp(to, i / 4.0);
            Vec3 ground = onFloor(player.level(), at, high);
            if (ground.y < Math.min(from.y, to.y) - DROP || !player.level()
                    .noCollision(player, box(player, at.with(Direction.Axis.Y, Math.max(ground.y, i == 4 ? to.y : high))))) {
                return false;
            }
        }
        return true;
    }

    private static double blocked(Level level, Vec3 from, Vec3 dir, List<float[]> way) {
        double hits = 0.0;
        for (float[] key : way) {
            Vec3 at = from.add(-dir.z * key[1] + dir.x * key[2], 0.0, dir.x * key[1] + dir.z * key[2]);
            if (!level.noCollision(new AABB(at.x - 0.24, at.y + 0.64, at.z - 0.24, at.x + 0.24, at.y + 1.7, at.z + 0.24))) {
                hits++;
            }
        }
        return way.isEmpty() ? 0.0 : hits / way.size();
    }

    private static double open(LivingEntity target, Vec3 body, Vec3 dir, double room) {
        double high = Math.min(1.2, target.getBbHeight());
        for (double far = 0.4; far < room; far += 0.3) {
            Vec3 at = body.add(dir.scale(far));
            if (!target.level().noCollision(new AABB(at.x - 0.25, at.y + 0.62, at.z - 0.25, at.x + 0.25, at.y + high, at.z + 0.25))) {
                return far - 0.3;
            }
        }
        return room;
    }

    static Vec3 onFloor(Level level, Vec3 at, double near) {
        BlockPos.MutableBlockPos pos = new BlockPos.MutableBlockPos();
        for (int y = Mth.floor(near + STEP); y >= Mth.floor(near) - 3; y--) {
            pos.set(Mth.floor(at.x), y, Mth.floor(at.z));
            VoxelShape shape = level.getBlockState(pos).getCollisionShape(level, pos);
            if (shape.isEmpty()) {
                continue;
            }
            double top = y + shape.max(Direction.Axis.Y, at.z - pos.getZ(), at.x - pos.getX());
            if (Double.isFinite(top) && top <= near + STEP + 1.0E-3) {
                return new Vec3(at.x, top, at.z);
            }
        }
        return at.with(Direction.Axis.Y, near);
    }
}
