package dev.gleanings.mixin;

import dev.gleanings.client.BootChargeClient;
import net.minecraft.client.Minecraft;
import net.minecraft.world.entity.LivingEntity;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Inject;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfo;

/**
 * 蓄力期间压住跳跃（客户端一侧）。
 *
 * 客户端必须先压住，否则本地预测会先把玩家弹起来，服务端再把他拽回去，
 * 表现出来就是蓄力时人物一抽一抽。
 */
@Mixin(LivingEntity.class)
public abstract class ClientJumpMixin {

    @Inject(method = "jumpFromGround", at = @At("HEAD"), cancellable = true)
    private void gleanings$suppressLocalJump(CallbackInfo ci) {
        if (!((Object) this instanceof net.minecraft.world.entity.player.Player player)) {
            return;
        }
        if (Minecraft.getInstance().player != player) {
            return;
        }
        if (BootChargeClient.isCharging()) {
            ci.cancel();
        }
    }
}
