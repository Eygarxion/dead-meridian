package com.eygarxion.deadmeridian.compat;

import com.eygarxion.deadmeridian.entity.Gunner;
import com.tacz.guns.api.entity.IGunOperator;
import com.tacz.guns.api.entity.ShootResult;
import com.tacz.guns.api.item.IGun;
import com.tacz.guns.api.item.attachment.AttachmentType;
import com.tacz.guns.api.item.builder.AmmoItemBuilder;
import com.tacz.guns.api.item.builder.GunItemBuilder;
import com.tacz.guns.api.item.gun.FireMode;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.util.Mth;
import net.minecraft.util.RandomSource;
import net.minecraft.world.entity.Entity;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.entity.Mob;
import net.minecraft.world.entity.PathfinderMob;
import net.minecraft.world.entity.Pose;
import net.minecraft.world.entity.ai.goal.Goal;
import net.minecraft.world.entity.ai.util.LandRandomPos;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.level.Level;
import net.minecraft.world.phys.AABB;
import net.minecraft.world.phys.Vec3;

import java.util.EnumSet;
import java.util.Set;

public final class BanditGuns {
    private static final String[][] TIERS = {
            {"glock_17", "m1911", "cz75", "p320", "m9a4", "db_short", "uzi"},
            {"ump45", "hk_mp5a5", "m870", "sks_tactical", "m16a1"},
            {"ak47", "m4a1", "hk416d", "scar_l"}};
    private static final Set<String> PISTOLS = Set.of("glock_17", "m1911", "cz75", "p320", "m9a4", "uzi");
    private static final Set<String> SEMI = Set.of("glock_17", "m1911", "cz75", "p320", "m9a4", "db_short", "m870", "sks_tactical");
    private static final int RAISE = 12;
    private static final double TOO_CLOSE = 5.0;

    private BanditGuns() {
    }

    public static String pick(RandomSource random, int tier) {
        String[] pool = TIERS[Mth.clamp(tier - random.nextInt(2), 0, TIERS.length - 1)];
        return pool[random.nextInt(pool.length)];
    }

    public static boolean pistol(String name) {
        return PISTOLS.contains(name);
    }

    public static ItemStack build(Level level, String name) {
        return GunItemBuilder.create().setId(ResourceLocation.fromNamespaceAndPath("tacz", name)).setAmmoCount(30).setAmmoInBarrel(true)
                .setFireMode(SEMI.contains(name) ? FireMode.SEMI : FireMode.AUTO).build(level.registryAccess());
    }

    public static ItemStack suppressed(Level level) {
        return GunItemBuilder.create().setId(ResourceLocation.fromNamespaceAndPath("tacz", "hk416d")).setAmmoCount(30).setAmmoInBarrel(true)
                .setFireMode(FireMode.AUTO)
                .putAttachment(AttachmentType.MUZZLE, ResourceLocation.fromNamespaceAndPath("tacz", "muzzle_silencer_knight_qd"))
                .putAttachment(AttachmentType.SCOPE, ResourceLocation.fromNamespaceAndPath("tacz", "sight_exp3"))
                .putAttachment(AttachmentType.GRIP, ResourceLocation.fromNamespaceAndPath("tacz", "grip_magpul_afg_2"))
                .putAttachment(AttachmentType.EXTENDED_MAG, ResourceLocation.fromNamespaceAndPath("tacz", "extended_mag_2"))
                .putAttachment(AttachmentType.LASER, ResourceLocation.fromNamespaceAndPath("tacz", "laser_peq15"))
                .build(level.registryAccess());
    }

    public static ItemStack starter(Level level, String name) {
        return GunItemBuilder.create().setId(ResourceLocation.fromNamespaceAndPath("tacz", name)).setAmmoCount(0).setAmmoInBarrel(false)
                .setFireMode(SEMI.contains(name) ? FireMode.SEMI : FireMode.AUTO).build(level.registryAccess());
    }

    public static ItemStack ammo(String name, int count) {
        return AmmoItemBuilder.create().setId(ResourceLocation.fromNamespaceAndPath("tacz", name)).setCount(count).build();
    }

