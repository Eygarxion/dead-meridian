package com.eygarxion.deadmeridian.client.rig;

import com.eygarxion.deadmeridian.client.model.armor.OutfitModel;
import com.eygarxion.deadmeridian.client.render.ClipConsumer;
import com.mojang.blaze3d.vertex.PoseStack;
import com.mojang.blaze3d.vertex.VertexConsumer;
import com.mojang.math.Axis;
import net.minecraft.client.model.HumanoidModel;
import net.minecraft.client.model.Model;
import net.minecraft.client.model.geom.ModelLayers;
import net.minecraft.client.model.geom.ModelPart;
import net.minecraft.client.model.geom.PartPose;
import net.minecraft.client.renderer.ItemInHandRenderer;
import net.minecraft.client.renderer.MultiBufferSource;
import net.minecraft.client.renderer.RenderType;
import net.minecraft.client.renderer.entity.EntityRendererProvider;
import net.minecraft.client.renderer.entity.MobRenderer;
import net.minecraft.client.renderer.entity.RenderLayerParent;
import net.minecraft.client.renderer.entity.layers.HumanoidArmorLayer;
import net.minecraft.client.renderer.entity.layers.RenderLayer;
import net.minecraft.client.resources.model.ModelManager;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.world.entity.EntityType;
import net.minecraft.world.entity.EquipmentSlot;
import net.minecraft.world.entity.HumanoidArm;
import net.minecraft.world.entity.monster.Zombie;
import net.minecraft.world.item.ItemDisplayContext;
import net.minecraft.world.item.ItemStack;

/** The zombie and the husk of the game on bones of our own. Texture, armour and whatever they hold stay what they are. */
final class WalkerRenderer extends MobRenderer<Zombie, WalkerModel> {
    private static final ResourceLocation ZOMBIE = ResourceLocation.withDefaultNamespace("textures/entity/zombie/zombie.png");
    private static final ResourceLocation HUSK = ResourceLocation.withDefaultNamespace("textures/entity/zombie/husk.png");
    private static final float HUSK_SIZE = 1.0625F;
    private static final float PIXEL = 1.0F / 16.0F;
    private static final float TALL = 24.0F;

    WalkerRenderer(EntityRendererProvider.Context context) {
        super(context, new WalkerModel(context.getResourceManager()), 0.5F);
        addLayer(new Armor(context));
        addLayer(new Hands(context.getItemInHandRenderer()));
    }

    @Override
    public ResourceLocation getTextureLocation(Zombie mob) {
        return mob.getType() == EntityType.HUSK ? HUSK : ZOMBIE;
    }

    @Override
    protected void scale(Zombie mob, PoseStack stack, float partial) {
        if (mob.getType() == EntityType.HUSK) {
            stack.scale(HUSK_SIZE, HUSK_SIZE, HUSK_SIZE);
        }
    }

    @Override
    protected boolean isShaking(Zombie mob) {
        return super.isShaking(mob) || mob.isUnderWaterConverting();
    }

    @Override
    protected float getFlipDegrees(Zombie mob) {
        return 0.0F;
    }

    /** The stack is where a part of a vanilla model starts from, only that the bone has already moved. */
    private void enter(PoseStack stack, int bone) {
        Skeleton bones = model.rig.bones;
        model.follow(stack, bone);
        stack.translate(-bones.joint(bone, 0), TALL - bones.joint(bone, 1), -bones.joint(bone, 2));
        stack.scale(-1.0F / PIXEL, -1.0F / PIXEL, 1.0F / PIXEL);
    }

    private final class Hands extends RenderLayer<Zombie, WalkerModel> {
        private final ItemInHandRenderer items;
        private final int[] bones = {model.rig.bones.find("hand_l"), model.rig.bones.find("hand_r")};

        private Hands(ItemInHandRenderer items) {
            super(WalkerRenderer.this);
            this.items = items;
        }

        @Override
        public void render(PoseStack stack, MultiBufferSource buffers, int light, Zombie mob, float limbSwing, float limbSwingAmount,
                           float partial, float ageInTicks, float netHeadYaw, float headPitch) {
            boolean lefty = mob.getMainArm() == HumanoidArm.LEFT;
            hold(stack, buffers, light, mob, lefty ? mob.getOffhandItem() : mob.getMainHandItem(), false);
            hold(stack, buffers, light, mob, lefty ? mob.getMainHandItem() : mob.getOffhandItem(), true);
        }

        private void hold(PoseStack stack, MultiBufferSource buffers, int light, Zombie mob, ItemStack item, boolean left) {
            if (item.isEmpty()) {
                return;
            }
            stack.pushPose();
            enter(stack, bones[left ? 0 : 1]);
            stack.translate((left ? 5.0F : -5.0F) * PIXEL, 2.0F * PIXEL, 0.0F);
            stack.mulPose(Axis.XP.rotationDegrees(-90.0F));
            stack.mulPose(Axis.YP.rotationDegrees(180.0F));
            stack.translate((left ? -1.0F : 1.0F) * PIXEL, 0.125F, -0.625F);
            items.renderItem(mob, item, left ? ItemDisplayContext.THIRD_PERSON_LEFT_HAND : ItemDisplayContext.THIRD_PERSON_RIGHT_HAND, left, stack, buffers, light);
            stack.popPose();
        }
    }

