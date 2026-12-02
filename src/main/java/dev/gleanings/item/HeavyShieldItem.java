package dev.gleanings.item;

import dev.gleanings.client.HeavyShieldRenderer;
import net.minecraft.ChatFormatting;
import net.minecraft.client.Minecraft;
import net.minecraft.client.renderer.BlockEntityWithoutLevelRenderer;
import net.minecraft.network.chat.Component;
import net.minecraft.world.item.Item;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.item.TooltipFlag;
import net.neoforged.neoforge.client.extensions.common.IClientItemExtensions;

import java.util.List;
import java.util.function.Consumer;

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

    /**
     * Vanilla's own shield renderer is what gives a shield its arm attachment and
     * offhand angle; this hands the client the same pipeline with our texture.
     * Called on the client only.
     */
    @Override
    public void initializeClient(Consumer<IClientItemExtensions> consumer) {
        consumer.accept(new IClientItemExtensions() {
            private BlockEntityWithoutLevelRenderer renderer;

            @Override
            public BlockEntityWithoutLevelRenderer getCustomRenderer() {
                if (renderer == null) {
                    renderer = new HeavyShieldRenderer(Minecraft.getInstance().getEntityModels());
                }
                return renderer;
            }
        });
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
