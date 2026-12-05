package dev.gleanings.client;

import dev.gleanings.Gleanings;
import dev.gleanings.net.ChargeJumpPayload;
import dev.gleanings.registry.ModItems;
import net.minecraft.client.Minecraft;
import net.minecraft.world.entity.EquipmentSlot;
import net.neoforged.api.distmarker.Dist;
import net.neoforged.bus.api.SubscribeEvent;
import net.neoforged.fml.common.EventBusSubscriber;
import net.neoforged.neoforge.client.event.ClientTickEvent;
import net.neoforged.neoforge.network.PacketDistributor;

/**
 * 客户端读跳跃键，逐 tick 上报蓄力值——和原版骑马蓄力跳走同一条路。
 *
 * 服务端拿不到跳跃键（`ServerboundPlayerInputPacket` 只带移动和潜行），
 * 所以蓄力必须在客户端算。这里只在「穿着靴子 + 在地面 + 按住跳跃」时累加，
 * 松开那一 tick 把最终值发出去。
 */
@EventBusSubscriber(modid = Gleanings.MODID, value = Dist.CLIENT)
public final class BootChargeClient {

    private static int chargeTicks;
    private static boolean charging;

    /** 供 mixin 判断：本地玩家此刻是否在蓄力（要把跳跃压住）。 */
    public static boolean isCharging() {
        return charging;
    }

    @SubscribeEvent
    public static void onClientTick(ClientTickEvent.Post event) {
        Minecraft mc = Minecraft.getInstance();
        if (mc.player == null || mc.screen != null) {
            reset();
            return;
        }

        boolean wearing = mc.player.getItemBySlot(EquipmentSlot.FEET).is(ModItems.WINGED_BOOTS.get());
        if (!wearing) {
            reset();
            return;
        }

        boolean held = mc.options.keyJump.isDown();
        boolean onGround = mc.player.onGround() || mc.player.onGround(); // 保留两处判断便于将来扩展

        if (held && (charging || onGround)) {
            charging = true;
            if (chargeTicks < WingedBootsChargeLimits.FULL) {
                chargeTicks++;
            }
            PacketDistributor.sendToServer(new ChargeJumpPayload(true, chargeTicks));
            return;
        }

        if (charging) {
            // 松开：把最终值送出去，由服务端决定弹多高
            PacketDistributor.sendToServer(new ChargeJumpPayload(false, chargeTicks));
            charging = false;
            chargeTicks = 0;
        }
    }

    private static void reset() {
        if (charging) {
            PacketDistributor.sendToServer(new ChargeJumpPayload(false, 0));
        }
        charging = false;
        chargeTicks = 0;
    }

    private BootChargeClient() {
    }

    /** 与 {@code WingedBootsCharge.FULL_CHARGE_TICKS} 保持一致（客户端不加载服务端类）。 */
    static final class WingedBootsChargeLimits {
        static final int FULL = 15;

        private WingedBootsChargeLimits() {
        }
    }
}
