package com.eygarxion.deadmeridian.client;

import com.eygarxion.deadmeridian.DeadMeridian;
import com.eygarxion.deadmeridian.entity.Professor;
import com.eygarxion.deadmeridian.network.ProfessorCommand;
import com.eygarxion.deadmeridian.network.ProfessorSpeech;
import com.eygarxion.deadmeridian.network.ProfessorView;
import com.eygarxion.deadmeridian.story.Story;
import net.minecraft.ChatFormatting;
import net.minecraft.client.Minecraft;
import net.minecraft.client.gui.GuiGraphics;
import net.minecraft.client.gui.components.Button;
import net.minecraft.client.gui.screens.Screen;
import net.minecraft.client.resources.sounds.EntityBoundSoundInstance;
import net.minecraft.core.registries.BuiltInRegistries;
import net.minecraft.network.chat.Component;
import net.minecraft.sounds.SoundEvent;
import net.minecraft.sounds.SoundSource;
import net.minecraft.world.entity.Entity;
import net.minecraft.world.item.ItemStack;
import net.neoforged.neoforge.network.PacketDistributor;

public class ProfessorScreen extends Screen {
    private static final int PANEL_W = 260;
    private static final int PANEL_H = 150;
    private final int entity;
    private ProfessorView view;
    private boolean records;

    private ProfessorScreen(ProfessorView view) {
        super(Component.translatable("entity.deadmeridian.professor"));
        this.entity = view.entity();
        this.view = view;
    }

    public static void show(ProfessorView view) {
        Minecraft minecraft = Minecraft.getInstance();
        if (minecraft.screen instanceof ProfessorScreen screen && screen.entity == view.entity()) {
            screen.view = view;
            screen.rebuildWidgets();
        } else {
            minecraft.setScreen(new ProfessorScreen(view));
        }
    }

    public static void speak(ProfessorSpeech speech) {
        Minecraft minecraft = Minecraft.getInstance();
        if (minecraft.level == null) {
            return;
        }
        Entity speaker = minecraft.level.getEntity(speech.entity());
        if (speaker != null) {
            SoundEvent event = SoundEvent.createVariableRangeEvent(DeadMeridian.id("professor." + Voices.language() + "." + speech.key()));
            minecraft.getSoundManager().play(new EntityBoundSoundInstance(event, SoundSource.NEUTRAL, 1.6F, 1.0F, speaker,
                    speaker.getRandom().nextLong()));
        }
        minecraft.gui.getChat().addMessage(Component.translatable("entity.deadmeridian.professor").withStyle(ChatFormatting.GOLD)
                .append(Component.literal(": ").withStyle(ChatFormatting.GOLD))
                .append(Component.translatable("professor.deadmeridian." + speech.key()).withStyle(ChatFormatting.WHITE)));
    }

    private int left() {
        return (width - PANEL_W) / 2;
    }

    private int top() {
        return (height - PANEL_H) / 2;
    }

    @Override
    protected void init() {
        int x = left() + 14;
        int y = top() + 96;
        if (records) {
            int w = (PANEL_W - 28 - 8) / 3;
            int shown = 0;
            for (int record = Professor.REPLAY_INTRO; record <= Professor.REPLAY_FINAL; record++) {
                if (!unlocked(record)) {
                    continue;
                }
                int index = record;
                Button button = Button.builder(recordName(record),
                        b -> PacketDistributor.sendToServer(new ProfessorCommand(entity, (byte) (Professor.ACT_REPLAY + index))))
                                .bounds(x + shown % 3 * (w + 4), top() + 42 + shown / 3 * 22, w, 20).build();
                button.active = !view.busy();
                addRenderableWidget(button);
                shown++;
            }
            addRenderableWidget(Button.builder(Component.translatable("gui.deadmeridian.professor.back"), b -> {
                records = false;
                rebuildWidgets();
            }).bounds(x + 2 * (w + 4), top() + PANEL_H - 28, w, 20).build());
            return;
        }
        boolean met = (view.story() & Story.MET) != 0;
        Component talkText = Component.translatable(met ? "gui.deadmeridian.professor.talk" : "gui.deadmeridian.professor.greet");
        Component deliverText = Component.translatable("gui.deadmeridian.professor.deliver");
        Component recordsText = Component.translatable("gui.deadmeridian.professor.records");
        Component closeText = Component.translatable("gui.deadmeridian.survivor.close");
        int[] w = ButtonRow.widths(PANEL_W - 28, 4, font.width(talkText), font.width(deliverText), font.width(recordsText), font.width(closeText));
        int deliverX = x + w[0] + 4;
        int recordsX = deliverX + w[1] + 4;
        Button talk = Button.builder(talkText,
                b -> PacketDistributor.sendToServer(new ProfessorCommand(entity, Professor.ACT_TALK))).bounds(x, y, w[0], 20).build();
        Button deliver = Button.builder(deliverText,
                b -> PacketDistributor.sendToServer(new ProfessorCommand(entity, Professor.ACT_DELIVER))).bounds(deliverX, y, w[1], 20).build();
        Button replay = Button.builder(recordsText, b -> {
            records = true;
            rebuildWidgets();
        }).bounds(recordsX, y, w[2], 20).build();
        talk.active = !view.busy();
        deliver.active = !view.busy() && met;
        replay.active = met;
        addRenderableWidget(talk);
        addRenderableWidget(deliver);
        addRenderableWidget(replay);
        addRenderableWidget(Button.builder(closeText, b -> onClose()).bounds(recordsX + w[2] + 4, y, w[3], 20).build());
    }

