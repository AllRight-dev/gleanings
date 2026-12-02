package dev.gleanings.item;

import net.minecraft.ChatFormatting;
import net.minecraft.network.chat.Component;
import net.minecraft.world.item.Item;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.item.TooltipFlag;

import java.util.List;

/**
 * A shield that does not need to be raised, and therefore is not a ShieldItem.
 *
 * Extending ShieldItem was wrong twice over: its use() starts the vanilla block
 * state on right click, which swallows the right button, and holding a "using"
 * shield blocks attacking - so the player could do neither. Here the blocking is
 * entirely in HeavyShieldBlocking, which reacts to damage, so the item itself must
 * stay out of the way: a plain Item whose right and left buttons behave normally.
 */
public class HeavyShieldItem extends Item {

    /** Hits absorbed before the shield needs to recover. */
    public static final int BLOCKS_PER_CHARGE = 5;

    /** 120 ticks, a little longer than the 100 a vanilla shield needs. */
    public static final int COOLDOWN_TICKS = 120;

    public HeavyShieldItem(Properties properties) {
        super(properties);
    }

    @Override
    public void appendHoverText(ItemStack stack, TooltipContext context,
                                List<Component> tooltip, TooltipFlag flag) {
        tooltip.add(Component.translatable("tooltip.gleanings.heavy_shield.blocks")
                .withStyle(ChatFormatting.GRAY));
        tooltip.add(Component.translatable("tooltip.gleanings.heavy_shield.slow")
                .withStyle(ChatFormatting.GRAY));
    }
}
