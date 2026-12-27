package com.eygarxion.deadmeridian.power;

import com.eygarxion.deadmeridian.fuel.Fuel;
import com.eygarxion.deadmeridian.registry.ModBlockEntities;
import com.eygarxion.deadmeridian.registry.ModItems;
import com.eygarxion.deadmeridian.world.Noise;
import com.eygarxion.deadmeridian.world.NoiseKind;
import net.minecraft.core.BlockPos;
import net.minecraft.core.HolderLookup;
import net.minecraft.core.NonNullList;
import net.minecraft.nbt.CompoundTag;
import net.minecraft.network.chat.Component;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.sounds.SoundEvents;
import net.minecraft.sounds.SoundSource;
import net.minecraft.world.ContainerHelper;
import net.minecraft.world.Containers;
import net.minecraft.world.MenuProvider;
import net.minecraft.world.SimpleContainer;
import net.minecraft.world.entity.player.Inventory;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.inventory.AbstractContainerMenu;
import net.minecraft.world.inventory.ContainerData;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.item.Items;
import net.minecraft.world.level.Level;
import net.minecraft.world.level.block.Block;
import net.minecraft.world.level.block.entity.BlockEntity;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.level.block.state.properties.BlockStateProperties;
import net.minecraft.world.phys.Vec3;

import java.util.HashSet;
import java.util.Set;

public class GeneratorBlockEntity extends BlockEntity implements MenuProvider {
    private static final double NOISE_RADIUS = 16.0;
    private static final int TICKS_PER_PERCENT = 3600;
    private final SimpleContainer fuel = new SimpleContainer(1) {
        @Override
        public void setChanged() {
            super.setChanged();
            GeneratorBlockEntity.this.setChanged();
        }

        @Override
        public boolean canPlaceItem(int slot, ItemStack stack) {
            return burnTime(stack) > 0;
        }
    };
    private final Set<BlockPos> linked = new HashSet<>();
    private int burn;
    private int burnMax;
    private boolean enabled;
    private final ContainerData data = new ContainerData() {
        @Override
        public int get(int index) {
            return switch (index) {
                case 0 -> (burn + 19) / 20;
                case 1 -> (burnMax + 19) / 20;
                default -> (enabled ? 1 : 0) | (running() ? 2 : 0);
            };
        }

        @Override
        public void set(int index, int value) {
        }

        @Override
        public int getCount() {
            return 3;
        }
    };

    public GeneratorBlockEntity(BlockPos pos, BlockState state) {
        super(ModBlockEntities.GENERATOR.get(), pos, state);
    }

    public static int burnTime(ItemStack stack) {
        if (stack.is(ModItems.GASOLINE_CAN.get())) {
            return Fuel.amount(stack) * TICKS_PER_PERCENT;
        }
        if (stack.is(Items.COAL_BLOCK)) {
            return 9000;
        }
        if (stack.is(Items.COAL) || stack.is(Items.CHARCOAL)) {
            return 1000;
        }
        return 0;
    }

    public SimpleContainer fuel() {
        return fuel;
    }

    public boolean running() {
        return enabled && burn > 0;
    }

    public void link(BlockPos pos) {
        linked.add(pos.immutable());
        setChanged();
    }

    public void toggle(Player player) {
        enabled = !enabled;
        if (enabled && burn <= 0 && !refuel()) {
            player.displayClientMessage(Component.translatable("message.deadmeridian.generator_no_fuel"), true);
        }
        level.playSound(null, worldPosition, enabled ? SoundEvents.FLINTANDSTEEL_USE : SoundEvents.FIRE_EXTINGUISH, SoundSource.BLOCKS, 0.7F,
                enabled ? 0.6F : 1.2F);
        sync();
    }

    private boolean refuel() {
        ItemStack stack = fuel.getItem(0);
        int time = burnTime(stack);
        if (time <= 0) {
            return false;
        }
        boolean can = stack.is(ModItems.GASOLINE_CAN.get());
        stack.shrink(1);
        if (can) {
            ItemStack empty = Fuel.can(0);
            if (fuel.getItem(0).isEmpty()) {
                fuel.setItem(0, empty);
            } else if (level != null) {
                Containers.dropItemStack(level, worldPosition.getX() + 0.5, worldPosition.getY() + 1.1, worldPosition.getZ() + 0.5, empty);
            }
        }
        fuel.setChanged();
        burn = time;
        burnMax = time;
        return true;
    }

    public static void tick(Level level, BlockPos pos, BlockState state, GeneratorBlockEntity gen) {
        if (gen.enabled) {
            if (gen.burn <= 0) {
                gen.refuel();
            }
            if (gen.burn > 0) {
                gen.burn--;
                if (gen.burn <= 0) {
                    gen.refuel();
                }
                if (level.getGameTime() % 40 == 0) {
                    level.playSound(null, pos, SoundEvents.BEACON_AMBIENT, SoundSource.BLOCKS, 0.7F, 0.55F);
                    Noise.emit((ServerLevel) level, Vec3.atCenterOf(pos), NOISE_RADIUS, null, NoiseKind.GENERATOR);
                }
            }
        }
        gen.sync();
    }

    private void sync() {
        boolean run = running();
        Power.track(level, worldPosition, run);
        BlockState state = getBlockState();
        if (state.getValue(BlockStateProperties.LIT) != run) {
            level.setBlock(worldPosition, state.setValue(BlockStateProperties.LIT, run), Block.UPDATE_ALL);
            if (!run) {
                Set<BlockPos> copy = new HashSet<>(linked);
                linked.clear();
                Power.cut(level, copy);
            }
            setChanged();
        }
    }

    public void shutdown() {
        enabled = false;
        burn = 0;
        if (level != null && !level.isClientSide) {
            Power.track(level, worldPosition, false);
            Set<BlockPos> copy = new HashSet<>(linked);
            linked.clear();
            Power.cut(level, copy);
        }
    }

    @Override
    public void onLoad() {
        super.onLoad();
        if (level != null && !level.isClientSide && running()) {
            Power.track(level, worldPosition, true);
        }
    }

    @Override
    protected void saveAdditional(CompoundTag tag, HolderLookup.Provider registries) {
        super.saveAdditional(tag, registries);
        NonNullList<ItemStack> items = NonNullList.withSize(1, ItemStack.EMPTY);
        items.set(0, fuel.getItem(0));
        ContainerHelper.saveAllItems(tag, items, registries);
        tag.putInt("Burn", burn);
        tag.putInt("BurnMax", burnMax);
        tag.putBoolean("Enabled", enabled);
        tag.putLongArray("Linked", linked.stream().mapToLong(BlockPos::asLong).toArray());
    }

    @Override
    protected void loadAdditional(CompoundTag tag, HolderLookup.Provider registries) {
        super.loadAdditional(tag, registries);
        NonNullList<ItemStack> items = NonNullList.withSize(1, ItemStack.EMPTY);
        ContainerHelper.loadAllItems(tag, items, registries);
        fuel.setItem(0, items.get(0));
        burn = tag.getInt("Burn");
        burnMax = tag.getInt("BurnMax");
        enabled = tag.getBoolean("Enabled");
        linked.clear();
        for (long l : tag.getLongArray("Linked")) {
            linked.add(BlockPos.of(l));
        }
    }

    @Override
    public Component getDisplayName() {
        return Component.translatable("container.deadmeridian.generator");
    }

    @Override
    public AbstractContainerMenu createMenu(int id, Inventory inventory, Player player) {
        return new GeneratorMenu(id, inventory, this, data);
    }
}
