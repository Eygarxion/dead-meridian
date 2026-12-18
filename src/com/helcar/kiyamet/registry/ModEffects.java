package com.helcar.kiyamet.registry;

import com.helcar.kiyamet.Kiyamet;
import com.helcar.kiyamet.effect.BleedingEffect;
import com.helcar.kiyamet.effect.InfectionEffect;
import com.helcar.kiyamet.effect.RadiationEffect;
import com.helcar.kiyamet.effect.SmokeBlindEffect;
import com.helcar.kiyamet.effect.StatusEffect;
import com.helcar.kiyamet.effect.StenchEffect;
import net.minecraft.core.registries.Registries;
import net.minecraft.world.effect.MobEffect;
import net.minecraft.world.effect.MobEffectCategory;
import net.neoforged.neoforge.registries.DeferredHolder;
import net.neoforged.neoforge.registries.DeferredRegister;


public final class ModEffects {
    public static final DeferredRegister<MobEffect> EFFECTS = DeferredRegister.create(Registries.MOB_EFFECT, Kiyamet.MOD_ID);

    public static final DeferredHolder<MobEffect, MobEffect> STENCH = EFFECTS.register("stench", StenchEffect::new);
    public static final DeferredHolder<MobEffect, MobEffect> INFECTION = EFFECTS.register("infection", InfectionEffect::new);
    public static final DeferredHolder<MobEffect, MobEffect> SMOKE_BLIND = EFFECTS.register("smoke_blind", SmokeBlindEffect::new);
    public static final DeferredHolder<MobEffect, MobEffect> BLEEDING = EFFECTS.register("bleeding", BleedingEffect::new);
    public static final DeferredHolder<MobEffect, MobEffect> RADIATION = EFFECTS.register("radiation", RadiationEffect::new);
    public static final DeferredHolder<MobEffect, MobEffect> PAINKILLER = EFFECTS.register("painkiller", () -> new StatusEffect(MobEffectCategory.BENEFICIAL, 0xE8E2D0));
    public static final DeferredHolder<MobEffect, MobEffect> IODINE = EFFECTS.register("iodine", () -> new StatusEffect(MobEffectCategory.BENEFICIAL, 0xC9B23A));

    private ModEffects() {
    }
}
