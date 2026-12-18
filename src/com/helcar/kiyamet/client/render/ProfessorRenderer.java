package com.helcar.kiyamet.client.render;

import com.helcar.kiyamet.Kiyamet;
import com.helcar.kiyamet.client.model.ProfessorModel;
import com.helcar.kiyamet.client.model.SurvivorModel;
import com.helcar.kiyamet.entity.Professor;
import com.mojang.blaze3d.vertex.PoseStack;
import net.minecraft.client.renderer.entity.EntityRendererProvider;
import net.minecraft.client.renderer.entity.HumanoidMobRenderer;
import net.minecraft.resources.ResourceLocation;


public class ProfessorRenderer extends HumanoidMobRenderer<Professor, ProfessorModel> {
    private static final ResourceLocation SKIN = Kiyamet.id("textures/entity/professor.png");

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
