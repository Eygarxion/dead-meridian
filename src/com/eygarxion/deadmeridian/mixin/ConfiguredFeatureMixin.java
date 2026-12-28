package com.eygarxion.deadmeridian.mixin;

import com.eygarxion.deadmeridian.world.structure.Clearings;
import com.eygarxion.deadmeridian.world.structure.DecorationStep;
import net.minecraft.core.BlockPos;
import net.minecraft.util.RandomSource;
import net.minecraft.world.level.Level;
import net.minecraft.world.level.WorldGenLevel;
import net.minecraft.world.level.chunk.ChunkGenerator;
import net.minecraft.world.level.levelgen.feature.AbstractHugeMushroomFeature;
import net.minecraft.world.level.levelgen.feature.BambooFeature;
import net.minecraft.world.level.levelgen.feature.BlockBlobFeature;
import net.minecraft.world.level.levelgen.feature.ConfiguredFeature;
import net.minecraft.world.level.levelgen.feature.Feature;
import net.minecraft.world.level.levelgen.feature.GeodeFeature;
import net.minecraft.world.level.levelgen.feature.IceSpikeFeature;
import net.minecraft.world.level.levelgen.feature.IcebergFeature;
import net.minecraft.world.level.levelgen.feature.LakeFeature;
import net.minecraft.world.level.levelgen.feature.MonsterRoomFeature;
import net.minecraft.world.level.levelgen.feature.OreFeature;
import net.minecraft.world.level.levelgen.feature.RootSystemFeature;
import net.minecraft.world.level.levelgen.feature.SpringFeature;
import net.minecraft.world.level.levelgen.feature.TreeFeature;
import net.minecraft.world.level.levelgen.feature.VegetationPatchFeature;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Inject;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfoReturnable;

@Mixin(ConfiguredFeature.class)
public abstract class ConfiguredFeatureMixin {
    @Inject(method = "place", at = @At("HEAD"), cancellable = true)
    private void deadmeridian$keepClear(WorldGenLevel level, ChunkGenerator generator, RandomSource random, BlockPos origin,
            CallbackInfoReturnable<Boolean> callback) {
        Feature<?> feature = ((ConfiguredFeature<?, ?>) (Object) this).feature();
        boolean bulky = feature instanceof TreeFeature || feature instanceof AbstractHugeMushroomFeature || feature instanceof BambooFeature
                || feature instanceof BlockBlobFeature || feature instanceof LakeFeature || feature instanceof RootSystemFeature
                || feature instanceof IcebergFeature || feature instanceof IceSpikeFeature;
        boolean buried = feature instanceof OreFeature || feature instanceof VegetationPatchFeature || feature instanceof GeodeFeature
                || feature instanceof MonsterRoomFeature || feature instanceof SpringFeature;
        if (!bulky && !buried || level.getLevel().dimension() != Level.OVERWORLD) {
            return;
        }
        if (bulky && Clearings.covers(origin) || Clearings.built(level, origin, buried)
                || (bulky || feature instanceof GeodeFeature)
                        && (DecorationStep.beforeStructures(random) ? Clearings.doomed(level, origin) : Clearings.cut(level, origin))) {
            callback.setReturnValue(false);
        }
    }
}
