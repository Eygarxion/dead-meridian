package com.eygarxion.deadmeridian.client.feel;

import com.eygarxion.deadmeridian.Combat;
import com.eygarxion.deadmeridian.client.FinisherClient;
import com.eygarxion.deadmeridian.registry.ModEffects;
import net.minecraft.client.Minecraft;
import net.minecraft.client.player.LocalPlayer;
import net.minecraft.client.resources.sounds.SimpleSoundInstance;
import net.minecraft.client.resources.sounds.SoundInstance;
import net.minecraft.client.resources.sounds.TickableSoundInstance;
import net.minecraft.core.registries.BuiltInRegistries;
import net.minecraft.core.registries.Registries;
import net.minecraft.resources.ResourceKey;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.sounds.SoundSource;
import net.minecraft.tags.DamageTypeTags;
import net.minecraft.util.Mth;
import net.minecraft.util.RandomSource;
import net.minecraft.world.damagesource.DamageSource;
import net.minecraft.world.damagesource.DamageType;
import net.minecraft.world.damagesource.DamageTypes;
import net.minecraft.world.entity.Entity;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.entity.projectile.Projectile;
import net.minecraft.world.phys.AABB;
import net.minecraft.world.phys.Vec3;
import net.neoforged.api.distmarker.Dist;
import net.neoforged.bus.api.SubscribeEvent;
import net.neoforged.fml.common.EventBusSubscriber;
import net.neoforged.neoforge.client.event.ClientTickEvent;
import net.neoforged.neoforge.client.event.ViewportEvent;
import net.neoforged.neoforge.client.event.sound.PlaySoundEvent;

import java.util.ArrayList;
import java.util.HashMap;
import java.util.Iterator;
import java.util.List;
import java.util.Map;

@EventBusSubscriber(modid = Combat.MOD_ID, value = Dist.CLIENT)
public final class HurtFeel {
    static final List<Splat> SPLATS = new ArrayList<>();
    static final List<Marker> MARKERS = new ArrayList<>();
    private static final Map<Integer, Integer> WHIZZED = new HashMap<>();
    private static final List<Whiz> QUEUED = new ArrayList<>();
    private static final RandomSource RANDOM = RandomSource.create();
    private static final ResourceKey<DamageType> BLEED = key("deadmeridian", "bleeding");
    private static final ResourceKey<DamageType> INFECTION = key("deadmeridian", "infection");
    private static final ResourceKey<DamageType> RADIATION = key("deadmeridian", "radiation");

    private static LocalPlayer owner;
    private static DamageSource lastSource;
    private static DamageSource pending;
    private static int pendingTicks;
    private static float pendingHealth;
    private static float lastHealth = -1.0F;
    private static int ticks;

    private static float kickPitch;
    private static float kickYaw;
    private static float kickRoll;
    private static float prevKickPitch;
    private static float prevKickYaw;
    private static float prevKickRoll;
    private static float shake;
    private static float prevShake;

    static float flash;
    static float prevFlash;
    static float white;
    static float prevWhite;
    static float suppression;
    static float prevSuppression;
    static float danger;
    static float pulse;
    static float prevPulse;
    static float bleedPulse;
    static float prevBleedPulse;
    private static float ring;
    private static int beatTimer;
    private static int breathTimer;
    private static boolean breathIn = true;

    private HurtFeel() {
    }

    private static ResourceKey<DamageType> key(String namespace, String path) {
        return ResourceKey.create(Registries.DAMAGE_TYPE, ResourceLocation.fromNamespaceAndPath(namespace, path));
    }

    static float scale() {
        return FeelConfig.intensity();
    }

    static boolean watching(Minecraft mc) {
        return mc.player != null && mc.getCameraEntity() == mc.player && !mc.player.isSpectator() && scale() > 0.0F;
    }

