package dev.gleanings.event;

import dev.gleanings.Gleanings;
import dev.gleanings.net.ChargeJumpPayload;
import dev.gleanings.registry.ModItems;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.sounds.SoundEvents;
import net.minecraft.sounds.SoundSource;
import net.minecraft.world.entity.EquipmentSlot;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.item.ItemStack;
import net.neoforged.bus.api.SubscribeEvent;
import net.neoforged.fml.common.EventBusSubscriber;
import net.neoforged.neoforge.event.entity.player.PlayerEvent;

import java.util.HashMap;
import java.util.Map;
import java.util.UUID;

/**
 * 蓄力跳：照原版骑马那套做。
 *
 * 骑马蓄力是「按住跳跃键蓄力、松开起跳、蓄得越久跳得越高」，蓄力值在客户端算
 * （`LocalPlayer#jumpRidingScale`），再由一个包告诉服务端强度。这里完全照搬：
 * 客户端读跳跃键 → 每 tick 发 {@link ChargeJumpPayload} → 服务端记状态，
 * 松开时按比例给速度。
 *
 * 之前那版用「下蹲蓄力」，两个毛病：
 * 一是必须蹲着，手感与骑马完全不同；二是 `isShiftKeyDown` 在移动/放方块时会抖动，
 * 蓄力被反复清零，所以「蹲了也经常失败」。
 *
 * 蓄力期间跳跃本身要被压住（否则一按就起跳，没有蓄力过程），
 * 这由 {@code LivingEntityJumpMixin} 在两侧同时取消。
 */
@EventBusSubscriber(modid = Gleanings.MODID)
public final class WingedBootsCharge {

    /** 太短的按下不算蓄力，避免轻点也弹一下。 */
    public static final int MIN_CHARGE_TICKS = 3;

    /** 蓄满所需 tick，约 0.75 秒。 */
    public static final int FULL_CHARGE_TICKS = 15;

    /** 轻点空格时的普通跳跃速度（= 原版 0.42 加上靴子 +0.12 的加成）。 */
    private static final double TAP_LAUNCH = 0.54;

    private static final double MIN_LAUNCH = 0.46;
    private static final double MAX_LAUNCH = 0.86;

    /** 服务端：正在蓄力的玩家 -> 已蓄 tick。 */
    private static final Map<UUID, Integer> CHARGING = new HashMap<>();

    /** 供 mixin 判断：这名玩家此刻是否在蓄力（跳跃要被压住）。 */
    public static boolean isCharging(Player player) {
        return CHARGING.containsKey(player.getUUID());
    }

    /** 由网络层调用。 */
    public static void onChargeUpdate(ServerPlayer player, ChargeJumpPayload payload) {
        ItemStack boots = player.getItemBySlot(EquipmentSlot.FEET);
        if (!boots.is(ModItems.WINGED_BOOTS.get())) {
            CHARGING.remove(player.getUUID());
            return;
        }

        if (payload.charging()) {
            CHARGING.put(player.getUUID(), payload.ticks());
            return;
        }

        Integer held = CHARGING.remove(player.getUUID());
        int ticks = Math.max(held == null ? 0 : held, payload.ticks());
        if (!player.onGround()) {
            return;
        }

        // 蓄力期间跳跃被 mixin 压住，所以轻点空格必须在这里补一次普通跳跃，
        // 否则「点一下」既不起跳也不蓄力，等于把正常跳跃弄坏了。
        if (ticks < MIN_CHARGE_TICKS) {
            var v = player.getDeltaMovement();
            player.setDeltaMovement(v.x, TAP_LAUNCH, v.z);
            player.hurtMarked = true;
            player.hasImpulse = true;
            return;
        }

        float power = Math.min(1.0F, (ticks - MIN_CHARGE_TICKS) / (float) (FULL_CHARGE_TICKS - MIN_CHARGE_TICKS));
        double launch = MIN_LAUNCH + (MAX_LAUNCH - MIN_LAUNCH) * power;

        var velocity = player.getDeltaMovement();
        player.setDeltaMovement(velocity.x, launch, velocity.z);
        player.hurtMarked = true;
        player.hasImpulse = true;

        player.level().playSound(null, player.blockPosition(),
                SoundEvents.WOOL_STEP, SoundSource.PLAYERS, 1.0F, 0.6F + 0.5F * power);
        if (player.level() instanceof net.minecraft.server.level.ServerLevel server) {
            server.sendParticles(net.minecraft.core.particles.ParticleTypes.CLOUD,
                    player.getX(), player.getY() + 0.1, player.getZ(),
                    8, 0.25, 0.05, 0.25, 0.02);
        }

        if (!player.getAbilities().instabuild) {
            boots.hurtAndBreak(1, player, EquipmentSlot.FEET);
        }
    }

    /** 断线时清掉，否则 UUID 会留在表里。 */
    @SubscribeEvent
    public static void onLogout(PlayerEvent.PlayerLoggedOutEvent event) {
        CHARGING.remove(event.getEntity().getUUID());
    }

    /** 重生 / 换维度时同样清掉。 */
    @SubscribeEvent
    public static void onClone(PlayerEvent.Clone event) {
        CHARGING.remove(event.getOriginal().getUUID());
    }

    private WingedBootsCharge() {
    }
}
