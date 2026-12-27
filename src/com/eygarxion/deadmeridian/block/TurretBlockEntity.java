package com.eygarxion.deadmeridian.block;

import com.eygarxion.deadmeridian.network.TurretTracer;
import com.eygarxion.deadmeridian.registry.ModBlockEntities;
import com.eygarxion.deadmeridian.registry.ModItems;
import com.eygarxion.deadmeridian.registry.ModSounds;
import com.eygarxion.deadmeridian.world.Noise;
import com.eygarxion.deadmeridian.world.NoiseKind;
import com.tacz.guns.api.item.IAmmo;
import net.minecraft.core.BlockPos;
import net.minecraft.core.HolderLookup;
import net.minecraft.core.particles.BlockParticleOption;
import net.minecraft.core.particles.ParticleTypes;
import net.minecraft.nbt.CompoundTag;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.sounds.SoundEvents;
import net.minecraft.sounds.SoundSource;
import net.minecraft.world.Container;
import net.minecraft.world.SimpleContainer;
import net.minecraft.world.damagesource.DamageSource;
import net.minecraft.world.entity.Entity;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.entity.projectile.ProjectileUtil;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.level.ClipContext;
import net.minecraft.world.level.block.entity.BlockEntity;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.phys.AABB;
import net.minecraft.world.phys.BlockHitResult;
import net.minecraft.world.phys.EntityHitResult;
import net.minecraft.world.phys.HitResult;
import net.minecraft.world.phys.Vec3;
import net.neoforged.fml.ModList;
import net.neoforged.neoforge.network.PacketDistributor;

public class TurretBlockEntity extends BlockEntity {
    public enum Kind {
        HMG(3, 9.0F, 1.1F, 110.0, 0.0F, 50),
        AA(5, 20.0F, 1.6F, 140.0, 1.6F, 10);

        public final int interval;
        public final float damage;
        public final float spread;
        public final double range;
        public final float blast;
        public final int perItem;

        Kind(int interval, float damage, float spread, double range, float blast, int perItem) {
            this.interval = interval;
            this.damage = damage;
            this.spread = spread;
            this.range = range;
            this.blast = blast;
            this.perItem = perItem;
        }
    }

    private static final boolean TACZ = ModList.get().isLoaded("tacz");
    private final SimpleContainer ammo = new SimpleContainer(9) {
        @Override
        public void setChanged() {
            super.setChanged();
            TurretBlockEntity.this.setChanged();
        }

        @Override
        public boolean stillValid(Player player) {
            return Container.stillValidBlockEntity(TurretBlockEntity.this, player);
        }
    };
    private int loaded;
    private long nextShot;
    private boolean leftBarrel;

    private static void hurtInPlace(Entity target, DamageSource source, float amount) {
        Vec3 motion = target.getDeltaMovement();
        target.hurt(source, amount);
        target.setDeltaMovement(motion);
        target.hurtMarked = true;
    }

    private static void blast(ServerLevel server, ServerPlayer gunner, Vec3 at, Kind kind, Entity direct) {
        double radius = kind.blast * 2.0;
        for (LivingEntity victim : server.getEntitiesOfClass(LivingEntity.class, new AABB(at, at).inflate(radius),
                e -> e.isAlive() && e != gunner && e != direct && e != gunner.getVehicle())) {
            double falloff = 1.0 - Math.sqrt(victim.distanceToSqr(at)) / radius;
            if (falloff > 0.0) {
                hurtInPlace(victim, server.damageSources().explosion(gunner, gunner), (float) (kind.damage * 0.5 * falloff));
            }
        }
        server.sendParticles(ParticleTypes.EXPLOSION, at.x, at.y, at.z, 1, 0.0, 0.0, 0.0, 0.0);
        server.sendParticles(ParticleTypes.SMOKE, at.x, at.y, at.z, 8, 0.3, 0.3, 0.3, 0.02);
        server.playSound(null, at.x, at.y, at.z, SoundEvents.GENERIC_EXPLODE.value(), SoundSource.BLOCKS, 2.0F,
                (1.0F + (server.getRandom().nextFloat() - server.getRandom().nextFloat()) * 0.2F) * 0.7F);
    }

    public TurretBlockEntity(BlockPos pos, BlockState state) {
        super(ModBlockEntities.TURRET.get(), pos, state);
    }

    public SimpleContainer ammo() {
        return ammo;
    }

    public Kind kind() {
        return getBlockState().getBlock() instanceof TurretBlock block ? block.kind() : Kind.HMG;
    }

    private int rounds(ItemStack stack) {
        Kind kind = kind();
        if (kind == Kind.AA) {
            return stack.is(ModItems.AA_SHELL.get()) ? kind.perItem : 0;
        }
        if (stack.is(ModItems.HMG_BELT.get())) {
            return kind.perItem;
        }
        if (TACZ) {
            String id = TaczAmmo.id(stack);
            if (id != null && (id.equals("50bmg") || id.equals("308") || id.equals("762x54") || id.equals("762x51"))) {
                return 1;
            }
        }
        return 0;
    }

