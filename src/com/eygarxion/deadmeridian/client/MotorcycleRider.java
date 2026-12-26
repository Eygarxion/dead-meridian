package com.eygarxion.deadmeridian.client;

import com.eygarxion.deadmeridian.DeadMeridian;
import com.eygarxion.deadmeridian.entity.Motorcycle;
import com.mojang.blaze3d.vertex.PoseStack;
import com.mojang.math.Axis;
import net.minecraft.client.CameraType;
import net.minecraft.client.Minecraft;
import net.minecraft.client.model.PlayerModel;
import net.minecraft.util.Mth;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.phys.Vec3;
import net.neoforged.api.distmarker.Dist;
import net.neoforged.bus.api.EventPriority;
import net.neoforged.bus.api.SubscribeEvent;
import net.neoforged.fml.common.EventBusSubscriber;
import net.neoforged.neoforge.client.event.RenderPlayerEvent;
import net.neoforged.neoforge.client.event.ViewportEvent;

import java.util.Collections;
import java.util.IdentityHashMap;
import java.util.Set;

@EventBusSubscriber(modid = DeadMeridian.MOD_ID, value = Dist.CLIENT)
public final class MotorcycleRider {
    private static final Set<Player> TILTED = Collections.newSetFromMap(new IdentityHashMap<>());

    private MotorcycleRider() {
    }

    @SubscribeEvent(priority = EventPriority.LOWEST)
    public static void onRenderPre(RenderPlayerEvent.Pre event) {
        if (event.isCanceled() || !(event.getEntity().getVehicle() instanceof Motorcycle bike)) {
            return;
        }
        Player player = event.getEntity();
        float partial = event.getPartialTick();
        Vec3 offset = bike.getPosition(partial).subtract(player.getPosition(partial));
        float yaw = 180.0F - Mth.rotLerp(partial, bike.yRotO, bike.getYRot());
        PoseStack pose = event.getPoseStack();
        pose.pushPose();
        pose.translate(offset.x, offset.y, offset.z);
        pose.mulPose(Axis.YP.rotationDegrees(yaw));
        pose.translate(0.0, 0.0, Motorcycle.REAR_AXLE);
        pose.mulPose(Axis.XP.rotationDegrees(Mth.lerp(partial, bike.riseO, bike.rise)));
        pose.translate(0.0, 0.0, -Motorcycle.REAR_AXLE);
        pose.mulPose(Axis.XP.rotationDegrees(Mth.lerp(partial, bike.pitchO, bike.pitch)));
        pose.mulPose(Axis.ZP.rotationDegrees(Mth.lerp(partial, bike.leanO, bike.lean)));
        pose.mulPose(Axis.YP.rotationDegrees(-yaw));
        pose.translate(-offset.x, -offset.y, -offset.z);
        TILTED.add(player);
    }

    @SubscribeEvent
    public static void onRenderPost(RenderPlayerEvent.Post event) {
        if (TILTED.remove(event.getEntity())) {
            event.getPoseStack().popPose();
        }
    }

    @SubscribeEvent
    public static void onCamera(ViewportEvent.ComputeCameraAngles event) {
        Minecraft minecraft = Minecraft.getInstance();
        if (minecraft.options.getCameraType() == CameraType.FIRST_PERSON && minecraft.getCameraEntity() == minecraft.player
                && minecraft.player != null && minecraft.player.getVehicle() instanceof Motorcycle bike) {
            float partial = (float) event.getPartialTick();
            event.setRoll(event.getRoll() - Mth.lerp(partial, bike.leanO, bike.lean) * 0.6F);
            event.setPitch(event.getPitch() - Mth.lerp(partial, bike.riseO, bike.rise) * 0.3F);
        }
    }

    public static void pose(PlayerModel<?> model, Player player) {
        if (!(player.getVehicle() instanceof Motorcycle bike)) {
            return;
        }
        model.rightLeg.xRot = -1.05F;
        model.rightLeg.yRot = 0.22F;
        model.rightLeg.zRot = 0.07F;
        model.leftLeg.xRot = -1.05F;
        model.leftLeg.yRot = -0.22F;
        model.leftLeg.zRot = -0.07F;
        if (bike.getControllingPassenger() == player && !player.isUsingItem() && model.attackTime <= 0.0F) {
            model.rightArm.xRot = -1.24F + model.head.xRot * 0.1F;
            model.rightArm.yRot = 0.25F;
            model.rightArm.zRot = 0.0F;
            model.leftArm.xRot = -1.24F + model.head.xRot * 0.1F;
            model.leftArm.yRot = -0.25F;
            model.leftArm.zRot = 0.0F;
        }
        model.leftSleeve.copyFrom(model.leftArm);
        model.rightSleeve.copyFrom(model.rightArm);
        model.leftPants.copyFrom(model.leftLeg);
        model.rightPants.copyFrom(model.rightLeg);
    }
}
