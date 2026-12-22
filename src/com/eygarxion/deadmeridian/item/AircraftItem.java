package com.eygarxion.deadmeridian.item;

import com.eygarxion.deadmeridian.entity.Aircraft;
import net.minecraft.core.BlockPos;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.world.InteractionResult;
import net.minecraft.world.entity.EntityType;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.item.Item;
import net.minecraft.world.item.context.UseOnContext;
import net.minecraft.world.level.Level;
import java.util.function.Supplier;


public class AircraftItem extends Item {
    private final Supplier<? extends EntityType<? extends Aircraft>> type;

    public AircraftItem(Supplier<? extends EntityType<? extends Aircraft>> type, Item.Properties properties) {
        super(properties);
        this.type = type;
    }

    @Override
    public InteractionResult useOn(UseOnContext context) {
        Level level = context.getLevel();
        BlockPos pos = context.getClickedPos().relative(context.getClickedFace());
        Aircraft aircraft = type.get().create(level);
        if (aircraft == null) {
            return InteractionResult.FAIL;
        }
        Player player = context.getPlayer();
        aircraft.moveTo(pos.getX() + 0.5, pos.getY(), pos.getZ() + 0.5, player == null ? 0.0F : player.getYRot(), 0.0F);
        if (!level.noCollision(aircraft, aircraft.getBoundingBox())) {
            return InteractionResult.FAIL;
        }
        if (level instanceof ServerLevel server) {
            server.addFreshEntity(aircraft);
            if (player == null || !player.getAbilities().instabuild) {
                context.getItemInHand().shrink(1);
            }
        }
        return InteractionResult.sidedSuccess(level.isClientSide);
    }
}
