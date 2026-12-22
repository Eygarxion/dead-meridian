package com.eygarxion.deadmeridian.client.render;

import com.eygarxion.deadmeridian.DeadMeridian;
import com.eygarxion.deadmeridian.client.model.ProfessorModel;
import com.eygarxion.deadmeridian.client.model.SurvivorModel;
import com.eygarxion.deadmeridian.entity.Professor;
import com.mojang.blaze3d.vertex.PoseStack;
import net.minecraft.client.renderer.entity.EntityRendererProvider;
import net.minecraft.client.renderer.entity.HumanoidMobRenderer;
import net.minecraft.resources.ResourceLocation;


public class ProfessorRenderer extends HumanoidMobRenderer<Professor, ProfessorModel> {
    private static final ResourceLocation SKIN = DeadMeridian.id("textures/entity/professor.png");

    public ProfessorRenderer(EntityRendererProvider.Context context) {
        super(context, new ProfessorModel(context.bakeLayer(SurvivorModel.MALE_LAYER)), 0.45F);
    }

    @Override
    public ResourceLocation getTextureLocation(Professor professor) {
        return SKIN;
    }

    @Override
    protected void scale(Professor professor, PoseStack poseStack, float partialTick) {
        poseStack.scale(0.9375F, 0.9375F, 0.9375F);
    }
}
