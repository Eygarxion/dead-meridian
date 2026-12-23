package com.eygarxion.deadmeridian.client;

import java.util.Arrays;


final class ButtonRow {
    private static final int PADDING = 8;

    private ButtonRow() {
    }

    static int[] widths(int total, int gap, int... texts) {
        int space = total - gap * (texts.length - 1);
        int[] widths = new int[texts.length];
        Arrays.fill(widths, space / texts.length);
        int rest = space - Arrays.stream(texts).map(text -> text + PADDING).sum();
        if (rest < 0 || Arrays.stream(texts).allMatch(text -> text + PADDING <= widths[0])) {
            return widths;
        }
        for (int i = 0; i < texts.length; i++) {
            widths[i] = texts[i] + PADDING + rest / texts.length;
        }
        return widths;
    }
}
