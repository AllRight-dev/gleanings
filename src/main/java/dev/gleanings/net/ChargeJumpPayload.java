package dev.gleanings.net;

import dev.gleanings.Gleanings;
import net.minecraft.network.FriendlyByteBuf;
import net.minecraft.network.codec.ByteBufCodecs;
import net.minecraft.network.codec.StreamCodec;
import net.minecraft.network.protocol.common.custom.CustomPacketPayload;
import net.minecraft.resources.ResourceLocation;

/**
 * 跳跃蓄力状态：客户端每 tick 上报，松开时把最终值一并送出。
 *
 * 为什么要客户端发：服务端根本收不到跳跃键。`ServerboundPlayerInputPacket`
 * 只带移动和潜行，`LivingEntity#jumping` 也只有客户端有值。原版骑马蓄力跳
 * 同样是客户端算的（`LocalPlayer#jumpRidingScale`），再由
 * `ServerboundPlayerCommandPacket` 把强度告诉服务端。这里照同一套做。
 *
 * @param charging true = 正在蓄力；false = 松开（ticks 是最终蓄力值）
 * @param ticks    已蓄力 tick 数
 */
public record ChargeJumpPayload(boolean charging, int ticks) implements CustomPacketPayload {

    public static final CustomPacketPayload.Type<ChargeJumpPayload> TYPE =
            new CustomPacketPayload.Type<>(
                    ResourceLocation.fromNamespaceAndPath(Gleanings.MODID, "charge_jump"));

    public static final StreamCodec<FriendlyByteBuf, ChargeJumpPayload> STREAM_CODEC =
            StreamCodec.composite(
                    ByteBufCodecs.BOOL, ChargeJumpPayload::charging,
                    ByteBufCodecs.VAR_INT, ChargeJumpPayload::ticks,
                    ChargeJumpPayload::new);

    @Override
    public CustomPacketPayload.Type<? extends CustomPacketPayload> type() {
        return TYPE;
    }
}
