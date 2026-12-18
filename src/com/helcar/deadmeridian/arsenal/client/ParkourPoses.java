package com.helcar.deadmeridian.arsenal.client;

import com.helcar.deadmeridian.arsenal.finisher.FinisherClips;
import com.helcar.deadmeridian.arsenal.parkour.Moves;
import net.minecraft.client.model.PlayerModel;
import net.minecraft.client.model.geom.ModelPart;
import net.minecraft.util.Mth;
import net.minecraft.world.entity.player.Player;


public final class ParkourPoses {
    private static final int RA = 0;
    private static final int LA = 3;
    private static final int RL = 6;
    private static final int LL = 8;
    private static final int BODY = 10;
    private static final int HEAD = 13;
    private static final int SIZE = 14;

    private static final Clip VAULT = new Clip(false, 0, new float[][]{
            pose(0, -60, 0, 10, -95, 0, -10, -20, 0, 10, 0, 10, 0, 0, 0),
            pose(3, -110, 0, 45, -55, 0, -5, -85, 40, -70, 35, 15, 20, -10, 0),
            pose(6, -80, 0, 60, 20, 0, -20, -55, 25, -40, 20, 8, 25, -15, 0),
            pose(9, -35, 0, 15, 35, 0, -10, -30, 0, 15, 0, 5, 5, 0, 0),
            pose(11, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0)});
    private static final Clip HANG = new Clip(true, 0, new float[][]{
            pose(0, -170, 0, -12, -170, 0, 12, 8, 0, -6, 0, -4, 0, 0, -15),
            pose(10, -172, 0, -10, -172, 0, 10, 12, 0, -10, 0, -5, 0, 0, -15),
            pose(20, -170, 0, -12, -170, 0, 12, 8, 0, -6, 0, -4, 0, 0, -15)});
    private static final Clip CLIMB = new Clip(false, 0, new float[][]{
            pose(0, -170, 0, -12, -170, 0, 12, 8, 0, -6, 0, -4, 0, 0, -15),
            pose(5, -110, 0, -25, -110, 0, 25, -20, 0, 15, 0, 10, 0, 0, -5),
            pose(9, -20, 0, -30, -20, 0, 30, -95, 0, 20, 0, 30, 0, 0, 10),
            pose(12, 10, 0, -15, 10, 0, 15, -60, 0, -25, 0, 25, 0, 0, 5),
            pose(16, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0)});
    private static final Clip SLIDE = new Clip(true, 4, new float[][]{
            pose(0, -30, 0, 0, -30, 0, 0, -20, 0, 10, 0, 0, 0, 0, 0),
            pose(4, -55, 0, 25, 40, 0, -45, -38, 6, -12, -22, -8, 0, 0, 45),
            pose(8, -60, 0, 25, 42, 0, -45, -36, 6, -14, -22, -8, 0, 0, 45)});

    private record Clip(boolean loop, int returnTick, float[][] keys) {
        float length() {
            return keys[keys.length - 1][0];
        }

        float[] sample(float time) {
            if (loop && time > length()) {
                float span = length() - returnTick;
                time = returnTick + (span <= 0 ? 0 : (time - returnTick) % span);
            }
            time = Math.max(0, Math.min(time, length()));
            float[] out = new float[SIZE];
            for (int i = 0; i < keys.length - 1; i++) {
                float[] a = keys[i];
                float[] b = keys[i + 1];
                if (time <= b[0]) {
                    float t = (time - a[0]) / Math.max(0.001F, b[0] - a[0]);
                    t = t * t * (3 - 2 * t);
                    for (int k = 0; k < SIZE; k++) {
                        out[k] = Mth.lerp(t, a[k + 1], b[k + 1]) * Mth.DEG_TO_RAD;
                    }
                    return out;
                }
            }
            float[] last = keys[keys.length - 1];
            for (int k = 0; k < SIZE; k++) {
                out[k] = last[k + 1] * Mth.DEG_TO_RAD;
            }
            return out;
        }
    }

