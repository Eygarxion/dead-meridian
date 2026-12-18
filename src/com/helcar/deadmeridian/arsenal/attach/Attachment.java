package com.helcar.deadmeridian.arsenal.attach;

import java.util.Locale;


public enum Attachment {
    HOOK_TEETH(true, true),
    THERMITE(true, true),
    NITROGEN(true, true),
    TOXIN(true, true),
    SHACKLE(true, true),
    SHOCK_COIL(true, true),
    HEAVY_HEAD(true, false),
    REINFORCED_SHAFT(true, false),
    SERRATED_EDGE(true, false),
    BARBED_WRAP(false, true),
    SHOCK_PLATE(false, true),
    RECOIL_SPRING(false, true),
    CHEM_POUCH(false, true),
    REINFORCED_LINING(false, false),
    EXTRA_PLATE(false, false),
    HARDENED_SHELL(false, false);

    private final boolean weapon;
    private final boolean effect;

    Attachment(boolean weapon, boolean effect) {
        this.weapon = weapon;
        this.effect = effect;
    }

    public boolean weapon() {
        return weapon;
    }

    public boolean effect() {
        return effect;
    }

    public String id() {
        return name().toLowerCase(Locale.ROOT);
    }

    public static Attachment byId(String id) {
        for (Attachment attachment : values()) {
            if (attachment.id().equals(id)) {
                return attachment;
            }
        }
        return null;
    }
}
