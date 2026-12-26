package com.eygarxion.deadmeridian.client;

import java.util.function.IntUnaryOperator;

record KitLayout(int width, int cards, int columns, int cardW, int cardH, int textLines, int perRow, int top, int viewTop, int viewBottom,
        int maxScroll) {
    static final int GAP = 8;
    static final int SLOT = 24;
    private static final int BASE_W = 112;
    private static final int MAX_W = 176;
    private static final int BASE_LINES = 4;

    static KitLayout of(int width, int height, int header, int cards, int items, IntUnaryOperator textLines) {
        KitLayout best = null;
        for (int columns = 1; columns <= cards; columns++) {
            int cell = (width - 2 * GAP - (columns - 1) * GAP) / columns;
            if (columns > 1 && cell < BASE_W) {
                break;
            }
            for (int cardW : new int[]{Math.min(BASE_W, cell), Math.min(MAX_W, cell)}) {
                KitLayout next = build(width, height, header, cards, items, columns, cardW, textLines.applyAsInt(cardW - 12));
                if (best == null || next.better(best)) {
                    best = next;
                }
            }
        }
        return best;
    }

    private static KitLayout build(int width, int height, int header, int cards, int items, int columns, int cardW, int lines) {
        int perRow = Math.max(1, Math.min(items, (cardW - 8) / SLOT));
        int slots = (items + perRow - 1) / perRow * SLOT;
        int rows = (cards + columns - 1) / columns;
        int viewBottom = height - 6;
        int space = viewBottom - header;
        int textLines = Math.max(BASE_LINES, lines);
        if (rows * (44 + textLines * 10 + slots + GAP) - GAP > space) {
            textLines = lines;
        }
        int cardH = 44 + textLines * 10 + slots;
        int content = rows * (cardH + GAP) - GAP;
        int top = Math.max(header, Math.min(viewBottom - content, (height - content) / 2 + 12));
        return new KitLayout(width, cards, columns, cardW, cardH, textLines, perRow, top, header, viewBottom, Math.max(0, content - space));
    }

    private boolean better(KitLayout other) {
        if (maxScroll != other.maxScroll) {
            return maxScroll < other.maxScroll;
        }
        if ((cardW <= BASE_W) != (other.cardW <= BASE_W)) {
            return cardW <= BASE_W;
        }
        return rows() < other.rows();
    }

    int rows() {
        return (cards + columns - 1) / columns;
    }

    int cardX(int index) {
        int row = index / columns;
        int inRow = Math.min(columns, cards - row * columns);
        return (width - inRow * (cardW + GAP) + GAP) / 2 + index % columns * (cardW + GAP);
    }

    int cardY(int index) {
        return top + index / columns * (cardH + GAP);
    }

    int right() {
        return (width + columns * (cardW + GAP) - GAP) / 2;
    }

    int slotX(int items, int slot) {
        return (cardW - Math.min(perRow, items) * SLOT + 4) / 2 + slot % perRow * SLOT;
    }

    int slotY(int slot) {
        return 30 + textLines * 10 + slot / perRow * SLOT;
    }
}
