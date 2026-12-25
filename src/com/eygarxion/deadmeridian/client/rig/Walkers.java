package com.eygarxion.deadmeridian.client.rig;

import com.eygarxion.deadmeridian.DeadMeridian;
import com.eygarxion.deadmeridian.client.feel.FeelConfig;
import net.minecraft.client.model.HumanoidModel;
import net.minecraft.client.model.ZombieModel;
import net.minecraft.client.model.geom.ModelPart;
import net.minecraft.client.renderer.entity.EntityRendererProvider;
import net.minecraft.core.registries.BuiltInRegistries;
import net.minecraft.world.entity.EntityType;
import net.minecraft.world.entity.EquipmentSlot;
import net.minecraft.world.entity.monster.Zombie;
import net.minecraft.world.item.ArmorItem;
import net.minecraft.world.item.ItemStack;
import net.neoforged.api.distmarker.Dist;
import net.neoforged.bus.api.EventPriority;
import net.neoforged.bus.api.SubscribeEvent;
import net.neoforged.fml.common.EventBusSubscriber;
import net.neoforged.neoforge.client.event.RenderLivingEvent;

/** Draws the common zombie with a {@link WalkerRig}, but only where nobody else has plans for it. */
@EventBusSubscriber(modid = DeadMeridian.MOD_ID, value = Dist.CLIENT)
public final class Walkers {
    private static WalkerRenderer renderer;

    private Walkers() {
    }

    public static void load(EntityRendererProvider.Context context) {
        renderer = new WalkerRenderer(context);
    }

    /** First of all listeners: whoever listens to this event as well hears it again for our renderer, with the end that belongs to it. */
    @SubscribeEvent(priority = EventPriority.HIGHEST)
    public static void onRender(RenderLivingEvent.Pre<?, ?> event) {
        if (renderer == null || event.getRenderer() == renderer || !(event.getEntity() instanceof Zombie mob) || !ours(mob)
                || !(event.getRenderer().getModel() instanceof ZombieModel<?> model) || !plain(model) || !FeelConfig.on(FeelConfig.ZOMBIES)) {
            return;
        }
        event.setCanceled(true);
        float partial = event.getPartialTick();
        renderer.render(mob, mob.getViewYRot(partial), partial, event.getPoseStack(), event.getMultiBufferSource(), event.getPackedLight());
    }

    /** The young are built differently, and a gun wants to be held the way its own mod says. */
    private static boolean ours(Zombie mob) {
        if (mob.getType() != EntityType.ZOMBIE && mob.getType() != EntityType.HUSK || mob.isBaby() || mob.isPassenger() || mob.isInvisible()) {
            return false;
        }
        ItemStack hat = mob.getItemBySlot(EquipmentSlot.HEAD);
        return (hat.isEmpty() || hat.getItem() instanceof ArmorItem)
                && !BuiltInRegistries.ITEM.getKey(mob.getMainHandItem().getItem()).getNamespace().equals("tacz");
    }

    /** Packs that model or animate the zombie put parts of their own into its model. */
    private static boolean plain(HumanoidModel<?> model) {
        for (ModelPart part : new ModelPart[]{model.head, model.body, model.leftArm, model.rightLeg}) {
            if (part.getClass() != ModelPart.class) {
                return false;
            }
        }
        return true;
    }
}
