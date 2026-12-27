package com.eygarxion.deadmeridian.compat;

import com.eygarxion.deadmeridian.world.GameProfile;
import com.eygarxion.deadmeridian.world.Noise;
import com.eygarxion.deadmeridian.world.NoiseConfig;
import com.eygarxion.deadmeridian.world.NoiseKind;
import com.tacz.guns.api.TimelessAPI;
import com.tacz.guns.api.event.common.GunShootEvent;
import com.tacz.guns.api.item.IGun;
import com.tacz.guns.api.item.attachment.AttachmentType;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.world.item.ItemStack;
import net.neoforged.fml.LogicalSide;
import net.neoforged.neoforge.common.NeoForge;

public final class GunNoise {
    private static final String SILENCE_MODIFIER = "silence";

    private GunNoise() {
    }

    public static void register() {
        NeoForge.EVENT_BUS.addListener(GunNoise::onShoot);
    }

    private static void onShoot(GunShootEvent event) {
        if (GameProfile.on(GameProfile.TACZ_NOISE) && event.getLogicalSide() == LogicalSide.SERVER
                && event.getShooter().level() instanceof ServerLevel level) {
            boolean quiet = isSuppressed(event.getGunItemStack());
            Noise.emit(level, event.getShooter().position(), quiet ? NoiseConfig.SUPPRESSED.get() : NoiseConfig.GUNSHOT.get(), event.getShooter(),
                    quiet ? NoiseKind.SUPPRESSED : NoiseKind.GUNSHOT);
        }
    }

    private static boolean isSuppressed(ItemStack stack) {
        IGun gun = IGun.getIGunOrNull(stack);
        return gun != null && (hasSilencer(gun.getAttachmentId(stack, AttachmentType.MUZZLE))
                || hasSilencer(gun.getBuiltInAttachmentId(stack, AttachmentType.MUZZLE)));
    }

    private static boolean hasSilencer(ResourceLocation id) {
        return id != null && TimelessAPI.getCommonAttachmentIndex(id)
                .map(index -> index.getData().getModifier().containsKey(SILENCE_MODIFIER)).orElse(false);
    }
}
