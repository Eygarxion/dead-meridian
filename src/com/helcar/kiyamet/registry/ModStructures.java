package com.helcar.kiyamet.registry;

import com.helcar.kiyamet.Kiyamet;
import com.helcar.kiyamet.world.city.CityPieces;
import com.helcar.kiyamet.world.city.CityPlacement;
import com.helcar.kiyamet.world.city.CityStructure;
import com.helcar.kiyamet.world.feature.StrayPlantCleanup;
import com.helcar.kiyamet.world.structure.AfloatStructure;
import com.helcar.kiyamet.world.structure.DistributedPlacement;
import com.helcar.kiyamet.world.structure.FlatJigsawStructure;
import com.helcar.kiyamet.world.structure.UniquePlacement;
import net.minecraft.core.registries.Registries;
import net.minecraft.world.level.levelgen.feature.Feature;
import net.minecraft.world.level.levelgen.feature.configurations.NoneFeatureConfiguration;
import net.minecraft.world.level.levelgen.structure.StructureType;
import net.minecraft.world.level.levelgen.structure.pieces.StructurePieceType;
import net.minecraft.world.level.levelgen.structure.placement.StructurePlacementType;
import net.neoforged.neoforge.registries.DeferredHolder;
import net.neoforged.neoforge.registries.DeferredRegister;


public final class ModStructures {
    public static final DeferredRegister<StructureType<?>> TYPES = DeferredRegister.create(Registries.STRUCTURE_TYPE, Kiyamet.MOD_ID);

    public static final DeferredRegister<StructurePlacementType<?>> PLACEMENTS = DeferredRegister.create(Registries.STRUCTURE_PLACEMENT, Kiyamet.MOD_ID);
    public static final DeferredRegister<Feature<?>> FEATURES = DeferredRegister.create(Registries.FEATURE, Kiyamet.MOD_ID);
    public static final DeferredRegister<StructurePieceType> PIECES = DeferredRegister.create(Registries.STRUCTURE_PIECE, Kiyamet.MOD_ID);

    public static final DeferredHolder<StructureType<?>, StructureType<FlatJigsawStructure>> FLAT_JIGSAW = TYPES.register("flat_jigsaw", () -> () -> FlatJigsawStructure.CODEC);
    public static final DeferredHolder<StructureType<?>, StructureType<AfloatStructure>> AFLOAT = TYPES.register("afloat", () -> () -> AfloatStructure.CODEC);
    public static final DeferredHolder<StructureType<?>, StructureType<CityStructure>> CITY = TYPES.register("city", () -> () -> CityStructure.CODEC);
    public static final DeferredHolder<StructurePlacementType<?>, StructurePlacementType<CityPlacement>> CITY_PLACEMENT = PLACEMENTS.register("city_grid", () -> () -> CityPlacement.CODEC);
    public static final DeferredHolder<StructurePlacementType<?>, StructurePlacementType<UniquePlacement>> UNIQUE_PLACEMENT = PLACEMENTS.register("unique", () -> () -> UniquePlacement.CODEC);
    public static final DeferredHolder<StructurePlacementType<?>, StructurePlacementType<DistributedPlacement>> DISTRIBUTED_PLACEMENT = PLACEMENTS.register("distributed", () -> () -> DistributedPlacement.CODEC);
    public static final DeferredHolder<StructurePieceType, StructurePieceType> CITY_STREET = PIECES.register("city_street", () -> (StructurePieceType.ContextlessType) CityPieces.Street::new);
    public static final DeferredHolder<StructurePieceType, StructurePieceType> CITY_SPAN = PIECES.register("city_span", () -> (StructurePieceType.ContextlessType) CityPieces.Span::new);
    public static final DeferredHolder<StructurePieceType, StructurePieceType> CITY_EDGE = PIECES.register("city_edge", () -> (StructurePieceType.ContextlessType) CityPieces.Edge::new);
    public static final DeferredHolder<StructurePieceType, StructurePieceType> CITY_LOT = PIECES.register("city_lot", () -> (StructurePieceType.StructureTemplateType) CityPieces.Lot::new);

    public static final DeferredHolder<Feature<?>, StrayPlantCleanup> STRAY_PLANT_CLEANUP = FEATURES.register("stray_plant_cleanup", () -> new StrayPlantCleanup(NoneFeatureConfiguration.CODEC));

    private ModStructures() {
    }
}
