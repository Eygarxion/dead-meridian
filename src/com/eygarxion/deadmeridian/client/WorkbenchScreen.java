package com.eygarxion.deadmeridian.client;

import com.eygarxion.deadmeridian.client.model.armor.OutfitModels;
import com.eygarxion.deadmeridian.crafting.RecipeCategory;
import com.eygarxion.deadmeridian.crafting.WorkbenchMenu;
import com.eygarxion.deadmeridian.crafting.WorkbenchRecipe;
import com.eygarxion.deadmeridian.item.OutfitArmorItem;
import com.eygarxion.deadmeridian.registry.ModAttributes;
import com.eygarxion.deadmeridian.skill.SkillEffects;
import com.mojang.blaze3d.platform.Lighting;
import com.mojang.blaze3d.vertex.PoseStack;
import com.mojang.math.Axis;
import net.minecraft.client.gui.GuiGraphics;
import net.minecraft.client.gui.components.Button;
import net.minecraft.client.gui.components.EditBox;
import net.minecraft.client.gui.components.Tooltip;
import net.minecraft.client.gui.screens.inventory.AbstractContainerScreen;
import net.minecraft.client.model.HumanoidModel;
import net.minecraft.client.renderer.LightTexture;
import net.minecraft.client.renderer.MultiBufferSource;
import net.minecraft.client.renderer.RenderType;
import net.minecraft.client.renderer.texture.OverlayTexture;
import net.minecraft.network.chat.Component;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.util.FormattedCharSequence;
import net.minecraft.util.Mth;
import net.minecraft.world.entity.EquipmentSlot;
import net.minecraft.world.entity.player.Inventory;
import net.minecraft.world.inventory.Slot;
import net.minecraft.world.item.Item;
import net.minecraft.world.item.ItemDisplayContext;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.item.Items;
import net.minecraft.world.item.TooltipFlag;
import net.minecraft.world.item.crafting.RecipeHolder;
import net.neoforged.neoforge.common.crafting.SizedIngredient;
import org.lwjgl.glfw.GLFW;

import java.util.ArrayList;
import java.util.List;
import java.util.Locale;

public class WorkbenchScreen extends AbstractContainerScreen<WorkbenchMenu> {
    private static final int W = 336;
    private static final int H = 238;
    private static final int LIST_X = 8;
    private static final int LIST_Y = 56;
    private static final int ROW_H = 18;
    private static final int ROWS = 5;
    private static final int LIST_W = 108;
    private static final int CENTER_X = 126;
    private static final int CENTER_W = 106;
    private static final int PREVIEW_Y = 6;
    private static final int RIGHT_X = 238;
    private static final int BORDER = 0xFF5F5A44;
    private static final int PANEL = 0xFF1C1B17;
    private static final int TEXT = 0xFFE0D4B0;
    private static final int MUTED = 0xFF8A8270;
    private static final int READY = 0xFF8FCF6A;
    private static final int PLACE = 0xFFE3C35A;
    private static final int MISSING = 0xFFD8574A;
    private static final int[] BATCHES = {1, 5, 10, 64};

    private EditBox search;
    private Button action;
    private Button amount;
    private int batch;
    private RecipeCategory category = RecipeCategory.ALL;
    private boolean craftableOnly;
    private int scroll;
    private ResourceLocation selected;
    private List<RecipeHolder<WorkbenchRecipe>> all = List.of();
    private final List<RecipeHolder<WorkbenchRecipe>> shown = new ArrayList<>();
    private final List<RecipeCategory> tabs = new ArrayList<>();
    private float yaw = 30.0F;
    private float pitch = 15.0F;
    private boolean dragging;
    private boolean scrolling;

    public WorkbenchScreen(WorkbenchMenu menu, Inventory inventory, Component title) {
        super(menu, inventory, title);
        imageWidth = W;
        imageHeight = H;
        inventoryLabelX = WorkbenchMenu.INVENTORY_X;
        inventoryLabelY = WorkbenchMenu.INVENTORY_Y - 11;
    }