    /** Lets the game choose and colour the armour, then hangs the pieces on the bones. */
    private final class Armor extends RenderLayer<Zombie, WalkerModel> {
        private final Worn worn;

        private Armor(EntityRendererProvider.Context context) {
            super(WalkerRenderer.this);
            HumanoidModel<Zombie> still = new HumanoidModel<>(context.bakeLayer(ModelLayers.ZOMBIE));
            worn = new Worn(new RenderLayerParent<>() {
                @Override
                public HumanoidModel<Zombie> getModel() {
                    return still;
                }

                @Override
                public ResourceLocation getTextureLocation(Zombie mob) {
                    return WalkerRenderer.this.getTextureLocation(mob);
                }
            }, new HumanoidModel<>(context.bakeLayer(ModelLayers.ZOMBIE_INNER_ARMOR)), new HumanoidModel<>(context.bakeLayer(ModelLayers.ZOMBIE_OUTER_ARMOR)), context.getModelManager());
        }

        @Override
        public void render(PoseStack stack, MultiBufferSource buffers, int light, Zombie mob, float limbSwing, float limbSwingAmount,
                           float partial, float ageInTicks, float netHeadYaw, float headPitch) {
            worn.render(stack, buffers, light, mob, limbSwing, limbSwingAmount, partial, ageInTicks, netHeadYaw, headPitch);
        }
    }

    private final class Worn extends HumanoidArmorLayer<Zombie, HumanoidModel<Zombie>, HumanoidModel<Zombie>> {
        private final Hung hung = new Hung();

        private Worn(RenderLayerParent<Zombie, HumanoidModel<Zombie>> parent, HumanoidModel<Zombie> inner, HumanoidModel<Zombie> outer, ModelManager models) {
            super(parent, inner, outer, models);
        }

        @Override
        protected Model getArmorModelHook(Zombie mob, ItemStack stack, EquipmentSlot slot, HumanoidModel<Zombie> model) {
            Model chosen = super.getArmorModelHook(mob, stack, slot, model);
            hung.armor = chosen instanceof HumanoidModel<?> humanoid ? humanoid : null;
            return hung.armor == null ? chosen : hung;
        }
    }

    /** An armour model cut where the zombie has joints. */
    private final class Hung extends Model {
        /** Joints counted from the top of the limb, and the bones above and below them. */
        private static final float[] ARM = {4.0F};
        private static final float[] LEG = {6.0F, 10.0F};
        private static final float[] BODY = {6.0F};
        private static final float[] WHOLE = {};
        /** Both sides of a cut reach a little over it, or a bent back shows the shirt through the slit. */
        private static final float LAP = 1.0F;

        private final ClipConsumer over = new ClipConsumer();
        private final ClipConsumer under = new ClipConsumer();
        private final int head = model.rig.bones.find("head");
        private final int[] body = {model.rig.bones.find("chest"), model.rig.bones.find("waist")};
        private final int[][] arms = {limb("arm_l", "fore_l"), limb("arm_r", "fore_r")};
        private final int[][] legs = {limb("leg_l", "shin_l", "foot_l"), limb("leg_r", "shin_r", "foot_r")};
        private HumanoidModel<?> armor;

        private Hung() {
            super(RenderType::armorCutoutNoCull);
        }

        private int[] limb(String... names) {
            int[] bones = new int[names.length];
            for (int i = 0; i < names.length; i++) {
                bones[i] = model.rig.bones.find(names[i]);
            }
            return bones;
        }

        @Override
        public void renderToBuffer(PoseStack stack, VertexConsumer out, int light, int overlay, int color) {
            piece(armor.head, stack, out, light, overlay, color, WHOLE, head);
            piece(armor.hat, stack, out, light, overlay, color, WHOLE, head);
            piece(armor.body, stack, out, light, overlay, color, BODY, body);
            piece(armor.leftArm, stack, out, light, overlay, color, ARM, arms[0]);
            piece(armor.rightArm, stack, out, light, overlay, color, ARM, arms[1]);
            piece(armor.leftLeg, stack, out, light, overlay, color, LEG, legs[0]);
            piece(armor.rightLeg, stack, out, light, overlay, color, LEG, legs[1]);
        }

        private void piece(ModelPart part, PoseStack stack, VertexConsumer out, int light, int overlay, int color, float[] joints, int... bones) {
            if (!part.visible) {
                return;
            }
            PartPose pose = part.storePose();
            for (int i = 0; i < bones.length; i++) {
                stack.pushPose();
                enter(stack, bones[i]);
                stack.translate(pose.x * PIXEL, pose.y * PIXEL, pose.z * PIXEL);
                part.loadPose(PartPose.ZERO);
                if (armor instanceof OutfitModel outfit) {
                    outfit.piece(part, joints, LAP, i, stack, out, light, overlay, color);
                } else {
                    VertexConsumer cut = out;
                    if (i < bones.length - 1) {
                        cut = over.begin(cut, stack.last().pose(), (joints[i] + LAP) * PIXEL, true);
                    }
                    if (i > 0) {
                        cut = under.begin(cut, stack.last().pose(), (joints[i - 1] - LAP) * PIXEL, false);
                    }
                    part.render(stack, cut, light, overlay, color);
                }
                part.loadPose(pose);
                stack.popPose();
            }
        }
    }
}
