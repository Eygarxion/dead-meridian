package com.eygarxion.deadmeridian.mixin;

import com.eygarxion.deadmeridian.registry.ModAttributes;
import com.eygarxion.deadmeridian.skill.SkillEffects;
import net.minecraft.world.entity.player.Inventory;
import net.minecraft.world.inventory.AnvilMenu;
import net.minecraft.world.inventory.ContainerLevelAccess;
import net.minecraft.world.inventory.DataSlot;
import net.minecraft.world.inventory.ItemCombinerMenu;
import net.minecraft.world.inventory.MenuType;
import org.spongepowered.asm.mixin.Final;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.Shadow;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Inject;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfo;


@Mixin(AnvilMenu.class)
public abstract class AnvilMenuMixin extends ItemCombinerMenu {
    @Shadow
    @Final
    private DataSlot cost;

    protected AnvilMenuMixin(MenuType<?> type, int id, Inventory inventory, ContainerLevelAccess access) {
        super(type, id, inventory, access);
    }

    @Inject(method = "createResult", at = @At("TAIL"))
    private void deadmeridian$cheaperRepair(CallbackInfo ci) {
        int value = cost.get();
        double scale = SkillEffects.value(player, ModAttributes.REPAIR_COST);
        if (value > 1 && scale < 1.0) {
            cost.set(Math.max(1, (int) Math.round(value * scale)));
        }
    }
}