    @Override
    protected void init() {
        super.init();
        all = menu.recipes();
        tabs.clear();
        tabs.addAll(List.of(RecipeCategory.values()));
        String text = search != null ? search.getValue() : "";
        search = new EditBox(font, leftPos + LIST_X, topPos + 27, LIST_W, 12, Component.translatable("gui.deadmeridian.workbench.search"));
        search.setHint(Component.translatable("gui.deadmeridian.workbench.search").withStyle(s -> s.withColor(MUTED)));
        search.setBordered(true);
        search.setMaxLength(40);
        search.setValue(text);
        search.setResponder(s -> {
            scroll = 0;
            refilter();
        });
        addRenderableWidget(search);
        action = addRenderableWidget(Button.builder(Component.translatable("gui.deadmeridian.workbench.craft"), b -> press())
                .bounds(leftPos + RIGHT_X + 4, topPos + 72, 54, 18).build());
        amount = addRenderableWidget(Button.builder(times(), b -> cycle(hasShiftDown() ? -1 : 1))
                .bounds(leftPos + RIGHT_X + 60, topPos + 72, 32, 18)
                .tooltip(Tooltip.create(Component.translatable("gui.deadmeridian.workbench.batch.tip"))).build());
        refilter();
    }

    private Component times() {
        return batch == BATCHES.length - 1 ? Component.translatable("gui.deadmeridian.workbench.batch.all") : Component.literal("x" + BATCHES[batch]);
    }

    private void cycle(int step) {
        batch = Math.floorMod(batch + step, BATCHES.length);
        amount.setMessage(times());
    }

    private Inventory inventory() {
        return minecraft.player.getInventory();
    }

    private void refilter() {
        shown.clear();
        String query = search == null ? "" : search.getValue().trim().toLowerCase(Locale.ROOT);
        for (RecipeHolder<WorkbenchRecipe> holder : all) {
            WorkbenchRecipe recipe = holder.value();
            if (!category.includes(recipe.category())) {
                continue;
            }
            if (!query.isEmpty() && !recipe.result().getHoverName().getString().toLowerCase(Locale.ROOT).contains(query)) {
                continue;
            }
            if (craftableOnly && !recipe.reachable(menu.input(), inventory())) {
                continue;
            }
            shown.add(holder);
        }
        scroll = Mth.clamp(scroll, 0, Math.max(0, shown.size() - ROWS));
        if (selected == null || shown.stream().noneMatch(h -> h.id().equals(selected))) {
            selected = shown.isEmpty() ? null : shown.get(0).id();
        }
    }

    private int indexOf(ResourceLocation id) {
        for (int i = 0; i < all.size(); i++) {
            if (all.get(i).id().equals(id)) {
                return i;
            }
        }
        return -1;
    }

    private WorkbenchRecipe selectedRecipe() {
        int index = selected == null ? -1 : indexOf(selected);
        return index < 0 ? null : all.get(index).value();
    }

    private static String title(ItemStack result) {
        return result.getHoverName().getString() + (result.getCount() > 1 ? " x" + result.getCount() : "");
    }

    private NeedLayout needs() {
        WorkbenchRecipe recipe = selectedRecipe();
        return recipe == null ? new NeedLayout(0, 1)
                : new NeedLayout(recipe.ingredients().size(), font.width(title(recipe.result())) > CENTER_W ? 2 : 1);
    }

    private WorkbenchRecipe jobRecipe() {
        int index = menu.job();
        return index >= 0 && index < all.size() ? all.get(index).value() : null;
    }

    private boolean fits(ItemStack result) {
        ItemStack out = menu.output().getItem(0);
        return out.isEmpty() || ItemStack.isSameItemSameComponents(out, result) && out.getCount() + result.getCount() <= out.getMaxStackSize();
    }

    private void press() {
        if (jobRecipe() != null) {
            minecraft.gameMode.handleInventoryButtonClick(menu.containerId, WorkbenchMenu.CANCEL);
            return;
        }
        WorkbenchRecipe recipe = selectedRecipe();
        if (recipe != null && recipe.ready(menu.input(), inventory()) && fits(recipe.result())) {
            minecraft.gameMode.handleInventoryButtonClick(menu.containerId, indexOf(selected) + WorkbenchMenu.BATCH * (BATCHES[batch] - 1));
        }
    }

