package com.eygarxion.deadmeridian.client;

import com.eygarxion.deadmeridian.DeadMeridian;
import com.eygarxion.deadmeridian.registry.ModItems;
import com.mojang.blaze3d.vertex.PoseStack;
import com.mojang.math.Axis;
import net.minecraft.client.Minecraft;
import net.minecraft.client.model.PlayerModel;
import net.minecraft.client.model.geom.ModelPart;
import net.minecraft.client.player.AbstractClientPlayer;
import net.minecraft.client.player.LocalPlayer;
import net.minecraft.client.renderer.MultiBufferSource;
import net.minecraft.client.renderer.entity.player.PlayerRenderer;
import net.minecraft.core.component.DataComponents;
import net.minecraft.util.Mth;
import net.minecraft.world.InteractionHand;
import net.minecraft.world.entity.HumanoidArm;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.item.ItemDisplayContext;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.item.component.CustomModelData;
import net.neoforged.api.distmarker.Dist;
import net.neoforged.bus.api.SubscribeEvent;
import net.neoforged.fml.common.EventBusSubscriber;
import net.neoforged.neoforge.client.event.RenderHandEvent;
import org.joml.Quaternionf;
import org.joml.Vector3f;

@EventBusSubscriber(modid = DeadMeridian.MOD_ID, value = Dist.CLIENT)
public final class MedicalAnimation {
    private static final float EASE_TICKS = 5.0F;
    private static final float WRAP_RATE = 0.55F;
    private static final float DIG_RATE = 0.9F;
    private static final Vector3f SHOULDER = new Vector3f(0.504F, -0.819F, -0.663F);
    private static final Vector3f HAND = new Vector3f(0.735F, -0.479F, -1.138F);
    private static final float[] KIT_TIMES = {0.0F, 0.08F, 0.28F, 0.36F, 0.44F, 0.52F, 0.60F, 0.68F, 0.76F, 0.84F, 0.92F, 1.0F};
    private static final int REST = 0;
    private static final int KIT = 1;
    private static final int MOUTH = 2;
    private static final int LIFT = 3;
    private static final int AIM = 4;
    private static final int STAB = 5;
    private static final int[] KIT_KEYS = {REST, KIT, KIT, MOUTH, MOUTH, KIT, KIT, LIFT, AIM, STAB, STAB, REST};
    private static final float[][] THIRD = {{-0.6F, 0.2F}, {-0.95F, 0.6F}, {-2.35F, 0.75F}, {-1.5F, 0.4F}, {-0.95F, 0.8F}, {-0.85F, 0.85F}};

    private MedicalAnimation() {
    }

    private static boolean bandage(ItemStack stack) {
        return stack.is(ModItems.BANDAGE.get());
    }

    private static boolean kit(ItemStack stack) {
        return stack.is(ModItems.FIRST_AID_KIT.get());
    }

    private static HumanoidArm usedArm(Player player) {
        return player.getUsedItemHand() == InteractionHand.MAIN_HAND ? player.getMainArm() : player.getMainArm().getOpposite();
    }

    private static float progress(Player player, ItemStack stack, float time) {
        return Mth.clamp(time / Math.max(1, stack.getUseDuration(player)), 0.0F, 1.0F);
    }

    private static float smooth(float t) {
        t = Mth.clamp(t, 0.0F, 1.0F);
        return t * t * (3.0F - 2.0F * t);
    }

    private static float[] segment(float p) {
        for (int i = 0; i < KIT_TIMES.length - 1; i++) {
            if (p <= KIT_TIMES[i + 1]) {
                return new float[]{KIT_KEYS[i], KIT_KEYS[i + 1], smooth((p - KIT_TIMES[i]) / (KIT_TIMES[i + 1] - KIT_TIMES[i]))};
            }
        }
        return new float[]{REST, REST, 1.0F};
    }

