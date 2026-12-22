package com.eygarxion.deadmeridian.compat;

import com.eygarxion.deadmeridian.DeadMeridian;
import net.minecraft.server.level.ServerPlayer;
import net.puffish.skillsmod.api.Category;
import net.puffish.skillsmod.api.SkillsAPI;


public final class SkillReset {
    public static final String MOD = "puffish_skills";

    private SkillReset() {
    }

    public static boolean reset(ServerPlayer player) {
        Category category = SkillsAPI.getCategory(DeadMeridian.id("survivor")).orElse(null);
        if (category == null || category.getSpentPoints(player) <= 0) {
            return false;
        }
        category.resetSkills(player);
        return true;
    }
}