    @Override
    protected void containerTick() {
        super.containerTick();
        if (craftableOnly) {
            refilter();
        }
        WorkbenchRecipe recipe = selectedRecipe();
        if (jobRecipe() != null) {
            action.setMessage(Component.translatable("gui.deadmeridian.workbench.cancel"));
            action.active = true;
        } else {
            action.setMessage(Component.translatable("gui.deadmeridian.workbench.craft"));
            action.active = recipe != null && recipe.ready(menu.input(), inventory()) && fits(recipe.result());
        }
        if (!dragging) {
            yaw += 1.2F;
        }
    }

    private void panel(GuiGraphics g, int x, int y, int w, int h) {
        g.fill(x, y, x + w, y + h, PANEL);
        g.renderOutline(x, y, w, h, 0xFF3A372C);
    }

    @Override
    protected void renderBg(GuiGraphics g, float partialTick, int mouseX, int mouseY) {
        int x = leftPos;
        int y = topPos;
        g.fill(x, y, x + W, y + H, 0xF0121210);
        g.renderOutline(x, y, W, H, BORDER);
        for (int i = 0; i < 12; i++) {
            g.fill(x + 2 + i * 28, y + H - 3, x + 16 + i * 28, y + H - 2, 0x40E3C35A);
        }
        sideTab(g, x + W - 2, y + 12, true, new ItemStack(Items.CRAFTING_TABLE));
        sideTab(g, x + W - 2, y + 38, false, new ItemStack(Items.SMITHING_TABLE));
        panel(g, x + 4, y + 4, LIST_W + 10, 142);
        panel(g, x + CENTER_X - 2, y + 4, CENTER_W + 4, 142);
        panel(g, x + RIGHT_X, y + 4, W - RIGHT_X - 4, 142);
        for (int i = 0; i < tabs.size(); i++) {
            RecipeCategory c = tabs.get(i);
            int tx = x + LIST_X + i * 16;
            boolean on = c == category;
            g.fill(tx, y + 8, tx + 15, y + 24, on ? 0xFF4A4636 : 0xFF26251E);
            if (on) {
                g.fill(tx, y + 23, tx + 15, y + 24, 0xFFE3C35A);
            }
            g.pose().pushPose();
            g.pose().translate(tx - 0.5F, y + 8.5F, 0);
            g.pose().scale(0.94F, 0.94F, 1.0F);
            g.renderItem(c.icon(), 0, 0);
            g.pose().popPose();
        }
        int bx = x + LIST_X;
        int by = y + 43;
        g.fill(bx, by, bx + 9, by + 9, 0xFF0C0C0A);
        g.renderOutline(bx, by, 9, 9, BORDER);
        if (craftableOnly) {
            g.fill(bx + 2, by + 2, bx + 7, by + 7, READY);
        }
        g.drawString(font, Component.translatable("gui.deadmeridian.workbench.craftable"), bx + 13, by + 1, craftableOnly ? TEXT : MUTED, false);
        if (shown.isEmpty()) {
            List<FormattedCharSequence> lines = font.split(Component.translatable("gui.deadmeridian.workbench.empty"), LIST_W - 4);
            for (int i = 0; i < lines.size(); i++) {
                g.drawString(font, lines.get(i), x + LIST_X + 2, y + LIST_Y + 4 + i * 10, MUTED, false);
            }
        }
        for (int row = 0; row < ROWS && scroll + row < shown.size(); row++) {
            RecipeHolder<WorkbenchRecipe> holder = shown.get(scroll + row);
            WorkbenchRecipe recipe = holder.value();
            int ry = y + LIST_Y + row * ROW_H;
            boolean sel = holder.id().equals(selected);
            boolean hover = inside(mouseX, mouseY, x + LIST_X, ry, LIST_W - 6, ROW_H - 1);
            g.fill(x + LIST_X, ry, x + LIST_X + LIST_W - 6, ry + ROW_H - 1, sel ? 0xFF3E3A2C : hover ? 0xFF2C2A22 : 0xFF181713);
            if (sel) {
                g.fill(x + LIST_X, ry, x + LIST_X + 1, ry + ROW_H - 1, 0xFFE3C35A);
            }
            g.renderItem(recipe.result(), x + LIST_X + 1, ry);
            int color = recipe.ready(menu.input(), inventory()) ? READY : recipe.reachable(menu.input(), inventory()) ? PLACE : MUTED;
            Component name = recipe.result().getHoverName();
            if (font.width(name) <= LIST_W - 26) {
                g.drawString(font, name.getString(), x + LIST_X + 19, ry + 5, color, false);
            } else {
                List<FormattedCharSequence> parts = font.split(Component.literal(name.getString()), (int) ((LIST_W - 26) / 0.8F));
                for (int i = 0; i < Math.min(2, parts.size()); i++) {
                    small(g, parts.get(i), x + LIST_X + 19, ry + 2 + i * 7, color);
                }
            }
        }
        if (shown.size() > ROWS) {
            int track = ROWS * ROW_H - 1;
            int bar = Math.max(10, track * ROWS / shown.size());
            int pos = (int) ((track - bar) * (scroll / (float) (shown.size() - ROWS)));
            g.fill(x + LIST_X + LIST_W - 4, y + LIST_Y, x + LIST_X + LIST_W - 1, y + LIST_Y + track, 0xFF0C0C0A);
            g.fill(x + LIST_X + LIST_W - 4, y + LIST_Y + pos, x + LIST_X + LIST_W - 1, y + LIST_Y + pos + bar, 0xFF8A8466);
        }
        WorkbenchRecipe recipe = selectedRecipe();
        int previewH = needs().previewH();
        g.fill(x + CENTER_X, y + PREVIEW_Y, x + CENTER_X + CENTER_W, y + PREVIEW_Y + previewH, 0xFF0B0B09);
        for (int i = 0; i < previewH / 14; i++) {
            g.fill(x + CENTER_X, y + PREVIEW_Y + 14 + i * 14, x + CENTER_X + CENTER_W, y + PREVIEW_Y + 15 + i * 14, 0x14E3C35A);
        }
        if (recipe != null) {
            g.enableScissor(x + CENTER_X, y + PREVIEW_Y, x + CENTER_X + CENTER_W, y + PREVIEW_Y + previewH);
            preview(g, recipe.result(), x + CENTER_X + CENTER_W / 2, y + PREVIEW_Y + previewH / 2, partialTick);
            g.disableScissor();
            details(g, recipe, x, y);
        }
        for (Slot slot : menu.slots) {
            g.fill(x + slot.x - 1, y + slot.y - 1, x + slot.x + 17, y + slot.y + 17, 0xFF0C0C0A);
            g.renderOutline(x + slot.x - 1, y + slot.y - 1, 18, 18, 0xFF3F3B2F);
        }
        g.renderOutline(x + WorkbenchMenu.OUTPUT_X - 3, y + WorkbenchMenu.OUTPUT_Y - 3, 22, 22, 0xFFE3C35A);
        int px = x + RIGHT_X + 4;
        int py = y + 62;
        g.fill(px, py, px + 88, py + 5, 0xFF0C0C0A);
        if (menu.total() > 0) {
            g.fill(px, py, px + 88 * Math.min(menu.progress(), menu.total()) / menu.total(), py + 5, 0xFFE3C35A);
        }
        g.renderOutline(px - 1, py - 1, 90, 7, 0xFF3F3B2F);
        status(g, recipe, px, y + 94);
    }