    public static boolean holding(Mob mob) {
        return IGun.mainHandHoldGun(mob);
    }

    public static String id(ItemStack stack) {
        IGun gun = IGun.getIGunOrNull(stack);
        return gun == null ? null : gun.getGunId(stack).getPath();
    }

    public static <T extends PathfinderMob & Gunner> void addGoal(T mob, int priority) {
        mob.goalSelector.addGoal(priority, new ShootGoal(mob, mob));
    }

    private static final class ShootGoal extends Goal {
        private final PathfinderMob bandit;
        private final Gunner gunner;
        private boolean drawn;
        private int seen;
        private int pause;
        private int shots;
        private int gap;
        private int stuck;
        private boolean kneel;
        private Vec3 cover;

        private ShootGoal(PathfinderMob bandit, Gunner gunner) {
            this.bandit = bandit;
            this.gunner = gunner;
            setFlags(EnumSet.of(Flag.MOVE, Flag.LOOK));
        }

        @Override
        public boolean canUse() {
            LivingEntity target = bandit.getTarget();
            return target != null && target.isAlive() && gunner.armed() && !gunner.holdFire() && bandit.distanceToSqr(target) < 40.0 * 40.0;
        }

        @Override
        public boolean requiresUpdateEveryTick() {
            return true;
        }

        @Override
        public void start() {
            IGunOperator operator = IGunOperator.fromLivingEntity(bandit);
            if (!drawn) {
                operator.initialData();
                operator.draw(bandit::getMainHandItem);
                drawn = true;
            }
            pause = RAISE + bandit.getRandom().nextInt(16);
            shots = 0;
            seen = 0;
            cover = null;
            kneel = false;
            gunner.setSitting(false);
            gunner.setTalking(false);
        }

        @Override
        public void stop() {
            gunner.setAiming(false);
            gunner.setKneeling(false);
            bandit.getNavigation().stop();
        }

        @Override
        public void tick() {
            LivingEntity target = bandit.getTarget();
            if (target == null) {
                return;
            }
            double distance = bandit.distanceTo(target);
            boolean sees = bandit.getSensing().hasLineOfSight(target);
            bandit.getLookControl().setLookAt(target, 40.0F, 40.0F);
            seen = sees ? seen + 1 : 0;
            if (!sees || distance > gunner.engageRange()) {
                if (gunner.mayChase(target)) {
                    chase(target);
                } else {
                    gunner.setAiming(false);
                    bandit.getNavigation().stop();
                }
                return;
            }
            if (cover != null) {
                moveToCover();
                return;
            }
            if (distance < TOO_CLOSE) {
                backOff(target);
            } else {
                bandit.getNavigation().stop();
                face(target);
                gunner.setKneeling(kneel);
            }
            if (seen < 6) {
                gunner.setAiming(false);
                return;
            }
            if (shots == 0) {
                if (pause > 0) {
                    pause--;
                    gunner.setAiming(pause < RAISE);
                    return;
                }
                shots = gunner.burstSize(bandit.getRandom());
                gap = 2;
            }
            gunner.setAiming(true);
            if (--gap > 0) {
                return;
            }
            if (blocked(target)) {
                gap = 6;
                if (cover == null && bandit.getRandom().nextInt(3) == 0) {
                    Vec3 side = LandRandomPos.getPos(bandit, 4, 2);
                    if (side != null) {
                        cover = side;
                        stuck = 0;
                    }
                }
                return;
            }
            if (fire(target, distance)) {
                shots--;
                gap = 4 + bandit.getRandom().nextInt(3);
                if (shots == 0) {
                    endBurst(target, distance);
                }
            } else {
                gap = 2;
            }
        }

        private boolean blocked(LivingEntity target) {
            Vec3 eye = bandit.getEyePosition();
            Vec3 aim = target.position().add(0.0, target.getBbHeight() * 0.6, 0.0);
            AABB box = new AABB(eye, aim).inflate(0.6);
            for (Entity other : bandit.level().getEntities(bandit, box, e -> e != target && e instanceof LivingEntity && gunner.ally(e))) {
                AABB hit = other.getBoundingBox().inflate(0.35);
                if (hit.contains(eye) || hit.clip(eye, aim).isPresent()) {
                    return true;
                }
            }
            return false;
        }

