package com.eygarxion.deadmeridian.block;

import net.minecraft.core.BlockPos;
import net.minecraft.core.SectionPos;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.sounds.SoundEvents;
import net.minecraft.sounds.SoundSource;
import net.minecraft.util.RandomSource;
import net.minecraft.world.InteractionResult;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.level.Level;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.level.block.state.properties.BlockStateProperties;
import net.minecraft.world.phys.BlockHitResult;
import net.minecraft.world.phys.Vec3;

public class FlickeringLampBlock extends CeilingLampBlock {
    private static final int CYCLE = 200;
    private static final int ASLEEP = 40;
    private static final double NEAR = 20.0;
    private static final double SEEN = 40.0;

    public FlickeringLampBlock(Properties properties) {
        super(properties);
        registerDefaultState(defaultBlockState().setValue(BlockStateProperties.LIT, true));
    }

    @Override
    public boolean usable(BlockState state) {
        return false;
    }

    @Override
    protected InteractionResult useWithoutItem(BlockState state, Level level, BlockPos pos, Player player, BlockHitResult hit) {
        return InteractionResult.PASS;
    }

    @Override
    protected void onPlace(BlockState state, Level level, BlockPos pos, BlockState oldState, boolean movedByPiston) {
        if (!oldState.is(this)) {
            level.scheduleTick(pos, this, 20 + level.random.nextInt(40));
        }
    }

    @Override
    protected void randomTick(BlockState state, ServerLevel level, BlockPos pos, RandomSource random) {
        if (!level.getBlockTicks().hasScheduledTick(pos, this)) {
            level.scheduleTick(pos, this, 1);
        }
    }

    @Override
    protected void tick(BlockState state, ServerLevel level, BlockPos pos, RandomSource random) {
        SectionPos circuit = SectionPos.of(pos);
        Vec3 middle = Vec3.atCenterOf(circuit.center());
        Player player = level.getNearestPlayer(middle.x, middle.y, middle.z, SEEN, false);
        if (player == null) {
            change(state, level, pos, true, random);
            level.scheduleTick(pos, this, ASLEEP + random.nextInt(ASLEEP));
            return;
        }
        long now = level.getGameTime();
        long cycle = now / CYCLE;
        long next = (cycle + 1) * CYCLE;
        boolean lit = true;
        RandomSource fault = RandomSource.create(circuit.asLong() ^ cycle * 0x9E3779B97F4A7C15L);
        if (fault.nextFloat() < (player.distanceToSqr(middle) < NEAR * NEAR ? 0.75F : 0.2F)) {
            long turn = cycle * CYCLE + fault.nextInt(CYCLE / 2);
            for (int turns = 2 + 2 * fault.nextInt(3); turns > 0 && turn <= now; turns--) {
                lit = !lit;
                turn += lit ? 2 + fault.nextInt(5) : fault.nextInt(8) == 0 ? 20 + fault.nextInt(50) : 1 + fault.nextInt(4);
            }
            if (turn > now) {
                next = Math.min(next, turn);
            }
        }
        change(state, level, pos, lit, random);
        level.scheduleTick(pos, this, (int) (next - now));
    }

    private void change(BlockState state, ServerLevel level, BlockPos pos, boolean lit, RandomSource random) {
        if (state.getValue(BlockStateProperties.LIT) == lit) {
            return;
        }
        level.setBlock(pos, state.setValue(BlockStateProperties.LIT, lit), 2);
        if (lit && random.nextInt(3) == 0) {
            level.playSound(null, pos, SoundEvents.COPPER_BULB_TURN_ON, SoundSource.BLOCKS, 0.25F, 1.6F + random.nextFloat() * 0.3F);
        }
    }
}