    @SubscribeEvent
    public static void onTick(ClientTickEvent.Post event) {
        Minecraft mc = Minecraft.getInstance();
        LocalPlayer player = mc.player;
        if (player != owner) {
            reset();
            owner = player;
        }
        if (player == null || mc.isPaused()) {
            return;
        }
        ticks++;
        prevKickPitch = kickPitch;
        prevKickYaw = kickYaw;
        prevKickRoll = kickRoll;
        prevShake = shake;
        prevFlash = flash;
        prevWhite = white;
        prevSuppression = suppression;
        prevPulse = pulse;
        prevBleedPulse = bleedPulse;
        kickPitch *= 0.62F;
        kickYaw *= 0.62F;
        kickRoll *= 0.68F;
        shake *= 0.86F;
        flash = Math.max(0.0F, flash - 0.035F);
        white = Math.max(0.0F, white - 0.06F);
        suppression = Math.max(0.0F, suppression - 0.011F);
        pulse *= 0.82F;
        bleedPulse *= 0.9F;
        ring = Math.max(0.0F, ring - 0.006F);
        tickSplats();
        float health = player.getHealth();
        if (lastHealth < 0.0F) {
            lastHealth = health;
        }
        DamageSource source = player.getLastDamageSource();
        if (source != null && source != lastSource) {
            lastSource = source;
            if (bullet(source)) {
                QUEUED.clear();
            }
            pending = source;
            pendingTicks = 2;
            pendingHealth = lastHealth;
        }
        if (pending != null && --pendingTicks <= 0) {
            hit(player, pending, Math.max(0.0F, pendingHealth - health));
            pending = null;
        }
        lastHealth = health;
        if (!watching(mc) || !player.isAlive()) {
            danger = 0.0F;
            return;
        }
        if (FeelConfig.on(FeelConfig.NEAR_MISS)) {
            nearMisses(player);
            whiz(mc, player);
        }
        lowHealth(player, health);
        bleeding(player);
    }

    private static void reset() {
        SPLATS.clear();
        MARKERS.clear();
        WHIZZED.clear();
        QUEUED.clear();
        lastSource = null;
        pending = null;
        lastHealth = -1.0F;
        kickPitch = kickYaw = kickRoll = prevKickPitch = prevKickYaw = prevKickRoll = 0.0F;
        shake = prevShake = flash = prevFlash = white = prevWhite = 0.0F;
        suppression = prevSuppression = danger = pulse = prevPulse = bleedPulse = prevBleedPulse = ring = 0.0F;
    }

    private static void tickSplats() {
        Iterator<Splat> splats = SPLATS.iterator();
        while (splats.hasNext()) {
            if (--splats.next().life <= 0) {
                splats.remove();
            }
        }
        Iterator<Marker> markers = MARKERS.iterator();
        while (markers.hasNext()) {
            if (--markers.next().life <= 0) {
                markers.remove();
            }
        }
        WHIZZED.values().removeIf(tick -> ticks - tick > 60);
    }

    private static void hit(LocalPlayer player, DamageSource source, float amount) {
        if (!watching(Minecraft.getInstance())) {
            return;
        }
        float s = scale();
        float strength = Mth.clamp(amount / Math.max(6.0F, player.getMaxHealth() * 0.35F), 0.15F, 1.0F);
        if (internal(source)) {
            flash = Math.max(flash, 0.22F * s);
            return;
        }
        Vec3 from = origin(player, source);
        float rel = from == null ? 0.0F : relative(player, from, 1.0F);
        double rad = Math.toRadians(rel);
        boolean bullet = bullet(source);
        boolean explosion = source.is(DamageTypeTags.IS_EXPLOSION);
        boolean fall = source.is(DamageTypeTags.IS_FALL);
        boolean fire = source.is(DamageTypeTags.IS_FIRE);
        boolean melee = !bullet && !explosion && source.getDirectEntity() instanceof LivingEntity;
        boolean claws = melee && !(source.getDirectEntity() instanceof Player)
                && ((LivingEntity) source.getDirectEntity()).getMainHandItem().isEmpty();
        if (FeelConfig.on(FeelConfig.CAMERA)) {
            float k = strength * s;
            if (fall) {
                kickPitch += 9.0F * k;
                shake = Math.max(shake, 1.2F * k);
            } else if (from != null) {
                float power = bullet ? 1.25F : melee ? 1.0F : 0.8F;
                kickPitch += (float) (-Math.cos(rad) * 6.5F - 1.5F) * k * power;
                kickYaw += (float) (-Math.sin(rad) * 4.0F) * k * power;
                kickRoll += (float) (Math.sin(rad) * 9.0F) * k * power;
                shake = Math.max(shake, (bullet ? 1.4F : 0.8F) * k);
            } else {
                kickPitch -= 3.0F * k;
                shake = Math.max(shake, 0.8F * k);
            }
        }
        flash = Math.max(flash, (fire ? 0.3F : 0.45F + 0.45F * strength) * Math.min(1.0F, s));
        if (FeelConfig.on(FeelConfig.DIRECTION) && from != null && !fall) {
            MARKERS.add(new Marker(from, 45 + (int) (strength * 30)));
            if (MARKERS.size() > 6) {
                MARKERS.remove(0);
            }
        }
        if (FeelConfig.on(FeelConfig.BLOOD) && !fall && !fire && (bullet || melee || explosion || from != null)) {
            int count = bullet ? 1 + (strength > 0.5F ? 1 : 0) : melee ? 1 : explosion ? 2 : 1;
            for (int i = 0; i < count; i++) {
                splat(rad, strength, claws);
            }
            while (SPLATS.size() > 10) {
                SPLATS.remove(0);
            }
        }
        if (bullet) {
            play("feel.impact", 0.55F + 0.45F * strength, 0.9F + RANDOM.nextFloat() * 0.2F);
            suppression = Math.min(1.0F, suppression + 0.35F * strength * s);
        }
    }