    private boolean feed() {
        if (loaded > 0) {
            return true;
        }
        for (int i = 0; i < ammo.getContainerSize(); i++) {
            ItemStack stack = ammo.getItem(i);
            int rounds = rounds(stack);
            if (rounds > 0) {
                stack.shrink(1);
                ammo.setChanged();
                loaded = rounds;
                return true;
            }
        }
        return false;
    }

    public void fire(ServerPlayer gunner, float yaw, float pitch) {
        if (!(level instanceof ServerLevel server)) {
            return;
        }
        Kind kind = kind();
        long now = server.getGameTime();
        if (now < nextShot) {
            return;
        }
        nextShot = now + kind.interval;
        if (!gunner.getAbilities().instabuild && !feed()) {
            server.playSound(null, worldPosition, SoundEvents.DISPENSER_FAIL, SoundSource.BLOCKS, 0.8F, 1.4F);
            return;
        }
        if (!gunner.getAbilities().instabuild) {
            loaded--;
            setChanged();
        }
        float y = yaw + (float) server.getRandom().nextGaussian() * kind.spread;
        float p = pitch + (float) server.getRandom().nextGaussian() * kind.spread * 0.7F;
        Vec3 dir = Vec3.directionFromRotation(p, y);
        Vec3 side = new Vec3(-dir.z, 0.0, dir.x).normalize().scale(kind == Kind.AA ? (leftBarrel ? 0.22 : -0.22) : 0.0);
        leftBarrel = !leftBarrel;
        Vec3 muzzle = gunner.getEyePosition().add(dir.scale(1.6)).add(side);
        Vec3 end = muzzle.add(dir.scale(kind.range));
        BlockHitResult block = server.clip(new ClipContext(muzzle, end, ClipContext.Block.COLLIDER, ClipContext.Fluid.NONE, gunner));
        Vec3 stop = block.getType() == HitResult.Type.MISS ? end : block.getLocation();
        EntityHitResult entity = ProjectileUtil.getEntityHitResult(server, gunner, muzzle, stop, new AABB(muzzle, stop).inflate(1.0),
                e -> e.isAlive() && e.isPickable() && !e.isSpectator() && e != gunner && e != gunner.getVehicle(), 0.3F);
        Vec3 impact = stop;
        if (entity != null) {
            impact = entity.getLocation();
            Entity target = entity.getEntity();
            if (kind == Kind.AA) {
                hurtInPlace(target, server.damageSources().playerAttack(gunner), kind.damage);
            } else {
                target.hurt(server.damageSources().playerAttack(gunner), kind.damage);
                if (target instanceof LivingEntity living) {
                    living.knockback(0.25, -dir.x, -dir.z);
                }
            }
        }
        if (kind.blast > 0.0F && (entity != null || block.getType() != HitResult.Type.MISS)) {
            blast(server, gunner, impact, kind, entity == null ? null : entity.getEntity());
        } else if (block.getType() != HitResult.Type.MISS) {
            server.sendParticles(new BlockParticleOption(ParticleTypes.BLOCK, server.getBlockState(block.getBlockPos())),
                    impact.x, impact.y, impact.z, 6, 0.1, 0.1, 0.1, 0.1);
        }
        PacketDistributor.sendToPlayersNear(server, null, muzzle.x, muzzle.y, muzzle.z, 160.0,
                new TurretTracer(muzzle, impact, kind == Kind.AA));
        server.playSound(null, muzzle.x, muzzle.y, muzzle.z, kind == Kind.AA ? ModSounds.AA_FIRE.get() : ModSounds.HMG_FIRE.get(),
                SoundSource.PLAYERS, kind == Kind.AA ? 4.0F : 3.0F, 0.95F + server.getRandom().nextFloat() * 0.1F);
        Noise.emit(server, gunner.position(), kind == Kind.AA ? 96.0 : 72.0, gunner, NoiseKind.TURRET);
    }

    @Override
    protected void saveAdditional(CompoundTag tag, HolderLookup.Provider registries) {
        super.saveAdditional(tag, registries);
        tag.put("Ammo", ammo.createTag(registries));
        tag.putInt("Loaded", loaded);
    }

    @Override
    protected void loadAdditional(CompoundTag tag, HolderLookup.Provider registries) {
        super.loadAdditional(tag, registries);
        ammo.fromTag(tag.getList("Ammo", 10), registries);
        loaded = tag.getInt("Loaded");
    }

    private static final class TaczAmmo {
        static String id(ItemStack stack) {
            IAmmo ammo = IAmmo.getIAmmoOrNull(stack);
            if (ammo == null) {
                return null;
            }
            ResourceLocation id = ammo.getAmmoId(stack);
            return id == null ? null : id.getPath();
        }
    }
}
