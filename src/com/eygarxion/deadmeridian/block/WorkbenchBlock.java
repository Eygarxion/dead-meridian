package com.eygarxion.deadmeridian.block;

import com.eygarxion.deadmeridian.crafting.WorkbenchBlockEntity;
import com.eygarxion.deadmeridian.crafting.WorkbenchMenu;
import com.eygarxion.deadmeridian.registry.ModBlockEntities;
import net.minecraft.core.BlockPos;
import net.minecraft.network.chat.Component;
import net.minecraft.world.InteractionResult;
import net.minecraft.world.SimpleMenuProvider;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.level.Level;
import net.minecraft.world.level.block.EntityBlock;
import net.minecraft.world.level.block.entity.BlockEntity;
import net.minecraft.world.level.block.entity.BlockEntityTicker;
import net.minecraft.world.level.block.entity.BlockEntityType;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.phys.BlockHitResult;


public class WorkbenchBlock extends DecorBlock implements EntityBlock, Usable {
    public WorkbenchBlock(Properties properties, double[]... boxes) {
        super(properties, true, boxes);
    }

    @Override
    protected InteractionResult useWithoutItem(BlockState state, Level level, BlockPos pos, Player player, BlockHitResult hit) {
        if (!level.isClientSide) {
            open(player, level, pos);
        }
        return InteractionResult.sidedSuccess(level.isClientSide);
    }

    public static void open(Player player, Level level, BlockPos pos) {
        if (level.getBlockEntity(pos) instanceof WorkbenchBlockEntity bench) {
            player.openMenu(new SimpleMenuProvider((id, inventory, p) -> new WorkbenchMenu(id, inventory, bench),
                    Component.translatable("block.deadmeridian.military_workbench")));
        }
    }

    @Override
    protected void onRemove(BlockState state, Level level, BlockPos pos, BlockState newState, boolean moved) {
        if (!state.is(newState.getBlock()) && level.getBlockEntity(pos) instanceof WorkbenchBlockEntity bench) {
            bench.dropAll();
        }
        super.onRemove(state, level, pos, newState, moved);
    }

    @Override
    public BlockEntity newBlockEntity(BlockPos pos, BlockState state) {
        return new WorkbenchBlockEntity(pos, state);
    }

    @Override
    @SuppressWarnings("unchecked")
    public <T extends BlockEntity> BlockEntityTicker<T> getTicker(Level level, BlockState state, BlockEntityType<T> type) {
        if (level.isClientSide || type != ModBlockEntities.WORKBENCH.get()) {
            return null;
        }
        return (l, p, s, be) -> WorkbenchBlockEntity.tick(l, p, s, (WorkbenchBlockEntity) be);
    }
}
