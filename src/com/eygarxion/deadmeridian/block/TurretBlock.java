package com.eygarxion.deadmeridian.block;

import com.eygarxion.deadmeridian.registry.ModBlocks;
import net.minecraft.ChatFormatting;
import net.minecraft.core.BlockPos;
import net.minecraft.network.chat.Component;
import net.minecraft.world.Containers;
import net.minecraft.world.InteractionResult;
import net.minecraft.world.SimpleMenuProvider;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.inventory.ChestMenu;
import net.minecraft.world.inventory.MenuType;
import net.minecraft.world.item.Item;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.item.TooltipFlag;
import net.minecraft.world.item.context.BlockPlaceContext;
import net.minecraft.world.level.Level;
import net.minecraft.world.level.block.EntityBlock;
import net.minecraft.world.level.block.entity.BlockEntity;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.phys.BlockHitResult;
import net.neoforged.fml.ModList;

import java.util.List;

public class TurretBlock extends SeatBlock implements EntityBlock {
    private final TurretBlockEntity.Kind kind;

    public TurretBlock(Properties properties, TurretBlockEntity.Kind kind, double seatHeight, double[]... boxes) {
        super(properties, seatHeight, boxes);
        this.kind = kind;
    }

    public TurretBlockEntity.Kind kind() {
        return kind;
    }

    @Override
    protected double seatBack() {
        return 0.375;
    }

    @Override
    public BlockState getStateForPlacement(BlockPlaceContext context) {
        return defaultBlockState().setValue(FACING, context.getHorizontalDirection());
    }

    @Override
    public BlockEntity newBlockEntity(BlockPos pos, BlockState state) {
        return new TurretBlockEntity(pos, state);
    }

    @Override
    protected InteractionResult useWithoutItem(BlockState state, Level level, BlockPos pos, Player player, BlockHitResult hit) {
        if (player.isSecondaryUseActive()) {
            if (!level.isClientSide && level.getBlockEntity(pos) instanceof TurretBlockEntity turret) {
                player.openMenu(new SimpleMenuProvider((id, inventory, p) -> new ChestMenu(MenuType.GENERIC_9x1, id, inventory, turret.ammo(), 1),
                        getName()));
            }
            return InteractionResult.sidedSuccess(level.isClientSide);
        }
        return super.useWithoutItem(state, level, pos, player, hit);
    }

    @Override
    protected void onRemove(BlockState state, Level level, BlockPos pos, BlockState next, boolean moved) {
        if (!state.is(next.getBlock()) && level.getBlockEntity(pos) instanceof TurretBlockEntity turret) {
            Containers.dropContents(level, pos, turret.ammo());
        }
        super.onRemove(state, level, pos, next, moved);
    }

    @Override
    public void appendHoverText(ItemStack stack, Item.TooltipContext context, List<Component> tooltip, TooltipFlag flag) {
        super.appendHoverText(stack, context, tooltip, flag);
        boolean aa = this == ModBlocks.AA_GUN.get();
        tooltip.add(Component.translatable("tooltip.deadmeridian.turret.ammo").withStyle(ChatFormatting.GRAY));
        tooltip.add(Component.literal(" - ").append(Component.translatable(aa ? "item.deadmeridian.aa_shell" : "item.deadmeridian.hmg_belt"))
                .withStyle(ChatFormatting.GOLD));
        if (!aa && ModList.get().isLoaded("tacz")) {
            tooltip.add(Component.literal(" - ").append(Component.translatable("tooltip.deadmeridian.turret.tacz")).withStyle(ChatFormatting.GOLD));
        }
        tooltip.add(Component.translatable("tooltip.deadmeridian.turret.load").withStyle(ChatFormatting.DARK_GRAY));
    }
}
