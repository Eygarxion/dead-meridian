package com.eygarxion.deadmeridian.client.render;

import com.eygarxion.deadmeridian.DeadMeridian;
import com.eygarxion.deadmeridian.client.model.SurvivorModel;
import com.eygarxion.deadmeridian.entity.Survivor;
import com.mojang.blaze3d.vertex.PoseStack;
import net.minecraft.client.renderer.MultiBufferSource;
import net.minecraft.client.renderer.entity.EntityRendererProvider;
import net.minecraft.client.renderer.entity.HumanoidMobRenderer;
import net.minecraft.resources.ResourceLocation;


public class SurvivorRenderer extends HumanoidMobRenderer<Survivor, SurvivorModel> {
    private static final ResourceLocation[] SKINS = new ResourceLocation[Survivor.LOOKS];
    private static final ResourceLocation[] MALE_SKINS = new ResourceLocation[Survivor.MALE_LOOKS];

    static {
        for (int i = 0; i < SKINS.length; i++) {
            SKINS[i] = DeadMeridian.id("textures/entity/survivor/survivor_" + i + ".png");
        }
        for (int i = 0; i < MALE_SKINS.length; i++) {
            MALE_SKINS[i] = DeadMeridian.id("textures/entity/survivor/male_" + i + ".png");
        }
    }

    private final SurvivorModel female;
    private final SurvivorModel male;

    public SurvivorRenderer(EntityRendererProvider.Context context) {
        super(context, new SurvivorModel(context.bakeLayer(SurvivorModel.LAYER)), 0.45F);
        female = model;
        male = new SurvivorModel(context.bakeLayer(SurvivorModel.MALE_LAYER), true);
    }

    @Override
    public void render(Survivor survivor, float yaw, float partialTick, PoseStack poseStack, MultiBufferSource buffers, int light) {
        model = survivor.male() ? male : female;
        super.render(survivor, yaw, partialTick, poseStack, buffers, light);
    }

    @Override
    public ResourceLocation getTextureLocation(Survivor survivor) {
        return survivor.male() ? MALE_SKINS[Math.floorMod(survivor.look(), MALE_SKINS.length)] : SKINS[Math.floorMod(survivor.look(), SKINS.length)];
    }

    @Override
    protected void scale(Survivor survivor, PoseStack poseStack, float partialTick) {
        float s = survivor.male() ? 0.9375F : 0.92F;
        poseStack.scale(s, s, s);
    }
}