    private ParkourPoses() {
    }

    private static float[] pose(float tick, float rap, float ray, float rar, float lap, float lay, float lar,
                                float rlp, float rlr, float llp, float llr, float bp, float by, float br, float hp) {
        return new float[]{tick, rap, ray, rar, lap, lay, lar, rlp, rlr, llp, llr, bp, by, br, hp};
    }

    private static Clip clip(byte move) {
        return switch (move) {
            case Moves.VAULT -> VAULT;
            case Moves.HANG -> HANG;
            case Moves.CLIMB -> CLIMB;
            case Moves.SLIDE -> SLIDE;
            default -> null;
        };
    }

    public static void apply(PlayerModel<?> model, Player player, float age) {
        ParkourAnimations.Playing playing = ParkourAnimations.playing(player);
        if (playing == null) {
            return;
        }
        if (playing.move() == Moves.FINISH) {
            finisher(model, FinisherClips.get(playing.variant()), age - playing.start());
            return;
        }
        Clip clip = clip(playing.move());
        if (clip == null) {
            return;
        }
        float time = (age - playing.start()) * playing.speed();
        float[] v = clip.sample(time);
        float blend = Math.min(1.0F, Math.max(0.0F, time / 2.0F));
        set(model.rightArm, v[RA], v[RA + 1], v[RA + 2], blend);
        set(model.leftArm, v[LA], v[LA + 1], v[LA + 2], blend);
        set(model.rightLeg, v[RL], model.rightLeg.yRot, v[RL + 1], blend);
        set(model.leftLeg, v[LL], model.leftLeg.yRot, v[LL + 1], blend);
        set(model.body, v[BODY], v[BODY + 1], v[BODY + 2], blend);
        model.head.xRot += v[HEAD] * blend;
        model.hat.copyFrom(model.head);
        model.leftSleeve.copyFrom(model.leftArm);
        model.rightSleeve.copyFrom(model.rightArm);
        model.leftPants.copyFrom(model.leftLeg);
        model.rightPants.copyFrom(model.rightLeg);
        model.jacket.copyFrom(model.body);
    }

    private static void finisher(PlayerModel<?> model, FinisherClips.Clip clip, float time) {
        float[] v = clip.player(time);
        float blend = Mth.clamp(Math.min(time / 3.0F, (clip.length - time) / 5.0F), 0.0F, 1.0F);
        float rad = Mth.DEG_TO_RAD;
        set(model.rightArm, v[FinisherClips.P_RAP] * rad, v[FinisherClips.P_RAY] * rad, v[FinisherClips.P_RAR] * rad, blend);
        set(model.leftArm, v[FinisherClips.P_LAP] * rad, v[FinisherClips.P_LAY] * rad, v[FinisherClips.P_LAR] * rad, blend);
        set(model.rightLeg, v[FinisherClips.P_RLP] * rad, 0.0F, v[FinisherClips.P_RLR] * rad, blend);
        set(model.leftLeg, v[FinisherClips.P_LLP] * rad, 0.0F, v[FinisherClips.P_LLR] * rad, blend);
        set(model.body, v[FinisherClips.P_BP] * rad, v[FinisherClips.P_BY] * rad, v[FinisherClips.P_BR] * rad, blend);
        set(model.head, v[FinisherClips.P_HP] * rad, v[FinisherClips.P_HY] * rad, 0.0F, blend);
        model.hat.copyFrom(model.head);
        model.leftSleeve.copyFrom(model.leftArm);
        model.rightSleeve.copyFrom(model.rightArm);
        model.leftPants.copyFrom(model.leftLeg);
        model.rightPants.copyFrom(model.rightLeg);
        model.jacket.copyFrom(model.body);
    }

    private static void set(ModelPart part, float x, float y, float z, float blend) {
        part.xRot = Mth.lerp(blend, part.xRot, x);
        part.yRot = Mth.lerp(blend, part.yRot, y);
        part.zRot = Mth.lerp(blend, part.zRot, z);
    }
}
