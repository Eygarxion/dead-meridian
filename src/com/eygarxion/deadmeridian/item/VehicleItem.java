package com.eygarxion.deadmeridian.item;

import com.eygarxion.deadmeridian.block.VehicleBlock;
import com.eygarxion.deadmeridian.block.VehicleStorage;
import com.eygarxion.deadmeridian.block.VehicleType;
import net.minecraft.core.BlockPos;
import net.minecraft.core.Direction;
import net.minecraft.network.chat.Component;
import net.minecraft.sounds.SoundEvents;
import net.minecraft.sounds.SoundSource;
import net.minecraft.world.InteractionResult;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.item.BlockItem;
import net.minecraft.world.item.context.BlockPlaceContext;
import net.minecraft.world.level.Level;
import net.minecraft.world.level.block.Block;


public class VehicleItem extends BlockItem {
    public VehicleItem(VehicleBlock block, Properties properties) {
        super(block, properties);
    }

    @Override
    public InteractionResult place(BlockPlaceContext context) {
        VehicleBlock block = (VehicleBlock) getBlock();
        VehicleType type = block.type();
        Level level = context.getLevel();
        Player player = context.getPlayer();
        BlockPos origin = context.getClickedPos();
        Direction facing = context.getHorizontalDirection().getOpposite();
        for (int i = 0; i < type.cells(); i++) {
            BlockPos at = type.cell(origin, facing, i);
            if (!level.isInWorldBounds(at) || !level.getBlockState(at).canBeReplaced()) {
                if (player != null && level.isClientSide) {
                    player.displayClientMessage(Component.translatable("message.deadmeridian.vehicle.no_room"), true);
                }
                return InteractionResult.FAIL;
            }
        }
        if (!level.isClientSide) {
            for (int i = 0; i < type.cells(); i++) {
                BlockPos at = type.cell(origin, facing, i);
                level.setBlock(at, block.cellState(facing, i), Block.UPDATE_ALL);
                if (level.getBlockEntity(at) instanceof VehicleStorage storage) {
                    storage.markPlaced();
                }
            }
            level.playSound(null, origin, SoundEvents.IRON_DOOR_CLOSE, SoundSource.BLOCKS, 1.0F, 0.6F);
        }
        if (player == null || !player.getAbilities().instabuild) {
            context.getItemInHand().shrink(1);
        }
        return InteractionResult.sidedSuccess(level.isClientSide);
    }
}
