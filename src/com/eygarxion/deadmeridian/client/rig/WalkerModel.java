package com.eygarxion.deadmeridian.client.rig;

import com.google.common.collect.MapMaker;
import java.util.Map;
import net.minecraft.server.packs.resources.ResourceManager;
import net.minecraft.world.entity.monster.Zombie;

/** The zombies of the game have no fields of ours, what the rig wants to remember about them is kept here. */
final class WalkerModel extends RigModel<Zombie> {
    private static final int VANILLA_DEATH = 20;

    private static final class Notes {
        private Object motion;
        private int strikes;
        private boolean swinging;
        private int tick;
    }

    private final Map<Zombie, Notes> notes = new MapMaker().weakKeys().makeMap();

    WalkerModel(ResourceManager manager) {
        super(RigLoader.bare(manager, "walker", "walker"), (mob, cue) -> {
        });
    }

    private Notes notes(Zombie mob) {
        return notes.computeIfAbsent(mob, key -> new Notes());
    }

    @Override
    protected Object remembered(Zombie mob) {
        return notes(mob).motion;
    }

    @Override
    protected void remember(Zombie mob, Object memory) {
        notes(mob).motion = memory;
    }

    /** The server only sends the swing of the arm, every new one is a blow. */
    @Override
    protected int strikes(Zombie mob) {
        Notes note = notes(mob);
        if (note.tick != mob.tickCount) {
            note.tick = mob.tickCount;
            boolean swinging = mob.swinging && mob.swingTime <= 3;
            if (swinging && !note.swinging) {
                note.strikes++;
            }
            note.swinging = swinging;
        }
        return note.strikes;
    }

    @Override
    protected int corpseTicks(Zombie mob) {
        return VANILLA_DEATH;
    }
}
