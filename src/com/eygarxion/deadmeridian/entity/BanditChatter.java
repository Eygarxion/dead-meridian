package com.eygarxion.deadmeridian.entity;

import com.eygarxion.deadmeridian.network.BanditSpeech;
import com.google.gson.JsonArray;
import com.google.gson.JsonElement;
import com.google.gson.JsonObject;
import com.google.gson.JsonParser;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.util.RandomSource;
import net.neoforged.neoforge.event.server.ServerStoppedEvent;
import net.neoforged.neoforge.network.PacketDistributor;

import java.io.IOException;
import java.io.InputStream;
import java.io.InputStreamReader;
import java.nio.charset.StandardCharsets;
import java.util.ArrayDeque;
import java.util.ArrayList;
import java.util.Collections;
import java.util.Deque;
import java.util.EnumMap;
import java.util.HashMap;
import java.util.List;
import java.util.Map;
import java.util.UUID;

public final class BanditChatter {
    public enum Event {
        CONTACT("contact", 2.0F, 300),
        SPOT("spot", 0.7F, 400),
        ALLY_DOWN("ally_down", 2.0F, 160),
        RELOAD("reload", 1.6F, 500),
        LOST("lost", 1.2F, 600),
        ZOMBIES("zombies", 2.0F, 900),
        RETREAT("retreat", 2.0F, 1200),
        VICTORY("victory", 1.2F, 600);

        final String key;
        final float volume;
        final int cooldown;

        Event(String key, float volume, int cooldown) {
            this.key = key;
            this.volume = volume;
            this.cooldown = cooldown;
        }
    }

    public static final int VOICES = 6;
    private static final double TALK_RANGE = 12.0;
    private static final double COMBAT_RANGE = 28.0;
    private static final int GAP = 6;
    private static final float TALK_VOLUME = 1.0F;

    private static final Map<String, Profile> PROFILES = new HashMap<>();
    private static final Map<UUID, Squad> SQUADS = new HashMap<>();

    private static final class Profile {
        final Map<String, Integer> duration = new HashMap<>();
        final Map<String, List<List<Line>>> combat = new HashMap<>();
        final List<List<Line>> talk = new ArrayList<>();
        final List<String> mumble = new ArrayList<>();

        Profile(String name) {
            try (InputStream in = BanditChatter.class.getResourceAsStream("/data/deadmeridian/" + name + "/dialogue.json")) {
                JsonObject root = JsonParser.parseReader(new InputStreamReader(in, StandardCharsets.UTF_8)).getAsJsonObject();
                root.getAsJsonObject("duration").entrySet().forEach(e -> duration.put(e.getKey(), e.getValue().getAsInt()));
                root.getAsJsonObject("combat").entrySet().forEach(e -> combat.put(e.getKey(), scenes(e.getValue().getAsJsonArray())));
                talk.addAll(scenes(root.getAsJsonArray("talk")));
                root.getAsJsonArray("mumble").forEach(e -> mumble.add(e.getAsString()));
            } catch (IOException e) {
                throw new IllegalStateException("Missing " + name + " dialogue", e);
            }
        }
    }

    private static Profile profile(Bandit bandit) {
        return PROFILES.computeIfAbsent(bandit.profile(), Profile::new);
    }

    private record Line(int role, String key) {
    }

    private record Queued(Bandit speaker, Bandit listener, String key, float volume) {
    }

    private static final class Squad {
        final Deque<Queued> queue = new ArrayDeque<>();
        final Map<Event, Long> cooldowns = new EnumMap<>(Event.class);
        long busyUntil;
        long nextIdle;
        long combatUntil;
        long lastTick = -1;
        Bandit talking;
        int peak;
    }

    private BanditChatter() {
    }

    private static List<List<Line>> scenes(JsonArray array) {
        List<List<Line>> scenes = new ArrayList<>();
        for (JsonElement scene : array) {
            List<Line> lines = new ArrayList<>();
            for (JsonElement line : scene.getAsJsonArray()) {
                JsonArray pair = line.getAsJsonArray();
                lines.add(new Line(pair.get(0).getAsInt(), pair.get(1).getAsString()));
            }
            scenes.add(lines);
        }
        return scenes;
    }

    private static int roles(List<Line> scene) {
        return scene.stream().mapToInt(Line::role).max().orElse(0) + 1;
    }

    public static void forget(ServerStoppedEvent event) {
        SQUADS.clear();
    }

    private static Squad squad(Bandit bandit) {
        return SQUADS.computeIfAbsent(bandit.squadId(), id -> new Squad());
    }

