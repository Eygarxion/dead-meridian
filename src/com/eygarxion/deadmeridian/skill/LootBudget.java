package com.eygarxion.deadmeridian.skill;

import com.eygarxion.deadmeridian.world.structure.FlatJigsawStructure;
import com.eygarxion.deadmeridian.world.structure.layout.Profile;
import net.minecraft.core.BlockPos;
import net.minecraft.core.HolderLookup;
import net.minecraft.core.registries.Registries;
import net.minecraft.nbt.CompoundTag;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.world.level.levelgen.structure.StructureStart;
import net.minecraft.world.level.saveddata.SavedData;
import net.minecraft.world.level.storage.loot.LootContext;
import net.minecraft.world.level.storage.loot.parameters.LootContextParams;
import net.minecraft.world.phys.Vec3;

public final class LootBudget extends SavedData {
    private static final String NAME = "deadmeridian_loot_budget";
    private final CompoundTag spent = new CompoundTag();

    public final class Ledger {
        private final String key;
        private final double budget;

        private Ledger(String key, double budget) {
            this.key = key;
            this.budget = budget;
        }

        public boolean spent() {
            return spent.getDouble(key) >= budget;
        }

        public void spend(String category, int count) {
            double value = category == null ? 0.5 : ScarceLoot.multiplier(LootConfig.VALUES.get(), category);
            spent.putDouble(key, spent.getDouble(key) + value * count);
            setDirty();
        }
    }

    public static Ledger ledger(LootContext context) {
        Vec3 origin = context.getParamOrNull(LootContextParams.ORIGIN);
        ServerLevel level = context.getLevel();
        if (origin == null) {
            return null;
        }
        StructureStart start = level.structureManager().getStructureWithPieceAt(BlockPos.containing(origin),
                holder -> holder.value() instanceof FlatJigsawStructure flat && flat.lootBudget() > 0);
        if (!start.isValid() || !(start.getStructure() instanceof FlatJigsawStructure flat)) {
            return null;
        }
        int tier = flat.profile().map(Profile::radiation).orElse(0);
        double budget = flat.lootBudget() * (1 + LootConfig.RADIATION_BONUS.get() * tier);
        String key = level.registryAccess().registryOrThrow(Registries.STRUCTURE).getKey(flat) + "@" + start.getChunkPos().toLong();
        LootBudget budgets = level.getDataStorage().computeIfAbsent(new SavedData.Factory<>(LootBudget::new, LootBudget::load, null), NAME);
        return budgets.new Ledger(key, budget);
    }

    public static int crate(LootContext context) {
        Vec3 origin = context.getParamOrNull(LootContextParams.ORIGIN);
        if (origin == null) {
            return 0;
        }
        ServerLevel level = context.getLevel();
        StructureStart start = level.structureManager().getStructureWithPieceAt(BlockPos.containing(origin),
                holder -> holder.value() instanceof FlatJigsawStructure);
        if (!start.isValid()) {
            return 0;
        }
        LootBudget budgets = level.getDataStorage().computeIfAbsent(new SavedData.Factory<>(LootBudget::new, LootBudget::load, null), NAME);
        String key = level.registryAccess().registryOrThrow(Registries.STRUCTURE).getKey(start.getStructure()) + "@" + start.getChunkPos()
                .toLong() + "#crates";
        int count = budgets.spent.getInt(key) + 1;
        budgets.spent.putInt(key, count);
        budgets.setDirty();
        return count;
    }

    private static LootBudget load(CompoundTag tag, HolderLookup.Provider registries) {
        LootBudget loaded = new LootBudget();
        loaded.spent.merge(tag.getCompound("spent"));
        return loaded;
    }

    @Override
    public CompoundTag save(CompoundTag tag, HolderLookup.Provider registries) {
        tag.put("spent", spent);
        return tag;
    }
}
