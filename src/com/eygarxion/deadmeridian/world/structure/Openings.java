package com.eygarxion.deadmeridian.world.structure;

import net.minecraft.core.BlockPos;
import net.minecraft.core.Direction;
import net.minecraft.core.registries.BuiltInRegistries;
import net.minecraft.nbt.CompoundTag;
import net.minecraft.nbt.ListTag;
import net.minecraft.nbt.Tag;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.util.RandomSource;
import net.minecraft.world.level.WorldGenLevel;
import net.minecraft.world.level.block.Block;
import net.minecraft.world.level.block.Blocks;
import net.minecraft.world.level.block.JigsawBlock;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.level.levelgen.structure.BoundingBox;
import net.minecraft.world.level.levelgen.structure.PoolElementStructurePiece;
import net.minecraft.world.level.levelgen.structure.StructurePiece;
import net.minecraft.world.level.levelgen.structure.pieces.PiecesContainer;
import net.minecraft.world.level.levelgen.structure.templatesystem.StructureTemplate;
import net.minecraft.world.level.levelgen.structure.templatesystem.StructureTemplateManager;

import java.util.ArrayList;
import java.util.Collections;
import java.util.HashMap;
import java.util.List;
import java.util.Map;
import java.util.WeakHashMap;

public final class Openings {
    private static final String KEY = "seal";
    private static final Map<String, Integer> HALF_WIDTH = Map.of("deadmeridian:nuclear_main", 3, "deadmeridian:nuclear_corridor", 2,
            "deadmeridian:nuclear_door", 1, "deadmeridian:nuclear_gate", 2, "deadmeridian:nuclear_boss", 2);
    private static final Map<PiecesContainer, List<Gap>> CACHE = Collections.synchronizedMap(new WeakHashMap<>());

    private Openings() {
    }

    private record Gap(BlockPos pos, Direction side, int half, List<BlockState> column) {
    }

    public static void seal(WorldGenLevel level, BoundingBox chunkBox, PiecesContainer pieces) {
        List<Gap> gaps = CACHE.computeIfAbsent(pieces, container -> find(level.getLevel().getServer().getStructureManager(), container.pieces()));
        if (gaps.isEmpty()) {
            return;
        }
        BlockPos.MutableBlockPos pos = new BlockPos.MutableBlockPos();
        for (Gap gap : gaps) {
            for (int k = -gap.half(); k <= gap.half(); k++) {
                for (int dy = 0; dy < gap.column().size(); dy++) {
                    pos.set(gap.pos().getX() + gap.side().getStepX() * k, gap.pos().getY() + dy, gap.pos().getZ() + gap.side().getStepZ() * k);
                    if (chunkBox.isInside(pos)) {
                        level.setBlock(pos, gap.column().get(dy), Block.UPDATE_CLIENTS);
                    }
                }
            }
        }
    }

    private static List<Gap> find(StructureTemplateManager templates, List<StructurePiece> pieces) {
        Map<BlockPos, Direction> faces = new HashMap<>();
        List<StructureTemplate.StructureBlockInfo> sealable = new ArrayList<>();
        RandomSource random = RandomSource.create(0L);
        for (StructurePiece piece : pieces) {
            if (!(piece instanceof PoolElementStructurePiece pool)) {
                continue;
            }
            for (StructureTemplate.StructureBlockInfo info : pool.getElement()
                    .getShuffledJigsawBlocks(templates, pool.getPosition(), pool.getRotation(), random)) {
                Direction front = JigsawBlock.getFrontFacing(info.state());
                if (front.getAxis().isVertical()) {
                    continue;
                }
                faces.put(info.pos(), front);
                CompoundTag tag = info.nbt();
                if (tag != null && tag.contains(KEY, Tag.TAG_LIST) && HALF_WIDTH.containsKey(tag.getString("name"))) {
                    sealable.add(info);
                }
            }
        }
        List<Gap> gaps = new ArrayList<>();
        for (StructureTemplate.StructureBlockInfo info : sealable) {
            Direction front = JigsawBlock.getFrontFacing(info.state());
            if (faces.get(info.pos().relative(front)) == front.getOpposite()) {
                continue;
            }
            ListTag names = info.nbt().getList(KEY, Tag.TAG_STRING);
            List<BlockState> column = new ArrayList<>();
            for (int i = 0; i < names.size(); i++) {
                ResourceLocation id = ResourceLocation.tryParse(names.getString(i));
                column.add(id == null ? level() : BuiltInRegistries.BLOCK.get(id).defaultBlockState());
            }
            gaps.add(new Gap(info.pos(), front.getClockWise(), HALF_WIDTH.get(info.nbt().getString("name")), column));
        }
        return gaps;
    }

    private static BlockState level() {
        return Blocks.STONE.defaultBlockState();
    }
}
