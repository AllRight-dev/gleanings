package dev.gleanings.item;

import net.minecraft.ChatFormatting;
import net.minecraft.core.Holder;
import net.minecraft.network.chat.Component;
import net.minecraft.world.item.ArmorItem;
import net.minecraft.world.item.ArmorMaterial;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.item.TooltipFlag;

import java.util.List;

/**
 * Mining helmet: an armour item so it draws on the player's head, with a lamp baked
 * into the layer texture. The light itself is placed by MiningHelmetLight.
 */
public class MiningHelmetItem extends ArmorItem {

    public MiningHelmetItem(Holder<ArmorMaterial> material, Properties properties) {
        super(material, ArmorItem.Type.HELMET, properties);
    }

    @Override
    public void appendHoverText(ItemStack stack, TooltipContext context,
                                List<Component> tooltip, TooltipFlag flag) {
        tooltip.add(Component.translatable("tooltip.gleanings.mining_helmet")
                .withStyle(ChatFormatting.GRAY));
    }
}
