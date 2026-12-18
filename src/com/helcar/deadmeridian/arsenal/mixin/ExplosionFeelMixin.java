package com.helcar.deadmeridian.arsenal.mixin;

import com.helcar.deadmeridian.arsenal.client.feel.HurtFeel;
import net.minecraft.client.multiplayer.ClientPacketListener;
import net.minecraft.network.protocol.game.ClientboundExplodePacket;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Inject;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfo;


@Mixin(ClientPacketListener.class)
public abstract class ExplosionFeelMixin {
    @Inject(method = "handleExplosion", at = @At("TAIL"))
    private void deadmeridian$feel(ClientboundExplodePacket packet, CallbackInfo callback) {
        HurtFeel.explosion(packet.getX(), packet.getY(), packet.getZ(), packet.getPower());
    }
}
