package com.eygarxion.deadmeridian.entity;

import java.util.Map;


public final class ProfessorLines {
    public static final Map<String, Integer> DURATION = Map.ofEntries(
            Map.entry("abomination0", 205),
            Map.entry("abomination1", 145),
            Map.entry("abomination2", 153),
            Map.entry("brood_mother0", 165),
            Map.entry("brood_mother1", 164),
            Map.entry("brood_mother2", 147),
            Map.entry("bulwark0", 145),
            Map.entry("bulwark1", 191),
            Map.entry("bulwark2", 129),
            Map.entry("done0", 105),
            Map.entry("done1", 129),
            Map.entry("drifter0", 184),
            Map.entry("drifter1", 150),
            Map.entry("drifter2", 143),
            Map.entry("dup0", 115),
            Map.entry("final0", 182),
            Map.entry("final1", 188),
            Map.entry("final2", 177),
            Map.entry("final3", 222),
            Map.entry("final4", 169),
            Map.entry("final5", 171),
            Map.entry("final6", 184),
            Map.entry("final7", 194),
            Map.entry("final8", 185),
            Map.entry("intro0", 172),
            Map.entry("intro1", 206),
            Map.entry("intro2", 222),
            Map.entry("meltdown0", 163),
            Map.entry("meltdown1", 193),
            Map.entry("meltdown2", 159),
            Map.entry("runaway0", 179),
            Map.entry("runaway1", 175),
            Map.entry("runaway2", 185),
            Map.entry("scold0", 134),
            Map.entry("scold1", 123),
            Map.entry("scold2", 105),
            Map.entry("scold3", 95),
            Map.entry("subject_zero0", 197),
            Map.entry("subject_zero1", 196),
            Map.entry("subject_zero2", 170),
            Map.entry("talk0", 119),
            Map.entry("talk1", 112),
            Map.entry("talk2", 104),
            Map.entry("talk3", 79),
            Map.entry("talk4", 122),
            Map.entry("talk5", 91),
            Map.entry("talk6", 107),
            Map.entry("talk7", 113));

    private ProfessorLines() {
    }

    public static int duration(String key) {
        return DURATION.getOrDefault(key, 80);
    }
}
