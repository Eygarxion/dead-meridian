package com.eygarxion.deadmeridian.world.structure;

import com.eygarxion.deadmeridian.world.structure.layout.Layer;
import com.eygarxion.deadmeridian.world.structure.layout.Layout;
import com.mojang.datafixers.util.Pair;
import net.minecraft.core.BlockPos;
import net.minecraft.core.Holder;
import net.minecraft.core.HolderSet;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.world.level.ChunkPos;
import net.minecraft.world.level.chunk.ChunkGenerator;
import net.minecraft.world.level.levelgen.RandomState;
import net.minecraft.world.level.levelgen.structure.Structure;

import java.util.ArrayList;
import java.util.Comparator;
import java.util.IdentityHashMap;
import java.util.List;
import java.util.Map;

public final class StructureLocator {
    private static final int MAX_BLOCKS = 24000;
    private static final long BUDGET_NANOS = 15_000_000_000L;
    private static final int MAX_CONFIRMATIONS = 24;

    public record Split(List<Holder<Structure>> managed, List<Holder<Structure>> other) {
    }

    private record Hit(Layout.Site site, Holder<Structure> holder, double distance) {
    }

    private StructureLocator() {
    }

    public static Split split(HolderSet<Structure> wanted) {
        List<Holder<Structure>> managed = new ArrayList<>();
        List<Holder<Structure>> other = new ArrayList<>();
        for (Holder<Structure> holder : wanted) {
            if (holder.value() instanceof Distributed planned && planned.profile().isPresent() && !planned.forced()) {
                managed.add(holder);
            } else {
                other.add(holder);
            }
        }
        return new Split(managed, other);
    }

    public static Pair<BlockPos, Holder<Structure>> nearest(ServerLevel level, ChunkGenerator generator, List<Holder<Structure>> wanted,
            BlockPos origin) {
        RandomState random = level.getChunkSource().randomState();
        long seed = level.getSeed();
        Layout layout = Distribution.layout(level.registryAccess(), generator, random, seed);
        Map<Object, Holder<Structure>> holders = new IdentityHashMap<>();
        wanted.forEach(holder -> holders.put(holder.value(), holder));
        Layout.Site pinned = null;
        for (Layout.Site site : layout.guaranteed()) {
            if (holders.containsKey(site.entry().handle()) && (pinned == null
                    || Math.hypot(site.x() - origin.getX(), site.z() - origin.getZ()) < Math.hypot(pinned.x() - origin.getX(),
                            pinned.z() - origin.getZ()))) {
                pinned = site;
            }
        }
        if (pinned != null) {
            return Pair.of(new BlockPos(pinned.x(), 0, pinned.z()), holders.get(pinned.entry().handle()));
        }
        long deadline = System.nanoTime() + BUDGET_NANOS;
        List<Hit> hits = new ArrayList<>();
        int confirmations = 0;
        for (int i = 0; i < layout.layers().size(); i++) {
            Layer layer = layout.layers().get(i);
            if (layer.entries().stream().noneMatch(entry -> holders.containsKey(entry.handle()))) {
                continue;
            }
            int span = layer.spacing() * 16;
            int centerX = Math.floorDiv(origin.getX(), span);
            int centerZ = Math.floorDiv(origin.getZ(), span);
            int rings = Math.max(1, MAX_BLOCKS / span);
            double best = Double.MAX_VALUE;
            for (int ring = 0; ring <= rings && System.nanoTime() < deadline; ring++) {
                if ((ring - 1) * (double) span > best) {
                    break;
                }
                for (int dx = -ring; dx <= ring; dx++) {
                    for (int dz = -ring; dz <= ring; dz++) {
                        if (Math.max(Math.abs(dx), Math.abs(dz)) != ring) {
                            continue;
                        }
                        Layout.Site raw = layout.raw(i, centerX + dx, centerZ + dz);
                        if (raw == null || !holders.containsKey(raw.entry().handle())
                                || layout.verdict(i, centerX + dx, centerZ + dz) != Layout.Verdict.PLANNED) {
                            continue;
                        }
                        double distance = Math.hypot(raw.x() - origin.getX(), raw.z() - origin.getZ());
                        if (distance >= best || confirmations >= MAX_CONFIRMATIONS) {
                            continue;
                        }
                        confirmations++;
                        if (!real(level, generator, random, seed, raw, holders.get(raw.entry().handle()))) {
                            continue;
                        }
                        hits.add(new Hit(raw, holders.get(raw.entry().handle()), distance));
                        best = Math.min(best, distance);
                    }
                }
            }
        }
        hits.sort(Comparator.comparingDouble(Hit::distance));
        return hits.isEmpty() ? null : Pair.of(new BlockPos(hits.get(0).site().x(), 0, hits.get(0).site().z()), hits.get(0).holder());
    }

    private static boolean real(ServerLevel level, ChunkGenerator generator, RandomState random, long seed, Layout.Site site,
            Holder<Structure> holder) {
        Structure structure = holder.value();
        ChunkPos chunk = new ChunkPos(site.x() >> 4, site.z() >> 4);
        Structure.GenerationContext context = new Structure.GenerationContext(level.registryAccess(), generator, generator.getBiomeSource(), random,
                level.getServer().getStructureManager(), seed, chunk, level, structure.biomes()::contains);
        return structure.findValidGenerationPoint(context).isPresent();
    }
}
