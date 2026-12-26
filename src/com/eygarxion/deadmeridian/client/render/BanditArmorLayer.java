package com.eygarxion.deadmeridian.client.render;

import com.eygarxion.deadmeridian.client.model.BanditModel;
import com.eygarxion.deadmeridian.client.model.armor.OutfitModel;
import com.eygarxion.deadmeridian.entity.Bandit;
import net.minecraft.client.model.HumanoidModel;
import net.minecraft.client.model.Model;
import net.minecraft.client.renderer.entity.RenderLayerParent;
import net.minecraft.client.renderer.entity.layers.HumanoidArmorLayer;
import net.minecraft.client.resources.model.ModelManager;
import net.minecraft.world.entity.EquipmentSlot;
import net.minecraft.world.item.ItemStack;

public class BanditArmorLayer extends HumanoidArmorLayer<Bandit, BanditModel, HumanoidModel<Bandit>> {
    private final BentArmor bent = new BentArmor();

    public BanditArmorLayer(RenderLayerParent<Bandit, BanditModel> parent, HumanoidModel<Bandit> inner, HumanoidModel<Bandit> outer,
            ModelManager models) {
        super(parent, inner, outer, models);
    }

    @Override
    protected Model getArmorModelHook(Bandit bandit, ItemStack stack, EquipmentSlot slot, HumanoidModel<Bandit> model) {
        Model chosen = super.getArmorModelHook(bandit, stack, slot, model);
        return chosen.getClass() == HumanoidModel.class || chosen instanceof OutfitModel ? bent.wrap((HumanoidModel<?>) chosen, getParentModel())
                : chosen;
    }
}