        private void endBurst(LivingEntity target, double distance) {
            int base = gunner.burstPause();
            pause = base + bandit.getRandom().nextInt(Math.max(1, base * 5 / 9));
            gunner.burstEnded();
            kneel = distance > 8.0 && bandit.getRandom().nextFloat() < 0.45F;
            if (bandit.getRandom().nextFloat() < 0.3F) {
                Vec3 side = LandRandomPos.getPosAway(bandit, 6, 3, target.position());
                if (side != null && side.distanceTo(target.position()) > TOO_CLOSE + 2.0) {
                    cover = side;
                    stuck = 0;
                    kneel = false;
                }
            }
        }

        private void chase(LivingEntity target) {
            gunner.setAiming(false);
            gunner.setKneeling(false);
            cover = null;
            if (bandit.getNavigation().isDone() || bandit.tickCount % 10 == 0) {
                bandit.getNavigation().moveTo(target, 1.05);
            }
        }

        private void moveToCover() {
            gunner.setAiming(false);
            gunner.setKneeling(false);
            if (bandit.getNavigation().isDone()) {
                bandit.getNavigation().moveTo(cover.x, cover.y, cover.z, 1.15);
            }
            if (bandit.position().distanceToSqr(cover) < 1.5 || ++stuck > 60) {
                cover = null;
                bandit.getNavigation().stop();
                pause = Math.max(pause, RAISE + 4);
            }
        }

        private void backOff(LivingEntity target) {
            gunner.setKneeling(false);
            Vec3 away = LandRandomPos.getPosAway(bandit, 7, 3, target.position());
            if (away != null && bandit.getNavigation().isDone()) {
                bandit.getNavigation().moveTo(away.x, away.y, away.z, 1.1);
            }
        }

        private void face(LivingEntity target) {
            float yaw = (float) (Mth.atan2(target.getZ() - bandit.getZ(), target.getX() - bandit.getX()) * Mth.RAD_TO_DEG) - 90.0F;
            float turned = Mth.approachDegrees(bandit.getYRot(), yaw, 25.0F);
            bandit.setYRot(turned);
            bandit.setYBodyRot(turned);
        }

        private boolean fire(LivingEntity target, double distance) {
            ItemStack stack = bandit.getMainHandItem();
            IGun gun = IGun.getIGunOrNull(stack);
            if (gun == null) {
                return false;
            }
            gun.setCurrentAmmoCount(stack, 30);
            gun.setBulletInBarrel(stack, true);
            Vec3 eye = bandit.getEyePosition();
            Vec3 aim = target.position().add(0.0, target.getBbHeight() * 0.6, 0.0);
            double dx = aim.x - eye.x;
            double dy = aim.y - eye.y;
            double dz = aim.z - eye.z;
            float spread = ((bandit.getPose() == Pose.CROUCHING ? 1.6F : 2.4F) + (float) distance * 0.16F) * gunner.spread();
            float yaw = (float) (Mth.atan2(dz, dx) * Mth.RAD_TO_DEG) - 90.0F + (float) bandit.getRandom().nextGaussian() * spread;
            float pitch = (float) -(Mth.atan2(dy, Math.sqrt(dx * dx + dz * dz)) * Mth.RAD_TO_DEG) + (float) bandit.getRandom()
                    .nextGaussian() * spread * 0.6F;
            IGunOperator operator = IGunOperator.fromLivingEntity(bandit);
            ShootResult result = operator.shoot(() -> pitch, () -> yaw);
            if (result == ShootResult.SUCCESS) {
                bandit.level().broadcastEntityEvent(bandit, Gunner.RECOIL_EVENT);
                return true;
            }
            if (result == ShootResult.NOT_DRAW) {
                operator.draw(bandit::getMainHandItem);
            }
            return false;
        }
    }
}
