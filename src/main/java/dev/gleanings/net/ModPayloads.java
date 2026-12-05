package dev.gleanings.net;

import dev.gleanings.Gleanings;
import dev.gleanings.event.WingedBootsCharge;
import net.neoforged.bus.api.SubscribeEvent;
import net.neoforged.fml.common.EventBusSubscriber;
import net.neoforged.neoforge.network.event.RegisterPayloadHandlersEvent;
import net.neoforged.neoforge.network.registration.PayloadRegistrar;

/** 注册本模组的自定义包。 */
@EventBusSubscriber(modid = Gleanings.MODID, bus = EventBusSubscriber.Bus.MOD)
public final class ModPayloads {

    @SubscribeEvent
    public static void register(RegisterPayloadHandlersEvent event) {
        PayloadRegistrar registrar = event.registrar("1");
        registrar.playToServer(
                ChargeJumpPayload.TYPE,
                ChargeJumpPayload.STREAM_CODEC,
                (payload, context) -> context.enqueueWork(() -> {
                    // context.player() 是 Player，服务端实际类型是 ServerPlayer；
                    // 直接传会编译不过，也避免在客户端误跑
                    if (context.player() instanceof net.minecraft.server.level.ServerPlayer serverPlayer) {
                        WingedBootsCharge.onChargeUpdate(serverPlayer, payload);
                    }
                }));
    }

    private ModPayloads() {
    }
}