    public static void pose(PlayerModel<?> model, Player player, float ageInTicks) {
        if (!player.isUsingItem()) {
            return;
        }
        ItemStack stack = player.getUseItem();
        boolean wrap = bandage(stack);
        if (!wrap && !kit(stack)) {
            return;
        }
        boolean right = usedArm(player) == HumanoidArm.RIGHT;
        ModelPart active = right ? model.rightArm : model.leftArm;
        ModelPart other = right ? model.leftArm : model.rightArm;
        float side = right ? 1.0F : -1.0F;
        float time = player.getTicksUsingItem() + Mth.frac(ageInTicks);
        float ease = Math.min(1.0F, time / EASE_TICKS);
        if (wrap) {
            float phase = time * WRAP_RATE;
            set(other, ease, -1.05F, side * 0.55F, 0.0F);
            set(active, ease, -1.15F + 0.22F * Mth.sin(phase), -side * (0.5F + 0.18F * Mth.cos(phase)), 0.0F);
            model.head.xRot = Mth.lerp(ease, model.head.xRot, model.head.xRot * 0.4F + 0.45F);
        } else {
            float p = progress(player, stack, time);
            float[] seg = segment(p);
            float[] a = THIRD[(int) seg[0]];
            float[] b = THIRD[(int) seg[1]];
            float x = Mth.lerp(seg[2], a[0], b[0]);
            float y = Mth.lerp(seg[2], a[1], b[1]);
            if (seg[0] == KIT && seg[1] == KIT) {
                x += 0.15F * Math.abs(Mth.sin(time * DIG_RATE));
            }
            float flinch = seg[1] == STAB ? 0.12F * seg[2] : seg[0] == STAB ? 0.12F * (1.0F - seg[2]) : 0.0F;
            set(active, ease, -0.9F + flinch, -side * 0.4F, 0.0F);
            set(other, 1.0F, x, side * y, 0.0F);
            boolean looking = seg[0] == MOUTH || seg[1] == MOUTH;
            model.head.xRot = Mth.lerp(ease, model.head.xRot, model.head.xRot * 0.4F + (looking ? 0.05F : 0.5F));
        }
        model.hat.copyFrom(model.head);
        model.leftSleeve.copyFrom(model.leftArm);
        model.rightSleeve.copyFrom(model.rightArm);
    }

    private static void set(ModelPart part, float ease, float x, float y, float z) {
        part.xRot = Mth.lerp(ease, part.xRot, x);
        part.yRot = Mth.lerp(ease, part.yRot, y);
        part.zRot = Mth.lerp(ease, part.zRot, z);
    }

    @SubscribeEvent
    public static void onRenderHand(RenderHandEvent event) {
        Minecraft mc = Minecraft.getInstance();
        LocalPlayer player = mc.player;
        if (player == null || !player.isUsingItem() || player.getUseItemRemainingTicks() <= 0) {
            return;
        }
        ItemStack stack = player.getUseItem();
        boolean wrap = bandage(stack);
        if (!wrap && !kit(stack)) {
            return;
        }
        event.setCanceled(true);
        if (event.getHand() != player.getUsedItemHand()) {
            return;
        }
        float f = usedArm(player) == HumanoidArm.RIGHT ? 1.0F : -1.0F;
        float time = player.getTicksUsingItem() + event.getPartialTick();
        float ease = smooth(time / EASE_TICKS);
        PoseStack pose = event.getPoseStack();
        MultiBufferSource buffers = event.getMultiBufferSource();
        int light = event.getPackedLight();
        float drop = (1.0F - ease) * 0.35F;
        if (wrap) {
            float p = progress(player, stack, time);
            float phase = time * WRAP_RATE;
            Vector3f otherHand = new Vector3f(-f * 0.30F, -0.40F - drop, -1.05F);
            Vector3f wrist = new Vector3f(-f * 0.25F, -0.47F - drop, -0.98F);
            Vector3f mainHand = new Vector3f(wrist).add(0.07F * Mth.cos(phase) * ease, 0.07F * Mth.sin(phase) * ease,
                    0.05F * Mth.cos(phase) * ease - 0.04F);
            arm(pose, buffers, light, player, -f, otherHand, new Vector3f(-f * 0.42F, -0.85F, -0.66F));
            arm(pose, buffers, light, player, f, mainHand, new Vector3f(f * 0.40F, -0.85F, -0.66F));
            item(pose, buffers, light, player, stack, mainHand, 0.45F, f * (35.0F + Mth.sin(phase) * 25.0F), 1.0F - p * 0.5F);
            if (p > 0.2F) {
                Vector3f along = new Vector3f(otherHand).sub(new Vector3f(-f * 0.42F, -0.85F, -0.66F)).normalize();
                pose.pushPose();
                pose.translate(wrist.x, wrist.y, wrist.z);
                pose.mulPose(new Quaternionf().rotationTo(new Vector3f(0.0F, 0.0F, 1.0F), along));
                float size = 0.18F + 0.17F * smooth((p - 0.2F) / 0.6F);
                pose.scale(size, size, size);
                mc.getItemRenderer().renderStatic(player, stack, ItemDisplayContext.NONE, false, pose, buffers, player.level(), light,
                        net.minecraft.client.renderer.texture.OverlayTexture.NO_OVERLAY, 0);
                pose.popPose();
            }
            return;
        }
        float p = progress(player, stack, time);
        float[] seg = segment(p);
        float flinch = seg[1] == STAB ? seg[2] : seg[0] == STAB ? 1.0F - seg[2] : 0.0F;
        Vector3f mainHand = new Vector3f(f * 0.32F, -0.50F - drop - 0.02F * flinch, -0.95F);
        Vector3f forearm = new Vector3f(mainHand).add(f * 0.07F, -0.12F, 0.10F);
        Vector3f[] keys = {
                new Vector3f(-f * 0.55F, -0.55F - drop, -1.0F),
                new Vector3f(mainHand).add(-f * 0.04F, 0.10F, -0.02F),
                new Vector3f(-f * 0.03F, -0.16F, -0.55F),
                new Vector3f(-f * 0.12F, -0.25F, -0.85F),
                new Vector3f(forearm).add(-f * 0.10F, 0.08F, 0.0F),
                new Vector3f(forearm).add(-f * 0.02F, 0.01F, 0.0F)};
        Vector3f otherHand = new Vector3f(keys[(int) seg[0]]).lerp(keys[(int) seg[1]], seg[2]);
        if (seg[0] == KIT && seg[1] == KIT) {
            otherHand.y -= 0.05F * Math.abs(Mth.sin(time * DIG_RATE));
        }
        arm(pose, buffers, light, player, f, mainHand, new Vector3f(f * 0.45F, -0.85F, -0.66F));
        item(pose, buffers, light, player, stack, new Vector3f(mainHand).add(-f * 0.02F, 0.03F, 0.04F), 0.62F, 0.0F, 1.0F);
        arm(pose, buffers, light, player, -f, otherHand, new Vector3f(-f * 0.42F, -0.85F, -0.66F));
        if (p > 0.27F && p < 0.40F) {
            float swallow = p > 0.37F ? 1.0F - (p - 0.37F) / 0.03F : 1.0F;
            item(pose, buffers, light, player, new ItemStack(ModItems.PAINKILLERS.get()), new Vector3f(otherHand).add(f * 0.01F, 0.04F, 0.02F),
                    0.22F, 0.0F, swallow);
        } else if (p > 0.60F && p < 0.92F) {
            ItemStack syringe = new ItemStack(ModItems.MERIDIAN_SERUM.get());
            syringe.set(DataComponents.CUSTOM_MODEL_DATA, new CustomModelData(1));
            float aim = (float) Math.toDegrees(Math.atan2(forearm.y - otherHand.y, forearm.x - otherHand.x)) + 135.0F;
            if (p < 0.68F) {
                aim = Mth.lerp(smooth((p - 0.60F) / 0.08F), -45.0F + 135.0F, aim);
            }
            item(pose, buffers, light, player, syringe, new Vector3f(otherHand).add(0.0F, 0.03F, 0.02F), 0.34F, aim, 1.0F);
        }
    }