    private void details(GuiGraphics g, WorkbenchRecipe recipe, int x, int y) {
        ItemStack result = recipe.result();
        NeedLayout needs = needs();
        List<FormattedCharSequence> names = font.split(Component.literal(title(result)), CENTER_W);
        for (int i = 0; i < Math.min(2, names.size()); i++) {
            g.drawString(font, names.get(i), x + CENTER_X, y + needs.nameY() + i * 10, TEXT, false);
        }
        List<Component> lines = result.getTooltipLines(Item.TooltipContext.of(minecraft.level), minecraft.player, TooltipFlag.Default.NORMAL);
        int line = 0;
        for (int i = 1; i < lines.size() && line < needs.tipLines(); i++) {
            if (lines.get(i).getString().isBlank()) {
                continue;
            }
            List<FormattedCharSequence> parts = font.split(lines.get(i), (int) (CENTER_W / 0.8F));
            if (!parts.isEmpty()) {
                small(g, parts.get(0), x + CENTER_X, y + needs.tipY() + line * 8, MUTED);
                line++;
            }
        }
        g.drawString(font, Component.translatable("gui.deadmeridian.workbench.required"), x + CENTER_X, y + needs.labelY(), MUTED, false);
        long ticks = minecraft.level.getGameTime();
        List<SizedIngredient> ingredients = recipe.ingredients();
        List<String> counts = new ArrayList<>();
        float scale = 1.0F;
        for (SizedIngredient need : ingredients) {
            String count = Math.min(need.count(), WorkbenchRecipe.count(menu.input(), 0, menu.input().getContainerSize(), need)) + "/" + need.count();
            counts.add(count);
            scale = Math.min(scale, needs.countScale(font.width(count)));
        }
        for (int i = 0; i < ingredients.size(); i++) {
            SizedIngredient need = ingredients.get(i);
            ItemStack[] options = need.ingredient().getItems();
            if (options.length == 0) {
                continue;
            }
            int ix = x + needs.x(i);
            int iy = y + needs.y(i);
            int station = WorkbenchRecipe.count(menu.input(), 0, menu.input().getContainerSize(), need);
            int held = WorkbenchRecipe.count(inventory(), need);
            int color = station >= need.count() ? READY : station + held >= need.count() ? PLACE : MISSING;
            g.fill(ix - 1, iy - 1, ix + 17, iy + 17, 0xFF0C0C0A);
            g.renderOutline(ix - 1, iy - 1, 18, 18, color);
            g.renderItem(options[(int) (ticks / 30 % options.length)].copyWithCount(1), ix, iy);
            g.pose().pushPose();
            g.pose().translate(ix + 8 - font.width(counts.get(i)) * scale / 2.0F, iy + 18, 0);
            g.pose().scale(scale, scale, 1.0F);
            g.drawString(font, counts.get(i), 0, 0, color, true);
            g.pose().popPose();
        }
    }

