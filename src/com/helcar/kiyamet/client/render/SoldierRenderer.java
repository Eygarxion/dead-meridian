package com.helcar.kiyamet.client.render;

import com.helcar.kiyamet.Kiyamet;
import com.helcar.kiyamet.entity.Bandit;
import com.helcar.kiyamet.entity.Soldier;
import net.minecraft.client.renderer.entity.EntityRendererProvider;
import net.minecraft.resources.ResourceLocation;


public class SoldierRenderer extends BanditRenderer {
    private static final ResourceLocation[] SKINS = {
            Kiyamet.id("textures/entity/soldier/soldier_desert.png"),
            Kiyamet.id("textures/entity/soldier/soldier_forest.png"),
            Kiyamet.id("textures/entity/soldier/soldier_night.png")};

    public SoldierRenderer(EntityRendererProvider.Context context) {
        super(context);
    }

    @Override
    public ResourceLocation getTextureLocation(Bandit bandit) {
        return bandit instanceof Soldier soldier ? SKINS[Math.floorMod(soldier.camo(), SKINS.length)] : super.getTextureLocation(bandit);
    }
}
