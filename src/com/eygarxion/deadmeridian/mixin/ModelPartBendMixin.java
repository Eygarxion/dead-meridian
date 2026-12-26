package com.eygarxion.deadmeridian.mixin;

import com.eygarxion.deadmeridian.client.render.Bend;
import com.eygarxion.deadmeridian.client.render.Bendable;
import com.mojang.blaze3d.vertex.PoseStack;
import com.mojang.blaze3d.vertex.VertexConsumer;
import net.minecraft.client.model.geom.ModelPart;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.Shadow;
import org.spongepowered.asm.mixin.Unique;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Inject;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfo;

@Mixin(value = ModelPart.class, priority = 500)
public abstract class ModelPartBendMixin implements Bendable {
    @Shadow
    public boolean visible;

    @Unique
    private Bend deadmeridian$bend;

    @Override
    public Bend deadmeridian$bend() {
        return deadmeridian$bend;
    }

    @Override
    public void deadmeridian$bend(Bend bend) {
        deadmeridian$bend = bend;
    }

    @Inject(method = "copyFrom", at = @At("TAIL"))
    private void deadmeridian$copy(ModelPart other, CallbackInfo callback) {
        deadmeridian$bend = Bend.of(other);
    }

    @Inject(method = "render(Lcom/mojang/blaze3d/vertex/PoseStack;Lcom/mojang/blaze3d/vertex/VertexConsumer;III)V", at = @At("HEAD"),
            cancellable = true)
    private void deadmeridian$draw(PoseStack stack, VertexConsumer out, int light, int overlay, int color, CallbackInfo callback) {
        Bend bend = deadmeridian$bend;
        if (bend == null || !visible) {
            return;
        }
        callback.cancel();
        ModelPart part = (ModelPart) (Object) this;
        deadmeridian$bend = null;
        bend.draw(part, stack, out, (inner, cut) -> part.render(inner, cut, light, overlay, color));
        deadmeridian$bend = bend;
    }
}
