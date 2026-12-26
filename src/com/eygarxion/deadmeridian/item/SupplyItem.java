package com.eygarxion.deadmeridian.item;

import com.eygarxion.deadmeridian.registry.ModAttributes;
import com.eygarxion.deadmeridian.skill.SkillEffects;
import net.minecraft.ChatFormatting;
import net.minecraft.network.chat.Component;
import net.minecraft.sounds.SoundEvent;
import net.minecraft.sounds.SoundSource;
import net.minecraft.world.InteractionHand;
import net.minecraft.world.InteractionResultHolder;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.item.Item;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.item.ItemUtils;
import net.minecraft.world.item.TooltipFlag;
import net.minecraft.world.item.UseAnim;
import net.minecraft.world.level.Level;

import java.util.List;
import java.util.function.Consumer;

public class SupplyItem extends Item {
    private final int duration;
    private final UseAnim animation;
    private final SoundEvent sound;
    private final Consumer<LivingEntity> effect;

    public SupplyItem(Properties properties, int duration, UseAnim animation, SoundEvent sound, Consumer<LivingEntity> effect) {
        super(properties);
        this.duration = duration;
        this.animation = animation;
        this.sound = sound;
        this.effect = effect;
    }

    @Override
    public InteractionResultHolder<ItemStack> use(Level level, Player player, InteractionHand hand) {
        return ItemUtils.startUsingInstantly(level, player, hand);
    }

    @Override
    public int getUseDuration(ItemStack stack, LivingEntity entity) {
        return Math.max(1, (int) Math.round(duration * (1.0 - SkillEffects.value(entity, ModAttributes.MEDICAL_SPEED))));
    }

    @Override
    public UseAnim getUseAnimation(ItemStack stack) {
        return animation;
    }

    @Override
    public ItemStack finishUsingItem(ItemStack stack, Level level, LivingEntity entity) {
        if (!level.isClientSide) {
            float before = entity.getHealth();
            effect.accept(entity);
            float healed = entity.getHealth() - before;
            double potency = SkillEffects.value(entity, ModAttributes.MEDICAL_POTENCY);
            if (healed > 0.0F && potency > 0.0) {
                entity.heal((float) (healed * potency));
            }
            level.playSound(null, entity.blockPosition(), sound, SoundSource.PLAYERS, 0.8F, 1.0F + (level.getRandom().nextFloat() - 0.5F) * 0.2F);
        }
        if (!(entity instanceof Player player) || !player.getAbilities().instabuild) {
            stack.shrink(1);
        }
        return stack;
    }

    @Override
    public void appendHoverText(ItemStack stack, TooltipContext context, List<Component> tooltip, TooltipFlag flag) {
        tooltip.add(Component.translatable(getDescriptionId() + ".desc").withStyle(ChatFormatting.GRAY));
    }
}
