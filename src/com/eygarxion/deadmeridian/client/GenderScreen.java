package com.eygarxion.deadmeridian.client;

import com.eygarxion.deadmeridian.network.GenderChoice;
import com.eygarxion.deadmeridian.network.GenderPrompt;
import net.minecraft.client.Minecraft;
import net.minecraft.client.gui.GuiGraphics;
import net.minecraft.client.gui.components.Button;
import net.minecraft.client.gui.screens.Screen;
import net.minecraft.network.chat.Component;
import net.neoforged.neoforge.network.PacketDistributor;

public class GenderScreen extends Screen {
    private final int current;

    private GenderScreen(int current) {
        super(Component.translatable("gui.deadmeridian.gender.title"));
        this.current = current;
    }

    public static void show(GenderPrompt prompt) {
        Minecraft.getInstance().setScreen(new GenderScreen(prompt.current()));
    }

    @Override
    protected void init() {
        int cx = width / 2;
        int y = height / 2;
        addRenderableWidget(Button.builder(Component.translatable("gui.deadmeridian.gender.female"), b -> choose(0)).bounds(cx - 104, y, 100, 20)
                .build());
        addRenderableWidget(Button.builder(Component.translatable("gui.deadmeridian.gender.male"), b -> choose(1)).bounds(cx + 4, y, 100, 20)
                .build());
    }

    private void choose(int gender) {
        PacketDistributor.sendToServer(new GenderChoice((byte) gender));
        onClose();
    }

    @Override
    public boolean shouldCloseOnEsc() {
        return current >= 0;
    }

    @Override
    public void render(GuiGraphics graphics, int mouseX, int mouseY, float partialTick) {
        super.render(graphics, mouseX, mouseY, partialTick);
        graphics.drawCenteredString(font, title, width / 2, height / 2 - 40, 0xFFF0E6D0);
        graphics.drawCenteredString(font, Component.translatable("gui.deadmeridian.gender.hint"), width / 2, height / 2 - 24, 0xFFA89C88);
    }

    @Override
    public boolean isPauseScreen() {
        return false;
    }
}