    private void small(GuiGraphics g, FormattedCharSequence text, int x, int y, int color) {
        g.pose().pushPose();
        g.pose().translate(x, y, 0);
        g.pose().scale(0.8F, 0.8F, 1.0F);
        g.drawString(font, text, 0, 0, color, false);
        g.pose().popPose();
    }

    private void status(GuiGraphics g, WorkbenchRecipe recipe, int x, int y) {
        WorkbenchRecipe job = jobRecipe();
        Component text;
        int color;
        if (job != null) {
            int percent = menu.total() > 0 ? menu.progress() * 100 / menu.total() : 0;
            text = Component.translatable("gui.deadmeridian.workbench.working", job.result().getHoverName(), percent);
            if (menu.left() > 1) {
                text = text.copy().append(" ").append(Component.translatable("gui.deadmeridian.workbench.batch.left", menu.left() - 1));
            }
            color = PLACE;
        } else if (recipe == null) {
            text = Component.translatable("gui.deadmeridian.workbench.select");
            color = MUTED;
        } else if (!fits(recipe.result())) {
            text = Component.translatable("gui.deadmeridian.workbench.full");
            color = MISSING;
        } else if (recipe.ready(menu.input(), inventory())) {
            text = Component.translatable("gui.deadmeridian.workbench.ready");
            color = READY;
        } else if (recipe.reachable(menu.input(), inventory())) {
            text = Component.translatable("gui.deadmeridian.workbench.place");
            color = PLACE;
        } else {
            text = Component.translatable("gui.deadmeridian.workbench.missing");
            color = MISSING;
        }
        List<FormattedCharSequence> lines = font.split(text, 88);
        int shownLines = Math.min(4, lines.size());
        for (int i = 0; i < shownLines; i++) {
            g.drawString(font, lines.get(i), x, y + i * 10, color, false);
        }
        int timeY = y + Math.max(34, shownLines * 10 + 1);
        if (job != null) {
            int left = Math.max(0, menu.total() - menu.progress());
            g.drawString(font, Component.translatable("gui.deadmeridian.workbench.remaining", String.format(Locale.ROOT, "%.1f", left / 20.0F)),
                    x, timeY, PLACE, false);
        } else if (recipe != null) {
            g.drawString(font, Component.translatable("gui.deadmeridian.workbench.time",
                    String.format(Locale.ROOT, "%.1f", Math.max(20,
                            Math.round(recipe.ticks() * (1.0 - SkillEffects.value(minecraft.player, ModAttributes.CRAFT_SPEED)))) / 20.0F)), x,
                    timeY, MUTED, false);
        }
    }

