package dev.gleanings.mixin;

import dev.gleanings.event.WingedBootsCharge;
import dev.gleanings.registry.ModItems;
import net.minecraft.world.entity.EquipmentSlot;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.entity.player.Player;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Inject;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfo;

/**
 * 蓄力期间压住跳跃（服务端一侧）。
 *
 * 骑马蓄力时按住跳跃键不会让马立刻起跳，而是先蓄力。玩家自己的跳跃没有这个
 * 待遇，所以这里在 {@code jumpFromGround} 的入口直接取消——客户端由
 * {@code ClientJumpMixin} 做同样的事，两侧同时压住才不会位移不同步。
 */
@Mixin(LivingEntity.class)
public abstract class LivingEntityJumpMixin {

    @Inject(method = "jumpFromGround", at = @At("HEAD"), cancellable = true)
    private void gleanings$suppressJumpWhileCharging(CallbackInfo ci) {
        if (!((Object) this instanceof Player player)) {
            return;
        }
        if (!player.getItemBySlot(EquipmentSlot.FEET).is(ModItems.WINGED_BOOTS.get())) {
            return;
        }
        if (WingedBootsCharge.isCharging(player)) {
            ci.cancel();
        }
    }
}
