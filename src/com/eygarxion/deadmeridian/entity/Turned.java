package com.eygarxion.deadmeridian.entity;

import net.minecraft.nbt.CompoundTag;
import net.minecraft.nbt.ListTag;
import net.minecraft.nbt.Tag;
import net.minecraft.network.chat.Component;
import net.minecraft.network.syncher.EntityDataAccessor;
import net.minecraft.network.syncher.EntityDataSerializers;
import net.minecraft.network.syncher.SynchedEntityData;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.world.damagesource.DamageSource;
import net.minecraft.world.entity.EntityType;
import net.minecraft.world.entity.ai.attributes.AttributeSupplier;
import net.minecraft.world.entity.ai.attributes.Attributes;
import net.minecraft.world.entity.monster.Zombie;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.level.Level;
import java.util.ArrayList;
import java.util.List;
import java.util.Optional;
import java.util.UUID;


public class Turned extends DeadMeridianZombie {
    private static final EntityDataAccessor<Optional<UUID>> PROFILE_ID = SynchedEntityData.defineId(Turned.class, EntityDataSerializers.OPTIONAL_UUID);
    private static final EntityDataAccessor<String> PROFILE_NAME = SynchedEntityData.defineId(Turned.class, EntityDataSerializers.STRING);
    private static final EntityDataAccessor<ItemStack> BACK = SynchedEntityData.defineId(Turned.class, EntityDataSerializers.ITEM_STACK);

    private final List<ItemStack> carried = new ArrayList<>();

    public Turned(EntityType<? extends Turned> type, Level level) {
        super(type, level);
        xpReward = 10;
    }

    public static AttributeSupplier.Builder createAttributes() {
        return Zombie.createAttributes()
                .add(Attributes.MAX_HEALTH, 26.0)
                .add(Attributes.MOVEMENT_SPEED, 0.25)
                .add(Attributes.ATTACK_DAMAGE, 4.0)
                .add(Attributes.FOLLOW_RANGE, 40.0);
    }

    @Override
    protected void defineSynchedData(SynchedEntityData.Builder builder) {
        super.defineSynchedData(builder);
        builder.define(PROFILE_ID, Optional.empty());
        builder.define(PROFILE_NAME, "");
        builder.define(BACK, ItemStack.EMPTY);
    }

    public void copyFrom(Player player) {
        entityData.set(PROFILE_ID, Optional.of(player.getUUID()));
        entityData.set(PROFILE_NAME, player.getGameProfile().getName());
        setCustomName(Component.translatable("entity.deadmeridian.turned.named", player.getName()));
        setPersistenceRequired();
    }

    public void wearOnBack(ItemStack stack) {
        entityData.set(BACK, stack.copy());
    }

    public ItemStack getBack() {
        return entityData.get(BACK);
    }

    public void carry(ItemStack stack) {
        if (!stack.isEmpty()) {
            carried.add(stack);
        }
    }

    @Override
    protected void dropCustomDeathLoot(ServerLevel level, DamageSource source, boolean recentlyHit) {
        super.dropCustomDeathLoot(level, source, recentlyHit);
        for (ItemStack stack : carried) {
            spawnAtLocation(stack);
        }
        carried.clear();
        if (!getBack().isEmpty()) {
            spawnAtLocation(getBack());
            entityData.set(BACK, ItemStack.EMPTY);
        }
    }

    public Optional<UUID> getProfileId() {
        return entityData.get(PROFILE_ID);
    }

    public String getProfileName() {
        return entityData.get(PROFILE_NAME);
    }

    @Override
    public void addAdditionalSaveData(CompoundTag tag) {
        super.addAdditionalSaveData(tag);
        getProfileId().ifPresent(id -> tag.putUUID("ProfileId", id));
        tag.putString("ProfileName", getProfileName());
        ListTag list = new ListTag();
        for (ItemStack stack : carried) {
            list.add(stack.save(registryAccess()));
        }
        tag.put("Carried", list);
        if (!getBack().isEmpty()) {
            tag.put("Back", getBack().save(registryAccess()));
        }
    }

    @Override
    public void readAdditionalSaveData(CompoundTag tag) {
        super.readAdditionalSaveData(tag);
        if (tag.hasUUID("ProfileId")) {
            entityData.set(PROFILE_ID, Optional.of(tag.getUUID("ProfileId")));
        }
        entityData.set(PROFILE_NAME, tag.getString("ProfileName"));
        carried.clear();
        entityData.set(BACK, ItemStack.parseOptional(registryAccess(), tag.getCompound("Back")));
        ListTag list = tag.getList("Carried", Tag.TAG_COMPOUND);
        for (int i = 0; i < list.size(); i++) {
            ItemStack.parse(registryAccess(), list.getCompound(i)).ifPresent(carried::add);
        }
    }
}