    private void preview(GuiGraphics g, ItemStack stack, int cx, int cy, float partialTick) {
        float spin = yaw + (dragging ? 0.0F : partialTick * 1.2F);
        PoseStack pose = g.pose();
        pose.pushPose();
        pose.translate(cx, cy, 150.0F);
        MultiBufferSource.BufferSource buffers = minecraft.renderBuffers().bufferSource();
        if (stack.getItem() instanceof OutfitArmorItem armor) {
            EquipmentSlot slot = armor.getEquipmentSlot();
            HumanoidModel<?> model = OutfitModels.get(armor.outfit(), slot, null);
            float size = switch (slot) {
                case HEAD -> 56.0F;
                case FEET -> 60.0F;
                case LEGS -> 40.0F;
                default -> 44.0F;
            };
            float center = switch (slot) {
                case HEAD -> -0.25F;
                case FEET -> 1.3F;
                case LEGS -> 1.0F;
                default -> 0.4F;
            };
            pose.scale(size, size, -size);
            pose.mulPose(Axis.XP.rotationDegrees(-pitch));
            pose.mulPose(Axis.YP.rotationDegrees(spin));
            pose.translate(0.0F, -center, 0.0F);
            model.setAllVisible(false);
            model.head.resetPose();
            model.hat.resetPose();
            model.body.resetPose();
            model.rightArm.resetPose();
            model.leftArm.resetPose();
            model.rightLeg.resetPose();
            model.leftLeg.resetPose();
            switch (slot) {
                case HEAD -> {
                    model.head.visible = true;
                    model.hat.visible = true;
                }
                case CHEST -> {
                    model.body.visible = true;
                    model.rightArm.visible = true;
                    model.leftArm.visible = true;
                }
                case LEGS -> {
                    model.body.visible = true;
                    model.rightLeg.visible = true;
                    model.leftLeg.visible = true;
                }
                default -> {
                    model.rightLeg.visible = true;
                    model.leftLeg.visible = true;
                }
            }
            Lighting.setupForEntityInInventory();
            ResourceLocation texture = armor.getArmorTexture(stack, minecraft.player, slot, null, false);
            model.renderToBuffer(pose, buffers.getBuffer(RenderType.entityCutoutNoCull(texture)), LightTexture.FULL_BRIGHT,
                    OverlayTexture.NO_OVERLAY, -1);
            buffers.endBatch();
        } else {
            pose.scale(40.0F, -40.0F, 40.0F);
            pose.mulPose(Axis.XP.rotationDegrees(pitch));
            pose.mulPose(Axis.YP.rotationDegrees(spin));
            Lighting.setupFor3DItems();
            minecraft.getItemRenderer().renderStatic(stack, ItemDisplayContext.GUI, LightTexture.FULL_BRIGHT, OverlayTexture.NO_OVERLAY, pose,
                    buffers, minecraft.level, 0);
            buffers.endBatch();
        }
        Lighting.setupFor3DItems();
        pose.popPose();
    }

