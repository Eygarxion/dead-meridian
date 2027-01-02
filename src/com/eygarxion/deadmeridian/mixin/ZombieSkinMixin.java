package com.eygarxion.deadmeridian.mixin;

import com.eygarxion.deadmeridian.compat.Gore;
import com.llamalad7.mixinextras.injector.ModifyReturnValue;
import net.minecraft.client.renderer.entity.AbstractZombieRenderer;
import net.minecraft.client.renderer.entity.HuskRenderer;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.world.entity.monster.Zombie;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.injection.At;

@Mixin({AbstractZombieRenderer.class, HuskRenderer.class})
public abstract class ZombieSkinMixin {
    @ModifyReturnValue(method = "getTextureLocation(Lnet/minecraft/world/entity/monster/Zombie;)Lnet/minecraft/resources/ResourceLocation;",
            at = @At("RETURN"))
    private ResourceLocation deadmeridian$skin(ResourceLocation usual, Zombie mob) {
        return Gore.skin(mob, usual);
    }
}
