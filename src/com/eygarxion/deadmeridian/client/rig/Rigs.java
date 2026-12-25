package com.eygarxion.deadmeridian.client.rig;

import java.util.Map;

public final class Rigs {
    private Rigs() {
    }

    static Rig make(String name, Skeleton bones, Map<String, Clip> clips) {
        return switch (name) {
            case "meltdown" -> new MeltdownRig(bones, clips);
            case "bulwark" -> new BulwarkRig(bones, clips);
            case "abomination" -> new AbominationRig(bones, clips);
            case "drifter" -> new DrifterRig(bones, clips);
            case "runaway" -> new RunawayRig(bones, clips);
            case "brood_mother" -> new BroodMotherRig(bones, clips);
            case "subject_zero" -> new SubjectZeroRig(bones, clips);
            case "swollen" -> new SwollenRig(bones, clips);
            case "prowler" -> new ProwlerRig(bones, clips);
            case "screamer" -> new ScreamerRig(bones, clips);
            case "runner" -> new RunnerRig(bones, clips);
            case "blind" -> new BlindRig(bones, clips);
            case "crawler" -> new CrawlerRig(bones, clips);
            case "spitter" -> new SpitterRig(bones, clips);
            case "snare" -> new SnareRig(bones, clips);
            case "turned" -> new TurnedRig(bones, clips);
            case "walker" -> new WalkerRig(bones, clips);
            default -> throw new IllegalArgumentException("no rig for " + name);
        };
    }
}
