package com.eygarxion.deadmeridian.client;


record NeedLayout(int count, int nameLines) {
    private static final int LEFT = 126;
    private static final int LAST_ROW = 118;
    private static final int ROW_H = 26;

    private int rows() {
        return Math.max(1, (count + perRow() - 1) / perRow());
    }

    private int perRow() {
        return count <= 4 ? 4 : 5;
    }

    int cell() {
        return count <= 4 ? 26 : 21;
    }

    float countScale(int textWidth) {
        return textWidth < cell() ? 1.0F : textWidth * 0.75F <= cell() ? 0.75F : 0.67F;
    }

    int previewH() {
        return rows() > 1 ? 44 : 62;
    }

    int nameY() {
        return previewH() + 10;
    }

    int tipY() {
        return nameY() + 1 + nameLines * 10;
    }

    int tipLines() {
        return Math.max(0, (labelY() - tipY()) / 8);
    }

    int labelY() {
        return y(0) - 10;
    }

    int x(int index) {
        return LEFT + index % perRow() * cell();
    }

    int y(int index) {
        return LAST_ROW - (rows() - 1 - index / perRow()) * ROW_H;
    }
}
