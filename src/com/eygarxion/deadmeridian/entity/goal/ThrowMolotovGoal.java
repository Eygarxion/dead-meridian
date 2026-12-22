package com.eygarxion.deadmeridian.entity.goal;

import com.eygarxion.deadmeridian.entity.projectile.Molotov;
import com.eygarxion.deadmeridian.registry.ModWeapons;
import net.minecraft.sounds.SoundEvents;
import net.minecraft.world.InteractionHand;
import net.minecraft.world.entity.EquipmentSlot;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.entity.Mob;
import net.minecraft.world.entity.ai.goal.Goal;
import net.minecraft.world.item.ItemStack;
import java.util.EnumSet;


public class ThrowMolotovGoal extends Goal {
    private static final int WINDUP = 14;

    private final Mob mob;
    private LivingEntity target;
    private int windup;

    public ThrowMolotovGoal(Mob mob) {
        this.mob = mob;
        setFlags(EnumSet.of(Flag.LOOK));
    }

    @Override
    public boolean canUse() {
        target = mob.getTarget();
        if (target == null || !mob.getMainHandItem().is(ModWeapons.MOLOTOV.get()) || mob.getRandom().nextInt(30) != 0) {
            return false;
        }
        double distance = mob.distanceTo(target);
        return distance > 4.0 && distance < 14.0 && mob.getSensing().hasLineOfSight(target);
    }

    @Override
    public void start() {
        windup = WINDUP;
    }

    @Override
    public boolean canContinueToUse() {
        return windup > 0 && target.isAlive() && mob.getMainHandItem().is(ModWeapons.MOLOTOV.get());
    }

    @Override
    public boolean requiresUpdateEveryTick() {
        return true;
    }

    @Override
    public void tick() {
        mob.getLookControl().setLookAt(target, 30.0F, 30.0F);
        if (--windup > 0) {
            return;
        }
        ItemStack stack = mob.getMainHandItem();
        Molotov molotov = new Molotov(mob.level(), mob);
        molotov.setItem(stack.copyWithCount(1));
        double dx = target.getX() - mob.getX();
        double dz = target.getZ() - mob.getZ();
        double dy = target.getY(0.3) - molotov.getY();
        double flat = Math.sqrt(dx * dx + dz * dz);
        molotov.shoot(dx, dy + flat * 0.2, dz, 0.85F, 7.0F);
        mob.level().addFreshEntity(molotov);
        mob.swing(InteractionHand.MAIN_HAND);
        mob.playSound(SoundEvents.WITCH_THROW, 0.8F, 0.6F);
        mob.setItemSlot(EquipmentSlot.MAINHAND, ItemStack.EMPTY);
    }
}
