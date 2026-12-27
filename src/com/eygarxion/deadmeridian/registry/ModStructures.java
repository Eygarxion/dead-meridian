package com.eygarxion.deadmeridian.registry;

import com.eygarxion.deadmeridian.DeadMeridian;
import com.eygarxion.deadmeridian.world.city.CityPieces;
import com.eygarxion.deadmeridian.world.city.CityPlacement;
import com.eygarxion.deadmeridian.world.city.CityStructure;
import com.eygarxion.deadmeridian.world.feature.StrayPlantCleanup;
import com.eygarxion.deadmeridian.world.structure.AfloatStructure;
import com.eygarxion.deadmeridian.world.structure.DistributedPlacement;
import com.eygarxion.deadmeridian.world.structure.FlatJigsawStructure;
import com.eygarxion.deadmeridian.world.structure.UniquePlacement;
import com.eygarxion.deadmeridian.world.town.TownPieces;
import com.eygarxion.deadmeridian.world.town.TownStructure;
import net.minecraft.core.registries.Registries;
import net.minecraft.world.level.levelgen.feature.Feature;
import net.minecraft.world.level.levelgen.feature.configurations.NoneFeatureConfiguration;
import net.minecraft.world.level.levelgen.structure.StructureType;
import net.minecraft.world.level.levelgen.structure.pieces.StructurePieceType;
import net.minecraft.world.level.levelgen.structure.placement.StructurePlacementType;
import net.neoforged.neoforge.registries.DeferredHolder;
import net.neoforged.neoforge.registries.DeferredRegister;

public final class ModStructures {
    public static final DeferredRegister<StructureType<?>> TYPES = DeferredRegister.create(Registries.STRUCTURE_TYPE, DeadMeridian.MOD_ID);

    public static final DeferredRegister<StructurePlacementType<?>> PLACEMENTS = DeferredRegister.create(Registries.STRUCTURE_PLACEMENT,
            DeadMeridian.MOD_ID);
    public static final DeferredRegister<Feature<?>> FEATURES = DeferredRegister.create(Registries.FEATURE, DeadMeridian.MOD_ID);
    public static final DeferredRegister<StructurePieceType> PIECES = DeferredRegister.create(Registries.STRUCTURE_PIECE, DeadMeridian.MOD_ID);

    public static final DeferredHolder<StructureType<?>, StructureType<FlatJigsawStructure>> FLAT_JIGSAW = TYPES.register("flat_jigsaw",
            () -> () -> FlatJigsawStructure.CODEC);
    public static final DeferredHolder<StructureType<?>, StructureType<AfloatStructure>> AFLOAT = TYPES.register("afloat",
            () -> () -> AfloatStructure.CODEC);
    public static final DeferredHolder<StructureType<?>, StructureType<CityStructure>> CITY = TYPES.register("city", () -> () -> CityStructure.CODEC);
    public static final DeferredHolder<StructureType<?>, StructureType<TownStructure>> TOWN = TYPES.register("town", () -> () -> TownStructure.CODEC);
    public static final DeferredHolder<StructurePlacementType<?>, StructurePlacementType<CityPlacement>> CITY_PLACEMENT = PLACEMENTS.register("city_grid",
            () -> () -> CityPlacement.CODEC);
    public static final DeferredHolder<StructurePlacementType<?>, StructurePlacementType<UniquePlacement>> UNIQUE_PLACEMENT = PLACEMENTS.register("unique",
            () -> () -> UniquePlacement.CODEC);
    public static final DeferredHolder<StructurePlacementType<?>, StructurePlacementType<DistributedPlacement>> DISTRIBUTED_PLACEMENT = PLACEMENTS.register("distributed",
            () -> () -> DistributedPlacement.CODEC);
    public static final DeferredHolder<StructurePieceType, StructurePieceType> CITY_STREET = PIECES.register("city_street",
            () -> (StructurePieceType.ContextlessType) CityPieces.Street::new);
    public static final DeferredHolder<StructurePieceType, StructurePieceType> CITY_SPAN = PIECES.register("city_span",
            () -> (StructurePieceType.ContextlessType) CityPieces.Span::new);
    public static final DeferredHolder<StructurePieceType, StructurePieceType> CITY_EDGE = PIECES.register("city_edge",
            () -> (StructurePieceType.ContextlessType) CityPieces.Edge::new);
    public static final DeferredHolder<StructurePieceType, StructurePieceType> CITY_LOT = PIECES.register("city_lot",
            () -> (StructurePieceType.StructureTemplateType) CityPieces.Lot::new);
    public static final DeferredHolder<StructurePieceType, StructurePieceType> TOWN_STREET = PIECES.register("town_street",
            () -> (StructurePieceType.ContextlessType) TownPieces.Street::new);
    public static final DeferredHolder<StructurePieceType, StructurePieceType> TOWN_EDGE = PIECES.register("town_edge",
            () -> (StructurePieceType.ContextlessType) TownPieces.Edge::new);
    public static final DeferredHolder<StructurePieceType, StructurePieceType> TOWN_LOT = PIECES.register("town_lot",
            () -> (StructurePieceType.StructureTemplateType) TownPieces.Lot::new);

    public static final DeferredHolder<Feature<?>, StrayPlantCleanup> STRAY_PLANT_CLEANUP = FEATURES.register("stray_plant_cleanup",
            () -> new StrayPlantCleanup(NoneFeatureConfiguration.CODEC));

    private ModStructures() {
    }
}
