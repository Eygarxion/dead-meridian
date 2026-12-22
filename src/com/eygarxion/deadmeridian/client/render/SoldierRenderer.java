package com.eygarxion.deadmeridian.client.render;

import com.eygarxion.deadmeridian.DeadMeridian;
import com.eygarxion.deadmeridian.entity.Bandit;
import com.eygarxion.deadmeridian.entity.Soldier;
import net.minecraft.client.renderer.entity.EntityRendererProvider;
import net.minecraft.resources.ResourceLocation;


public class SoldierRenderer extends BanditRenderer {
    private static final ResourceLocation[] SKINS = {
            DeadMeridian.id("textures/entity/soldier/soldier_desert.png"),
            DeadMeridian.id("textures/entity/soldier/soldier_forest.png"),
            DeadMeridian.id("textures/entity/soldier/soldier_night.png")};

    public SoldierRenderer(EntityRendererProvider.Context context) {
        super(context);
    }

    @Override
    public ResourceLocation getTextureLocation(Bandit bandit) {
        return bandit instanceof Soldier soldier ? SKINS[Math.floorMod(soldier.camo(), SKINS.length)] : super.getTextureLocation(bandit);
    }
}