    public static void tick(Bandit bandit) {
        if (!(bandit.level() instanceof ServerLevel level)) {
            return;
        }
        Squad squad = squad(bandit);
        long now = level.getGameTime();
        if (squad.lastTick == now) {
            return;
        }
        squad.lastTick = now;
        if (now < squad.busyUntil) {
            return;
        }
        if (squad.talking != null) {
            squad.talking.setTalking(false);
            squad.talking = null;
        }
        Queued next = squad.queue.poll();
        while (next != null && !next.speaker.isAlive()) {
            next = squad.queue.poll();
        }
        if (next != null) {
            say(squad, next, now);
            return;
        }
        if (now < squad.nextIdle || now < squad.combatUntil || bandit.captive() != null) {
            return;
        }
        RandomSource random = bandit.getRandom();
        squad.nextIdle = bandit.chief().campfire() != null ? now + 260 + random.nextInt(400) : now + 600 + random.nextInt(900);
        List<Bandit> group = idleGroup(bandit);
        shuffle(group, random);
        if (group.size() >= 2 && random.nextFloat() < 0.75F) {
            Profile profile = profile(bandit);
            List<List<Line>> fits = profile.talk.stream().filter(s -> roles(s) <= group.size()).toList();
            play(squad, fits.get(random.nextInt(fits.size())), group, TALK_VOLUME);
        } else if (!group.isEmpty()) {
            Bandit speaker = group.get(random.nextInt(group.size()));
            List<String> mumble = profile(bandit).mumble;
            squad.queue.add(new Queued(speaker, null, mumble.get(random.nextInt(mumble.size())), 0.8F));
        }
    }

    private static List<Bandit> idleGroup(Bandit bandit) {
        List<Bandit> group = new ArrayList<>();
        if (calm(bandit)) {
            group.add(bandit);
        }
        bandit.squadmates(TALK_RANGE).stream().filter(BanditChatter::calm).forEach(group::add);
        return group;
    }

    private static boolean calm(Bandit bandit) {
        return bandit.getTarget() == null && bandit.hurtTime == 0;
    }

    public static void event(Bandit source, Event event) {
        if (!(source.level() instanceof ServerLevel level)) {
            return;
        }
        Squad squad = squad(source);
        long now = level.getGameTime();
        if (event != Event.ALLY_DOWN && event != Event.RETREAT && now < squad.cooldowns.getOrDefault(event, 0L)) {
            return;
        }
        if (event == Event.SPOT && now < squad.combatUntil) {
            return;
        }
        List<List<Line>> scenes = profile(source).combat.get(event.key);
        if (scenes == null) {
            return;
        }
        List<Bandit> group = new ArrayList<>();
        group.add(source);
        List<Bandit> mates = new ArrayList<>(source.squadmates(COMBAT_RANGE));
        shuffle(mates, source.getRandom());
        group.addAll(mates);
        squad.peak = Math.max(squad.peak, group.size());
        List<List<Line>> fits = scenes.stream().filter(s -> roles(s) <= group.size()).toList();
        if (fits.isEmpty()) {
            return;
        }
        squad.cooldowns.put(event, now + event.cooldown);
        if (event != Event.VICTORY && event != Event.LOST) {
            squad.combatUntil = now + 600;
        }
        squad.queue.clear();
        if (squad.talking != null) {
            squad.talking.setTalking(false);
            squad.talking = null;
        }
        squad.busyUntil = Math.min(squad.busyUntil, now);
        play(squad, fits.get(source.getRandom().nextInt(fits.size())), group, event.volume);
    }

    public static void died(Bandit bandit) {
        List<Bandit> mates = bandit.squadmates(COMBAT_RANGE);
        if (mates.isEmpty()) {
            return;
        }
        Squad squad = squad(bandit);
        squad.peak = Math.max(squad.peak, mates.size() + 1);
        Bandit witness = mates.get(bandit.getRandom().nextInt(mates.size()));
        boolean collapsing = mates.size() >= 2 && mates.size() * 2 <= squad.peak && bandit.getTarget() != null;
        event(witness, collapsing ? Event.RETREAT : Event.ALLY_DOWN);
    }

    private static void play(Squad squad, List<Line> scene, List<Bandit> group, float volume) {
        List<Bandit> cast = group.subList(0, roles(scene));
        Bandit previous = null;
        for (Line line : scene) {
            Bandit speaker = cast.get(line.role);
            squad.queue.add(new Queued(speaker, previous != null && previous != speaker ? previous : null, line.key, volume));
            previous = speaker;
        }
    }

    private static void say(Squad squad, Queued line, long now) {
        Bandit speaker = line.speaker;
        speaker.speak(line.key, line.volume);
        if (line.listener != null && speaker.getTarget() == null) {
            speaker.getLookControl().setLookAt(line.listener, 30.0F, 30.0F);
            line.listener.getLookControl().setLookAt(speaker, 30.0F, 30.0F);
        }
        if (speaker.getTarget() == null && !speaker.sitting()) {
            speaker.setTalking(true);
            squad.talking = speaker;
        }
        squad.busyUntil = now + profile(speaker).duration.getOrDefault(line.key, 40) + GAP;
    }

    public static void send(Bandit bandit, String key, float volume) {
        if (bandit.level() instanceof ServerLevel) {
            PacketDistributor.sendToPlayersTrackingEntity(bandit, new BanditSpeech(bandit.getId(), (byte) bandit.voice(), key, volume));
        }
    }

    public static int pick(int taken, int voices, RandomSource random) {
        List<Integer> free = new ArrayList<>();
        for (int i = 0; i < voices; i++) {
            if ((taken & (1 << i)) == 0) {
                free.add(i);
            }
        }
        return free.isEmpty() ? random.nextInt(voices) : free.get(random.nextInt(free.size()));
    }

    private static void shuffle(List<Bandit> list, RandomSource random) {
        for (int i = list.size() - 1; i > 0; i--) {
            Collections.swap(list, i, random.nextInt(i + 1));
        }
    }
}
