package com.eygarxion.deadmeridian.client.rig;

import com.eygarxion.deadmeridian.DeadMeridian;
import com.eygarxion.deadmeridian.client.FinisherStage;
import com.eygarxion.deadmeridian.client.feel.FeelConfig;
import com.eygarxion.deadmeridian.compat.Gore;
import net.minecraft.client.model.HumanoidModel;
import net.minecraft.client.model.ZombieModel;
import net.minecraft.client.model.geom.ModelPart;
import net.minecraft.client.renderer.entity.EntityRendererProvider;
import net.minecraft.client.renderer.entity.LivingEntityRenderer;
import net.minecraft.core.registries.BuiltInRegistries;
import net.minecraft.world.entity.EntityType;
import net.minecraft.world.entity.EquipmentSlot;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.entity.monster.Zombie;
import net.minecraft.world.item.ArmorItem;
import net.minecraft.world.item.ItemStack;
import net.neoforged.api.distmarker.Dist;
import net.neoforged.bus.api.EventPriority;
import net.neoforged.bus.api.SubscribeEvent;
import net.neoforged.fml.common.EventBusSubscriber;
import net.neoforged.neoforge.client.event.RenderLivingEvent;

import java.util.Collections;
import java.util.IdentityHashMap;
import java.util.Set;

@EventBusSubscriber(modid = DeadMeridian.MOD_ID, value = Dist.CLIENT)
public final class Walkers {
    private static final Set<HumanoidModel<?>> LENT = Collections.newSetFromMap(new IdentityHashMap<>());
    private static WalkerRenderer renderer;
    private static Stiff stiff;
    private static boolean drawing;

    private Walkers() {
    }

    public static void load(EntityRendererProvider.Context context) {
        renderer = new WalkerRenderer(context);
        stiff = new Stiff(renderer.getModel().rig);
        LENT.clear();
        Casting.load(context.getResourceManager());
    }

    static Rig rig() {
        return renderer.getModel().rig;
    }

    static boolean takes(Zombie mob, LivingEntityRenderer<?, ?> usual) {
        return renderer != null && usual != renderer && ours(mob) && usual.getModel() instanceof ZombieModel<?> model && plain(model)
                && FeelConfig.on(FeelConfig.ZOMBIES);
    }

    @SubscribeEvent(priority = EventPriority.HIGHEST)
    public static void onRender(RenderLivingEvent.Pre<?, ?> event) {
        if (!(event.getEntity() instanceof Zombie mob) || torn(mob) || !takes(mob, event.getRenderer())) {
            return;
        }
        event.setCanceled(true);
        float partial = event.getPartialTick();
        drawing = true;
        try {
            renderer.render(mob, mob.getViewYRot(partial), partial, event.getPoseStack(), event.getMultiBufferSource(), event.getPackedLight());
        } finally {
            drawing = false;
        }
    }

    public static LivingEntityRenderer<?, ?> drawer(LivingEntityRenderer<?, ?> usual) {
        return drawing ? renderer : usual;
    }

    public static void reclaim(HumanoidModel<?> model) {
        if (!LENT.isEmpty() && LENT.contains(model)) {
            Stiff.rest(model);
        }
    }

    public static void lend(HumanoidModel<?> model, LivingEntity body, float limbSwing, float limbSwingAmount, float ageInTicks, float netHeadYaw,
            float headPitch) {
        if (renderer == null || !(body instanceof Zombie mob) || !torn(mob) || !ours(mob) || !plain(model) || !FeelConfig.on(FeelConfig.ZOMBIES)) {
            return;
        }
        renderer.getModel().setupAnim(mob, limbSwing, limbSwingAmount, ageInTicks, netHeadYaw, headPitch);
        stiff.pose(model);
        LENT.add(model);
    }

    static boolean torn(Zombie mob) {
        return Gore.LOADED && (mob.isDeadOrDying() || mob.getHealth() < mob.getMaxHealth()) && FinisherStage.ofVictim(mob) == null;
    }

    private static boolean ours(Zombie mob) {
        if (mob.getType() != EntityType.ZOMBIE && mob.getType() != EntityType.HUSK || mob.isBaby() || mob.isPassenger() || mob.isInvisible()) {
            return false;
        }
        ItemStack hat = mob.getItemBySlot(EquipmentSlot.HEAD);
        return (hat.isEmpty() || hat.getItem() instanceof ArmorItem)
                && !BuiltInRegistries.ITEM.getKey(mob.getMainHandItem().getItem()).getNamespace().equals("tacz");
    }

    private static boolean plain(HumanoidModel<?> model) {
        for (ModelPart part : new ModelPart[]{model.head, model.body, model.leftArm, model.rightLeg}) {
            if (part.getClass() != ModelPart.class) {
                return false;
            }
        }
        return true;
    }
}
