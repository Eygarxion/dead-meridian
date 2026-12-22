package com.eygarxion.deadmeridian.compat;

import com.tacz.guns.api.entity.IGunOperator;
import com.tacz.guns.api.entity.ShootResult;
import com.tacz.guns.api.item.IGun;
import com.tacz.guns.api.item.builder.GunItemBuilder;
import com.tacz.guns.api.item.gun.FireMode;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.world.entity.Mob;
import net.minecraft.world.entity.ai.goal.Goal;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.level.Level;


public final class ZombieGuns {
    private static final ResourceLocation RIFLE = ResourceLocation.fromNamespaceAndPath("tacz", "m4a1");

    private ZombieGuns() {
    }

    public static ItemStack rifle(Level level) {
        return GunItemBuilder.create().setId(RIFLE).setAmmoCount(30).setAmmoInBarrel(true).setFireMode(FireMode.AUTO).build(level.registryAccess());
    }

    public static void addGoal(Mob mob) {
        mob.goalSelector.addGoal(6, new StrayFireGoal(mob));
    }

    private static final class StrayFireGoal extends Goal {
        private final Mob mob;
        private int cooldown;
        private int shots;
        private int ticks;
        private boolean drawn;

        private StrayFireGoal(Mob mob) {
            this.mob = mob;
            cooldown = 60 + mob.getRandom().nextInt(200);
        }

        @Override
        public boolean canUse() {
            return mob.getTarget() != null && IGun.mainHandHoldGun(mob) && --cooldown <= 0;
        }

        @Override
        public void start() {
            IGunOperator operator = IGunOperator.fromLivingEntity(mob);
            if (!drawn) {
                operator.initialData();
                operator.draw(mob::getMainHandItem);
                drawn = true;
            }
            shots = 1 + mob.getRandom().nextInt(5);
            ticks = 0;
        }

        @Override
        public boolean canContinueToUse() {
            return shots > 0 && ticks < 80 && IGun.mainHandHoldGun(mob);
        }

        @Override
        public boolean requiresUpdateEveryTick() {
            return true;
        }

        @Override
        public void tick() {
            if (++ticks % 3 != 0) {
                return;
            }
            ItemStack stack = mob.getMainHandItem();
            IGun gun = IGun.getIGunOrNull(stack);
            if (gun == null) {
                return;
            }
            gun.setCurrentAmmoCount(stack, 30);
            gun.setBulletInBarrel(stack, true);
            float yaw = mob.getYRot() + (mob.getRandom().nextFloat() - 0.5F) * 150.0F;
            float pitch = (mob.getRandom().nextFloat() - 0.5F) * 26.0F;
            ShootResult result = IGunOperator.fromLivingEntity(mob).shoot(() -> pitch, () -> yaw);
            if (result == ShootResult.SUCCESS) {
                shots--;
            } else if (result == ShootResult.NOT_DRAW) {
                IGunOperator.fromLivingEntity(mob).draw(mob::getMainHandItem);
            }
        }

        @Override
        public void stop() {
            cooldown = 100 + mob.getRandom().nextInt(240);
        }
    }
}
