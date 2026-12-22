package com.eygarxion.deadmeridian.client;

import com.eygarxion.deadmeridian.entity.Wheelchair;
import net.minecraft.client.model.PlayerModel;
import net.minecraft.world.entity.player.Player;


public final class WheelchairGrip {
    private WheelchairGrip() {
    }

    public static void pose(PlayerModel<?> model, Player player) {
        if (!Wheelchair.pushing(player) || player.isUsingItem() || model.attackTime > 0.0F) {
            return;
        }
        model.rightArm.xRot = -1.2F;
        model.rightArm.yRot = -0.12F;
        model.rightArm.zRot = 0.0F;
        model.leftArm.xRot = -1.2F;
        model.leftArm.yRot = 0.12F;
        model.leftArm.zRot = 0.0F;
        model.leftSleeve.copyFrom(model.leftArm);
        model.rightSleeve.copyFrom(model.rightArm);
    }
}
