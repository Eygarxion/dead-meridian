package com.eygarxion.deadmeridian.mixin;

import com.eygarxion.deadmeridian.registry.ModTags;
import com.eygarxion.deadmeridian.world.city.CityPlans;
import com.eygarxion.deadmeridian.world.structure.StructureLocator;
import com.mojang.datafixers.util.Pair;
import net.minecraft.core.BlockPos;
import net.minecraft.core.Holder;
import net.minecraft.core.HolderSet;
import net.minecraft.core.RegistryAccess;
import net.minecraft.core.SectionPos;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.world.level.ChunkPos;
import net.minecraft.world.level.StructureManager;
import net.minecraft.world.level.chunk.ChunkAccess;
import net.minecraft.world.level.chunk.ChunkGenerator;
import net.minecraft.world.level.levelgen.RandomState;
import net.minecraft.world.level.levelgen.structure.Structure;
import net.minecraft.world.level.levelgen.structure.StructureSet;
import net.minecraft.world.level.levelgen.structure.templatesystem.StructureTemplateManager;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Inject;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfoReturnable;
import java.util.Set;


@Mixin(ChunkGenerator.class)
public abstract class ChunkGeneratorMixin {
    private static final Set<String> TERRAIN_MODS = Set.of("terralith", "tectonic");

    private static boolean foreign(StructureSet.StructureSelectionEntry entry) {
        return entry.structure().unwrapKey().map(key -> TERRAIN_MODS.contains(key.location().getNamespace())).orElse(false);
    }

    @Inject(method = "tryGenerateStructure", at = @At("HEAD"), cancellable = true)
    private void deadmeridian$yieldToCities(StructureSet.StructureSelectionEntry entry, StructureManager structures, RegistryAccess registries, RandomState random,
                                       StructureTemplateManager templates, long seed, ChunkAccess chunk, ChunkPos pos, SectionPos section,
                                       CallbackInfoReturnable<Boolean> callback) {
        if (entry.structure().is(ModTags.DISABLED_STRUCTURES) || foreign(entry) || CityPlans.shadows(entry.structure(), (ChunkGenerator) (Object) this, registries, random, seed, chunk, pos)) {
            callback.setReturnValue(false);
        }
    }

    @Inject(method = "findNearestMapStructure", at = @At("HEAD"), cancellable = true)
    private void deadmeridian$locatePlanned(ServerLevel level, HolderSet<Structure> wanted, BlockPos origin, int radius, boolean skipKnown,
                                       CallbackInfoReturnable<Pair<BlockPos, Holder<Structure>>> callback) {
        StructureLocator.Split split = StructureLocator.split(wanted);
        if (split.managed().isEmpty()) {
            return;
        }
        ChunkGenerator self = (ChunkGenerator) (Object) this;
        Pair<BlockPos, Holder<Structure>> found = StructureLocator.nearest(level, self, split.managed(), origin);
        if (!split.other().isEmpty()) {
            Pair<BlockPos, Holder<Structure>> vanilla = self.findNearestMapStructure(level, HolderSet.direct(split.other()), origin, radius, skipKnown);
            if (vanilla != null && (found == null || vanilla.getFirst().distSqr(origin) < found.getFirst().distSqr(origin))) {
                found = vanilla;
            }
        }
        callback.setReturnValue(found);
    }
}
