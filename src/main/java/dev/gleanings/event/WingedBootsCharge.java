package dev.gleanings.event;

import dev.gleanings.Gleanings;
import dev.gleanings.registry.ModItems;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.sounds.SoundEvents;
import net.minecraft.sounds.SoundSource;
import net.minecraft.world.entity.EquipmentSlot;
import net.minecraft.world.item.ItemStack;
import net.neoforged.bus.api.SubscribeEvent;
import net.neoforged.fml.common.EventBusSubscriber;
import net.neoforged.neoforge.event.entity.player.PlayerEvent;
import net.neoforged.neoforge.event.tick.PlayerTickEvent;

import java.util.HashMap;
import java.util.Map;
import java.util.UUID;

/**
 * Charge jump on the winged boots.
 *
 * The first version charged on the jump key and had to be scrapped: vanilla does
 * not send the jump key to the server at all (LivingEntity#jumping is set on the
 * client, and ServerboundPlayerInputPacket carries only movement and sneak), so
 * "held" was never observable. Zeroing JUMP_STRENGTH to keep the wearer grounded
 * then made jumping impossible outright - which is exactly the bug that came back
 * from testing.
 *
 * The charge now runs on sneak, which *is* synced because the server needs it for
 * crouching. Crouch with the boots on and power builds; stand up and it launches.
 * A short press does nothing, so ordinary sneaking near ledges stays harmless.
 */
@EventBusSubscriber(modid = Gleanings.MODID)
public final class WingedBootsCharge {

    private static final int MIN_CHARGE_TICKS = 4;    // ignore incidental taps
    private static final int FULL_CHARGE_TICKS = 14;  // ~0.7s to full
    private static final double MAX_LAUNCH = 0.82;    // ~3 blocks
    private static final double MIN_LAUNCH = 0.45;    // a little over a vanilla hop
    private static final Map<UUID, Integer> CHARGE = new HashMap<>();

    @SubscribeEvent
    public static void onPlayerTick(PlayerTickEvent.Post event) {
        if (!(event.getEntity() instanceof ServerPlayer player)) {
            return;
        }

        ItemStack boots = player.getItemBySlot(EquipmentSlot.FEET);
        UUID id = player.getUUID();

        if (!boots.is(ModItems.WINGED_BOOTS.get())) {
            CHARGE.remove(id);
            return;
        }

        // sneaking on solid ground is the wind-up
        if (player.isShiftKeyDown() && player.onGround()) {
            int held = CHARGE.merge(id, 1,
                    (old, one) -> Math.min(old + one, FULL_CHARGE_TICKS));
            if (held == FULL_CHARGE_TICKS) {
                player.level().playSound(null, player.blockPosition(),
                        SoundEvents.AMETHYST_BLOCK_CHIME, SoundSource.PLAYERS, 0.6F, 1.6F);
            }
            return;
        }

        Integer held = CHARGE.remove(id);
        if (held == null || held < MIN_CHARGE_TICKS || !player.onGround()) {
            return;
        }

        float power = Math.min(1.0F, held / (float) FULL_CHARGE_TICKS);
        double launch = MIN_LAUNCH + (MAX_LAUNCH - MIN_LAUNCH) * power;

        var velocity = player.getDeltaMovement();
        player.setDeltaMovement(velocity.x, launch, velocity.z);
        player.hurtMarked = true;
        player.hasImpulse = true;

        player.level().playSound(null, player.blockPosition(),
                SoundEvents.WOOL_STEP, SoundSource.PLAYERS, 1.0F, 0.6F + 0.5F * power);
        // a puff at the feet so the vault is legible even from behind
        if (player.level() instanceof net.minecraft.server.level.ServerLevel server) {
            server.sendParticles(net.minecraft.core.particles.ParticleTypes.CLOUD,
                    player.getX(), player.getY() + 0.1, player.getZ(),
                    8, 0.25, 0.05, 0.25, 0.02);
        }

        if (!player.getAbilities().instabuild) {
            boots.hurtAndBreak(1, player, EquipmentSlot.FEET);
        }
    }

    /** 断线时清掉：否则 UUID 会永久留在表里，重连后可能继承旧蓄力直接弹射。 */
    @SubscribeEvent
    public static void onLogout(PlayerEvent.PlayerLoggedOutEvent event) {
        CHARGE.remove(event.getEntity().getUUID());
    }

    /** 重生（含维度切换）时同样清掉。 */
    @SubscribeEvent
    public static void onClone(PlayerEvent.Clone event) {
        CHARGE.remove(event.getOriginal().getUUID());
    }

    private WingedBootsCharge() {
    }
}