    @Override
    protected void renderLabels(GuiGraphics g, int mouseX, int mouseY) {
        if (font.width(title) > W - RIGHT_X - 10) {
            small(g, title.getVisualOrderText(), RIGHT_X + 4, 10, TEXT);
        } else {
            g.drawString(font, title, RIGHT_X + 4, 9, TEXT, false);
        }
        g.drawString(font, playerInventoryTitle, inventoryLabelX, inventoryLabelY, MUTED, false);
    }

    @Override
    public void render(GuiGraphics g, int mouseX, int mouseY, float partialTick) {
        super.render(g, mouseX, mouseY, partialTick);
        for (int i = 0; i < tabs.size(); i++) {
            if (inside(mouseX, mouseY, leftPos + LIST_X + i * 16, topPos + 8, 15, 16)) {
                g.renderTooltip(font, Component.translatable(tabs.get(i).key()), mouseX, mouseY);
            }
        }
        for (int i = 0; i < 2; i++) {
            if (overTab(mouseX, mouseY, i)) {
                g.renderTooltip(font, Component.translatable(i == 0 ? "gui.deadmeridian.workbench.crafting" : "gui.deadmeridian.workbench.attach"),
                        mouseX, mouseY);
            }
        }
        int row = (mouseY - topPos - LIST_Y) / ROW_H;
        if (mouseY >= topPos + LIST_Y && row < ROWS && scroll + row < shown.size()
                && inside(mouseX, mouseY, leftPos + LIST_X, topPos + LIST_Y, 18, ROWS * ROW_H)) {
            g.renderTooltip(font, shown.get(scroll + row).value().result(), mouseX, mouseY);
        }
        WorkbenchRecipe recipe = selectedRecipe();
        NeedLayout needs = needs();
        for (int i = 0; recipe != null && i < recipe.ingredients().size(); i++) {
            SizedIngredient need = recipe.ingredients().get(i);
            ItemStack[] options = need.ingredient().getItems();
            if (options.length > 0 && inside(mouseX, mouseY, leftPos + needs.x(i) - 1, topPos + needs.y(i) - 1, 18, 26)) {
                ItemStack stack = options[(int) (minecraft.level.getGameTime() / 30 % options.length)];
                List<Component> lines = new ArrayList<>();
                lines.add(stack.getHoverName());
                lines.add(Component.translatable("gui.deadmeridian.workbench.counts",
                        WorkbenchRecipe.count(menu.input(), 0, menu.input().getContainerSize(), need), WorkbenchRecipe.count(inventory(), need),
                        need.count()).withStyle(s -> s.withColor(MUTED)));
                g.renderComponentTooltip(font, lines, mouseX, mouseY);
            }
        }
        if (inside(mouseX, mouseY, leftPos + CENTER_X, topPos + PREVIEW_Y, CENTER_W, needs().previewH()) && !dragging) {
            g.renderTooltip(font, Component.translatable("gui.deadmeridian.workbench.rotate"), mouseX, mouseY);
        }
        renderTooltip(g, mouseX, mouseY);
    }

    private static boolean inside(double mx, double my, int x, int y, int w, int h) {
        return mx >= x && mx < x + w && my >= y && my < y + h;
    }

    private void sideTab(GuiGraphics g, int tx, int ty, boolean on, ItemStack icon) {
        g.fill(tx, ty, tx + 24, ty + 24, on ? 0xFF2A2820 : 0xFF141410);
        g.renderOutline(tx, ty, 24, 24, on ? 0xFFE3C35A : BORDER);
        if (on) {
            g.fill(tx, ty + 1, tx + 2, ty + 23, 0xFF2A2820);
        }
        g.renderItem(icon, tx + 4, ty + 4);
    }

    private boolean overTab(double mouseX, double mouseY, int index) {
        int tx = leftPos + W - 2;
        int ty = topPos + 12 + index * 26;
        return mouseX >= tx && mouseX < tx + 24 && mouseY >= ty && mouseY < ty + 24;
    }

