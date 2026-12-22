package com.eygarxion.deadmeridian.item;

import com.eygarxion.deadmeridian.entity.Motorcycle;
import com.eygarxion.deadmeridian.registry.ModEntities;
import net.minecraft.core.BlockPos;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.world.InteractionResult;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.item.Item;
import net.minecraft.world.item.context.UseOnContext;
import net.minecraft.world.level.Level;


public class MotorcycleItem extends Item {
    public MotorcycleItem(Item.Properties properties) {
        super(properties);
    }

    @Override
    public InteractionResult useOn(UseOnContext context) {
        Level level = context.getLevel();
        BlockPos pos = context.getClickedPos().relative(context.getClickedFace());
        Motorcycle bike = ModEntities.MOTORCYCLE.get().create(level);
        if (bike == null) {
            return InteractionResult.FAIL;
        }
        Player player = context.getPlayer();
        bike.moveTo(pos.getX() + 0.5, pos.getY(), pos.getZ() + 0.5, player == null ? 0.0F : player.getYRot(), 0.0F);
        if (!level.noCollision(bike, bike.getBoundingBox())) {
            return InteractionResult.FAIL;
        }
        if (level instanceof ServerLevel server) {
            server.addFreshEntity(bike);
            if (player == null || !player.getAbilities().instabuild) {
                context.getItemInHand().shrink(1);
            }
        }
        return InteractionResult.sidedSuccess(level.isClientSide);
    }
}
