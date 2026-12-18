package com.helcar.kiyamet.compat;

import com.helcar.kiyamet.Kiyamet;
import net.minecraft.server.level.ServerPlayer;
import net.puffish.skillsmod.api.Category;
import net.puffish.skillsmod.api.SkillsAPI;


public final class SkillReset {
    public static final String MOD = "puffish_skills";

    private SkillReset() {
    }

    public static boolean reset(ServerPlayer player) {
        Category category = SkillsAPI.getCategory(Kiyamet.id("survivor")).orElse(null);
        if (category == null || category.getSpentPoints(player) <= 0) {
            return false;
        }
        category.resetSkills(player);
        return true;
    }
}