    @Override
    public boolean mouseClicked(double mouseX, double mouseY, int button) {
        if (button == 0 && overTab(mouseX, mouseY, 1)) {
            minecraft.gameMode.handleInventoryButtonClick(menu.containerId, WorkbenchMenu.ATTACH);
            return true;
        }
        if (button == 0) {
            for (int i = 0; i < tabs.size(); i++) {
                if (inside(mouseX, mouseY, leftPos + LIST_X + i * 16, topPos + 8, 15, 16)) {
                    category = tabs.get(i);
                    scroll = 0;
                    refilter();
                    return true;
                }
            }
            if (inside(mouseX, mouseY, leftPos + LIST_X, topPos + 42, LIST_W, 11)) {
                craftableOnly = !craftableOnly;
                scroll = 0;
                refilter();
                return true;
            }
            if (shown.size() > ROWS && inside(mouseX, mouseY, leftPos + LIST_X + LIST_W - 5, topPos + LIST_Y, 5, ROWS * ROW_H)) {
                scrolling = true;
                return true;
            }
            if (inside(mouseX, mouseY, leftPos + LIST_X, topPos + LIST_Y, LIST_W - 6, ROWS * ROW_H)) {
                int index = scroll + (int) ((mouseY - topPos - LIST_Y) / ROW_H);
                if (index < shown.size()) {
                    selected = shown.get(index).id();
                }
                return true;
            }
            if (inside(mouseX, mouseY, leftPos + CENTER_X, topPos + PREVIEW_Y, CENTER_W, needs().previewH())) {
                dragging = true;
                return true;
            }
        }
        return super.mouseClicked(mouseX, mouseY, button);
    }

    @Override
    public boolean mouseDragged(double mouseX, double mouseY, int button, double dx, double dy) {
        if (dragging) {
            yaw += (float) dx * 2.5F;
            pitch = Mth.clamp(pitch + (float) dy * 2.5F, -60.0F, 60.0F);
            return true;
        }
        if (scrolling) {
            float t = (float) ((mouseY - topPos - LIST_Y) / (ROWS * ROW_H));
            scroll = Mth.clamp(Math.round(t * (shown.size() - ROWS)), 0, Math.max(0, shown.size() - ROWS));
            return true;
        }
        return super.mouseDragged(mouseX, mouseY, button, dx, dy);
    }

    @Override
    public boolean mouseReleased(double mouseX, double mouseY, int button) {
        dragging = false;
        scrolling = false;
        return super.mouseReleased(mouseX, mouseY, button);
    }

    @Override
    public boolean mouseScrolled(double mouseX, double mouseY, double dx, double dy) {
        if (inside(mouseX, mouseY, leftPos + 4, topPos + LIST_Y, LIST_W + 10, ROWS * ROW_H)) {
            scroll = Mth.clamp(scroll - (int) Math.signum(dy), 0, Math.max(0, shown.size() - ROWS));
            return true;
        }
        return super.mouseScrolled(mouseX, mouseY, dx, dy);
    }

    @Override
    public boolean keyPressed(int key, int scan, int modifiers) {
        if (search.isFocused() && key != GLFW.GLFW_KEY_ESCAPE) {
            search.keyPressed(key, scan, modifiers);
            return true;
        }
        if (key == GLFW.GLFW_KEY_UP || key == GLFW.GLFW_KEY_DOWN) {
            int current = 0;
            for (int i = 0; i < shown.size(); i++) {
                if (shown.get(i).id().equals(selected)) {
                    current = i;
                }
            }
            int next = Mth.clamp(current + (key == GLFW.GLFW_KEY_DOWN ? 1 : -1), 0, Math.max(0, shown.size() - 1));
            if (!shown.isEmpty()) {
                selected = shown.get(next).id();
                if (next < scroll) {
                    scroll = next;
                } else if (next >= scroll + ROWS) {
                    scroll = next - ROWS + 1;
                }
            }
            return true;
        }
        if ((key == GLFW.GLFW_KEY_ENTER || key == GLFW.GLFW_KEY_KP_ENTER) && action.active) {
            press();
            return true;
        }
        return super.keyPressed(key, scan, modifiers);
    }
}