    private static void splat(double rad, float strength, boolean claws) {
        float x = (float) (0.5 + Math.sin(rad) * 0.3 + (RANDOM.nextFloat() - 0.5F) * 0.3F);
        float y = (float) (0.5 - Math.cos(rad) * 0.15 + (RANDOM.nextFloat() - 0.5F) * 0.5F);
        float size = (0.55F + RANDOM.nextFloat() * 0.35F) * (0.7F + 0.6F * strength);
        float angle = claws ? -25.0F + RANDOM.nextFloat() * 50.0F : RANDOM.nextFloat() * 360.0F;
        int texture = claws ? RANDOM.nextInt(2) : RANDOM.nextInt(4);
        int life = 90 + RANDOM.nextInt(50);
        SPLATS.add(new Splat(Mth.clamp(x, 0.08F, 0.92F), Mth.clamp(y, 0.1F, 0.9F), size, angle, texture, claws, life));
    }

    private static boolean internal(DamageSource source) {
        return source.is(BLEED) || source.is(INFECTION) || source.is(RADIATION) || source.is(DamageTypes.STARVE)
                || source.is(DamageTypes.MAGIC) || source.is(DamageTypes.INDIRECT_MAGIC) || source.is(DamageTypes.WITHER)
                || source.is(DamageTypes.DROWN) || source.is(DamageTypes.FREEZE) || source.is(DamageTypes.IN_WALL)
                || source.is(DamageTypes.DRY_OUT) || source.is(DamageTypes.CRAMMING) || source.is(DamageTypes.GENERIC_KILL);
    }

    private static boolean bullet(DamageSource source) {
        if ("tacz".equals(source.typeHolder().unwrapKey().map(k -> k.location().getNamespace()).orElse(""))) {
            return true;
        }
        Entity direct = source.getDirectEntity();
        return direct != null && "tacz".equals(BuiltInRegistries.ENTITY_TYPE.getKey(direct.getType()).getNamespace());
    }

    private static Vec3 origin(LocalPlayer player, DamageSource source) {
        Entity cause = source.getEntity();
        if (cause != null && cause != player) {
            return cause.getEyePosition();
        }
        Vec3 pos = source.getSourcePosition();
        if (pos != null && pos.distanceToSqr(player.position()) > 0.04) {
            return pos;
        }
        return null;
    }

    static float relative(LocalPlayer player, Vec3 target, float partial) {
        Vec3 eye = player.getEyePosition(partial);
        double dx = target.x - eye.x;
        double dz = target.z - eye.z;
        float yaw = (float) Math.toDegrees(Math.atan2(-dx, dz));
        return Mth.wrapDegrees(yaw - player.getViewYRot(partial));
    }