    private static void arm(PoseStack pose, MultiBufferSource buffers, int light, AbstractClientPlayer player, float f, Vector3f hand,
            Vector3f shoulderGoal) {
        Vector3f baseShoulder = new Vector3f(f * SHOULDER.x, SHOULDER.y, SHOULDER.z);
        Vector3f baseHand = new Vector3f(f * HAND.x, HAND.y, HAND.z);
        Vector3f reach = new Vector3f(baseHand).sub(baseShoulder);
        float length = reach.length();
        Vector3f dir = new Vector3f(hand).sub(shoulderGoal).normalize();
        Vector3f shoulder = new Vector3f(hand).sub(new Vector3f(dir).mul(length));
        Quaternionf turn = new Quaternionf().rotationTo(new Vector3f(reach).normalize(), dir);
        pose.pushPose();
        pose.translate(shoulder.x, shoulder.y, shoulder.z);
        pose.mulPose(turn);
        pose.translate(-baseShoulder.x, -baseShoulder.y, -baseShoulder.z);
        pose.translate(f * 0.64000005F, -0.6F, -0.71999997F);
        pose.mulPose(Axis.YP.rotationDegrees(f * 45.0F));
        pose.translate(f * -1.0F, 3.6F, 3.5F);
        pose.mulPose(Axis.ZP.rotationDegrees(f * 120.0F));
        pose.mulPose(Axis.XP.rotationDegrees(200.0F));
        pose.mulPose(Axis.YP.rotationDegrees(f * -135.0F));
        pose.translate(f * 5.6F, 0.0F, 0.0F);
        PlayerRenderer renderer = (PlayerRenderer) Minecraft.getInstance().getEntityRenderDispatcher().getRenderer(player);
        if (f > 0.0F) {
            renderer.renderRightHand(pose, buffers, light, player);
        } else {
            renderer.renderLeftHand(pose, buffers, light, player);
        }
        pose.popPose();
    }

    private static void item(PoseStack pose, MultiBufferSource buffers, int light, Player player, ItemStack stack, Vector3f at, float size,
            float roll, float scale) {
        if (scale <= 0.0F) {
            return;
        }
        pose.pushPose();
        pose.translate(at.x, at.y, at.z);
        pose.mulPose(Axis.XP.rotationDegrees(-20.0F));
        pose.mulPose(Axis.ZP.rotationDegrees(roll));
        float s = size * scale;
        pose.scale(s, s, s);
        Minecraft.getInstance().getItemRenderer().renderStatic(player, stack, ItemDisplayContext.NONE, false, pose, buffers, player.level(), light,
                net.minecraft.client.renderer.texture.OverlayTexture.NO_OVERLAY, 0);
        pose.popPose();
    }
}
