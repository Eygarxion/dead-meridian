package com.eygarxion.deadmeridian.mixin;

import com.eygarxion.deadmeridian.item.OutfitArmorItem;
import net.minecraft.world.entity.EquipmentSlot;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.entity.player.PlayerModelPart;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Inject;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfoReturnable;


@Mixin(Player.class)
public abstract class PlayerModelPartMixin {
    @Inject(method = "isModelPartShown", at = @At("HEAD"), cancellable = true)
    private void deadmeridian$hideUnderOutfit(PlayerModelPart part, CallbackInfoReturnable<Boolean> cir) {
        EquipmentSlot slot = null;
        if (part == PlayerModelPart.HAT) {
            slot = EquipmentSlot.HEAD;
        } else if (part == PlayerModelPart.JACKET || part == PlayerModelPart.LEFT_SLEEVE || part == PlayerModelPart.RIGHT_SLEEVE) {
            slot = EquipmentSlot.CHEST;
        } else if (part == PlayerModelPart.LEFT_PANTS_LEG || part == PlayerModelPart.RIGHT_PANTS_LEG) {
            slot = EquipmentSlot.LEGS;
        }
        if (slot != null && ((Player) (Object) this).getItemBySlot(slot).getItem() instanceof OutfitArmorItem) {
            cir.setReturnValue(false);
        }
    }
}