    private static void nearMisses(LocalPlayer player) {
        Vec3 eye = player.getEyePosition();
        AABB body = player.getBoundingBox().inflate(0.35);
        for (Projectile projectile : player.level().getEntitiesOfClass(Projectile.class, player.getBoundingBox().inflate(48.0))) {
            if (projectile.getOwner() == player || WHIZZED.containsKey(projectile.getId())) {
                continue;
            }
            Vec3 start = new Vec3(projectile.xo, projectile.yo, projectile.zo);
            Vec3 end = projectile.position().add(projectile.getDeltaMovement());
            Vec3 path = end.subtract(start);
            double length = path.lengthSqr();
            if (length < 1.0 || start.distanceToSqr(eye) < 2.25) {
                continue;
            }
            double t = Mth.clamp(eye.subtract(start).dot(path) / length, 0.0, 1.0);
            if (t <= 0.0 || t >= 1.0) {
                continue;
            }
            Vec3 closest = start.add(path.scale(t));
            double distance = closest.distanceTo(eye);
            if (distance > 3.2) {
                continue;
            }
            WHIZZED.put(projectile.getId(), ticks);
            if (body.contains(start) || body.clip(start, end).isPresent()) {
                continue;
            }
            QUEUED.add(new Whiz(closest, (float) (1.0 - distance / 3.2), ticks + 2));
        }
    }

    private static void whiz(Minecraft mc, LocalPlayer player) {
        Iterator<Whiz> queued = QUEUED.iterator();
        while (queued.hasNext()) {
            Whiz whiz = queued.next();
            if (whiz.due > ticks) {
                continue;
            }
            queued.remove();
            float s = scale();
            mc.getSoundManager().play(new SimpleSoundInstance(id("feel.whiz"), SoundSource.HOSTILE,
                    Math.min(1.0F, (0.45F + 0.55F * whiz.near) * Math.max(0.5F, s)), 0.92F + RANDOM.nextFloat() * 0.16F, RANDOM, false, 0,
                    SoundInstance.Attenuation.LINEAR, whiz.at.x, whiz.at.y, whiz.at.z, false));
            suppression = Math.min(1.0F, suppression + (0.12F + 0.22F * whiz.near) * s);
            if (FeelConfig.on(FeelConfig.CAMERA)) {
                shake = Math.max(shake, (0.35F + 0.6F * whiz.near) * s);
                float side = relative(player, whiz.at, 1.0F) > 0 ? 1.0F : -1.0F;
                kickRoll += side * 1.6F * whiz.near * s;
            }
        }
    }

    private static void lowHealth(LocalPlayer player, float health) {
        float at = FeelConfig.lowHealthAt();
        float share = health / Math.max(1.0F, player.getMaxHealth());
        float target = FeelConfig.on(FeelConfig.LOW_HEALTH) && !player.isCreative() ? Mth.clamp((at - share) / at, 0.0F, 1.0F) : 0.0F;
        danger += (target - danger) * 0.1F;
        float tension = Math.max(danger, suppression * 0.55F);
        if (tension < 0.04F) {
            beatTimer = 0;
            breathTimer = 0;
            return;
        }
        if (--beatTimer <= 0) {
            beatTimer = Math.round(Mth.lerp(tension, 24.0F, 9.0F));
            pulse = 1.0F;
            play("feel.heartbeat", Math.min(1.0F, (0.25F + 0.6F * tension) * Math.max(0.6F, scale())), 1.0F + tension * 0.08F);
        }
        if (FeelConfig.on(FeelConfig.BREATHING) && danger > 0.3F && --breathTimer <= 0) {
            breathTimer = Math.round(Mth.lerp(danger, 46.0F, 28.0F));
            play(breathIn ? "feel.breath_in" : "feel.breath_out", (0.2F + 0.35F * danger) * Math.max(0.6F, scale()),
                    0.95F + RANDOM.nextFloat() * 0.1F);
            breathIn = !breathIn;
        }
    }

    private static void bleeding(LocalPlayer player) {
        if (FeelConfig.on(FeelConfig.BLEEDING) && player.hasEffect(ModEffects.BLEEDING) && ticks % 30 == 0) {
            bleedPulse = 1.0F;
        }
    }

    public static void explosion(double x, double y, double z, float power) {
        Minecraft mc = Minecraft.getInstance();
        LocalPlayer player = mc.player;
        if (player == null || !watching(mc) || !FeelConfig.on(FeelConfig.EXPLOSIONS)) {
            return;
        }
        double distance = player.getEyePosition().distanceTo(new Vec3(x, y, z));
        double reach = 6.0 + power * 5.0;
        if (distance > reach) {
            return;
        }
        float k = (float) Math.pow(1.0 - distance / reach, 1.2) * scale();
        if (FeelConfig.on(FeelConfig.CAMERA)) {
            shake = Math.max(shake, 4.0F * k);
            kickPitch -= 4.0F * k;
        }
        white = Math.max(white, Math.min(0.85F, 0.9F * k));
        suppression = Math.min(1.0F, suppression + 0.6F * k);
        if (k > 0.25F) {
            float before = ring;
            ring = Math.min(1.0F, Math.max(ring, 0.35F + 0.65F * k));
            if (ring - before > 0.15F) {
                play("feel.ringing", Math.min(1.0F, 0.25F + 0.6F * k), 1.0F);
            }
        }
    }

