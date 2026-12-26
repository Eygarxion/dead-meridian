package com.eygarxion.deadmeridian.compat;

import com.eygarxion.deadmeridian.DeadMeridian;
import com.mojang.logging.LogUtils;
import net.neoforged.fml.ModList;
import net.neoforged.fml.loading.FMLPaths;
import org.slf4j.Logger;

import java.io.IOException;
import java.nio.file.Files;
import java.nio.file.Path;
import java.nio.file.StandardCopyOption;
import java.util.List;
import java.util.stream.Stream;

public final class QuestBook {
    private static final Logger LOGGER = LogUtils.getLogger();
    private static final String SOURCE = "deadmeridian_quests";
    private static final String MARKER = ".deadmeridian";

    private QuestBook() {
    }

    public static void install() {
        Path target = FMLPaths.CONFIGDIR.get().resolve("ftbquests").resolve("quests");
        try {
            if (hasChapters(target.resolve("chapters"))) {
                return;
            }
            String variant = ModList.get().isLoaded("tacz") ? "tacz" : "plain";
            Path source = ModList.get().getModFileById(DeadMeridian.MOD_ID).getFile().findResource(SOURCE, variant);
            if (!Files.isDirectory(source)) {
                LOGGER.warn("Dead Meridian quest book is missing from the mod file");
                return;
            }
            List<Path> files;
            try (Stream<Path> walk = Files.walk(source)) {
                files = walk.filter(Files::isRegularFile).toList();
            }
            for (Path file : files) {
                Path destination = target.resolve(source.relativize(file).toString());
                Files.createDirectories(destination.getParent());
                Files.copy(file, destination, StandardCopyOption.REPLACE_EXISTING);
            }
            Files.writeString(target.resolve(MARKER),
                    ModList.get().getModContainerById(DeadMeridian.MOD_ID).map(mod -> mod.getModInfo().getVersion().toString())
                            .orElse("") + " " + variant);
            LOGGER.info("Installed the Dead Meridian quest book ({} files, {}) into {}", files.size(), variant, target);
        } catch (IOException | RuntimeException e) {
            LOGGER.warn("Could not install the Dead Meridian quest book into {}", target, e);
        }
    }

    private static boolean hasChapters(Path chapters) throws IOException {
        if (!Files.isDirectory(chapters)) {
            return false;
        }
        try (Stream<Path> files = Files.list(chapters)) {
            return files.anyMatch(file -> file.getFileName().toString().endsWith(".snbt"));
        }
    }
}