    private boolean unlocked(int record) {
        if (record == Professor.REPLAY_INTRO) {
            return (view.story() & Story.MET) != 0;
        }
        if (record == Professor.REPLAY_FINAL) {
            return (view.story() & Story.CURED) != 0;
        }
        return (view.story() & 1 << record - 1) != 0;
    }

    private static Component recordName(int record) {
        if (record == Professor.REPLAY_INTRO) {
            return Component.translatable("gui.deadmeridian.professor.record.intro");
        }
        if (record == Professor.REPLAY_FINAL) {
            return Component.translatable("gui.deadmeridian.professor.record.final");
        }
        return Component.translatable("entity.deadmeridian." + Story.BOSSES.get(record - 1));
    }

    @Override
    public void render(GuiGraphics graphics, int mouseX, int mouseY, float partialTick) {
        super.render(graphics, mouseX, mouseY, partialTick);
        int x = left();
        int y = top();
        graphics.fill(x, y, x + PANEL_W, y + PANEL_H, 0xE0121416);
        graphics.renderOutline(x, y, PANEL_W, PANEL_H, 0xFF8A7A50);
        graphics.drawCenteredString(font, title.copy().withStyle(ChatFormatting.GOLD), x + PANEL_W / 2, y + 10, 0xFFFFFF);
        graphics.drawCenteredString(font, Component.translatable("gui.deadmeridian.professor.subtitle"), x + PANEL_W / 2, y + (records ? 20 : 22),
                0x9AA0A6);
        if (records) {
            graphics.drawCenteredString(font, Component.translatable("gui.deadmeridian.professor.records_title"), x + PANEL_W / 2, y + 30, 0xE0D8B0);
        } else {
            int delivered = Integer.bitCount(view.story() & Story.ALL_DNA);
            graphics.drawCenteredString(font, Component.translatable("gui.deadmeridian.professor.progress", delivered, Story.BOSSES.size()),
                    x + PANEL_W / 2, y + 40, 0xE0D8B0);
            int slots = Story.BOSSES.size();
            int sx = x + (PANEL_W - slots * 22) / 2;
            for (int i = 0; i < slots; i++) {
                int px = sx + i * 22;
                boolean done = (view.story() & (1 << i)) != 0;
                graphics.fill(px, y + 54, px + 20, y + 74, done ? 0xFF2E4A2E : 0xFF2A2A2E);
                graphics.renderOutline(px, y + 54, 20, 20, done ? 0xFF7FC97F : 0xFF55555A);
                ItemStack icon = new ItemStack(BuiltInRegistries.ITEM.get(DeadMeridian.id("dna_" + Story.BOSSES.get(i))));
                graphics.renderItem(icon, px + 2, y + 56);
                if (!done) {
                    graphics.fill(px + 1, y + 55, px + 19, y + 73, 0xA0101012);
                }
                if (mouseX >= px && mouseX < px + 20 && mouseY >= y + 54 && mouseY < y + 74) {
                    graphics.renderTooltip(font, Component.translatable("entity.deadmeridian." + Story.BOSSES.get(i)), mouseX, mouseY);
                }
            }
        }
        if (view.busy()) {
            graphics.drawCenteredString(font, Component.translatable("gui.deadmeridian.professor.busy"), x + PANEL_W / 2, y + (records ? 118 : 82),
                    0xC08060);
        } else if (!records && (view.story() & Story.OWED) != 0) {
            graphics.drawCenteredString(font, Component.translatable("gui.deadmeridian.professor.owed"), x + PANEL_W / 2, y + 82, 0xE0C060);
        }
        for (var child : children()) {
            if (child instanceof Button button) {
                button.render(graphics, mouseX, mouseY, partialTick);
            }
        }
    }

    @Override
    public boolean isPauseScreen() {
        return false;
    }
}