    static ResourceLocation id(String path) {
        return ResourceLocation.fromNamespaceAndPath(Combat.MOD_ID, path);
    }

    private static void play(String sound, float volume, float pitch) {
        Minecraft.getInstance().getSoundManager().play(new SimpleSoundInstance(id(sound), SoundSource.PLAYERS, volume, pitch,
                RANDOM, false, 0, SoundInstance.Attenuation.NONE, 0.0, 0.0, 0.0, true));
    }

    static float muffle() {
        return Mth.clamp(ring * 1.3F, 0.0F, 1.0F);
    }

    @SubscribeEvent
    public static void onSound(PlaySoundEvent event) {
        SoundInstance sound = event.getSound();
        float m = muffle();
        if (sound == null || m <= 0.02F || sound instanceof TickableSoundInstance
                || sound.getSource() == SoundSource.MUSIC || sound.getSource() == SoundSource.MASTER
                || Combat.MOD_ID.equals(sound.getLocation().getNamespace()) && sound.getLocation().getPath().startsWith("feel.")) {
            return;
        }
        event.setSound(new MuffledSound(sound, 1.0F - 0.78F * m, 1.0F - 0.1F * m));
    }

    @SubscribeEvent
    public static void onCamera(ViewportEvent.ComputeCameraAngles event) {
        Minecraft mc = Minecraft.getInstance();
        if (!watching(mc) || FinisherClient.active() || !FeelConfig.on(FeelConfig.CAMERA)) {
            return;
        }
        float partial = (float) event.getPartialTick();
        float time = ticks + partial;
        float amp = Mth.lerp(partial, prevShake, shake);
        float sway = danger * scale();
        float pitch = Mth.lerp(partial, prevKickPitch, kickPitch)
                + amp * (Mth.sin(time * 1.9F) * 0.6F + Mth.sin(time * 3.7F) * 0.4F)
                + Mth.sin(time * 0.045F) * 0.55F * sway;
        float yaw = Mth.lerp(partial, prevKickYaw, kickYaw)
                + amp * (Mth.sin(time * 2.3F + 1.3F) * 0.6F + Mth.sin(time * 4.1F) * 0.4F)
                + Mth.sin(time * 0.031F + 2.0F) * 0.45F * sway;
        float roll = Mth.lerp(partial, prevKickRoll, kickRoll)
                + amp * Mth.sin(time * 2.9F + 0.7F) * 0.5F
                + Mth.sin(time * 0.038F) * 2.4F * sway;
        event.setPitch(event.getPitch() + pitch);
        event.setYaw(event.getYaw() + yaw);
        event.setRoll(event.getRoll() + roll);
    }

    @SubscribeEvent
    public static void onFov(ViewportEvent.ComputeFov event) {
        Minecraft mc = Minecraft.getInstance();
        if (!watching(mc) || FinisherClient.active() || !event.usedConfiguredFov()) {
            return;
        }
        float partial = (float) event.getPartialTick();
        float beat = Mth.lerp(partial, prevPulse, pulse) * Math.max(danger, suppression * 0.5F);
        float tunnel = Mth.lerp(partial, prevSuppression, suppression) * 0.06F + danger * 0.05F;
        event.setFOV(event.getFOV() * (1.0F - (tunnel + beat * 0.025F) * Math.min(1.0F, scale())));
    }

    private record Whiz(Vec3 at, float near, int due) {
    }

    static final class Splat {
        final float x;
        final float y;
        final float size;
        final float angle;
        final int texture;
        final boolean scratch;
        final int total;
        int life;

        Splat(float x, float y, float size, float angle, int texture, boolean scratch, int life) {
            this.x = x;
            this.y = y;
            this.size = size;
            this.angle = angle;
            this.texture = texture;
            this.scratch = scratch;
            this.total = life;
            this.life = life;
        }
    }

    static final class Marker {
        final Vec3 from;
        final int total;
        int life;

        Marker(Vec3 from, int life) {
            this.from = from;
            this.total = life;
            this.life = life;
        }
    }
}
