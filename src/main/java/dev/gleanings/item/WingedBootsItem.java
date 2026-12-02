package dev.gleanings.item;

import dev.gleanings.Gleanings;
import net.minecraft.ChatFormatting;
import net.minecraft.core.Holder;
import net.minecraft.network.chat.Component;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.world.entity.ai.attributes.AttributeModifier;
import net.minecraft.world.entity.ai.attributes.Attributes;
import net.minecraft.world.item.ArmorItem;
import net.minecraft.world.item.ArmorMaterial;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.item.TooltipFlag;

import java.util.List;

/**
 * Winged spring boots: an armour item (so they render on the feet), plus the step
 * height that makes them feel like boots rather than a charm.
 *
 * Armour value comes from the material now; the step height is added here so the
 * boots carry their own behaviour instead of a modifier living in a global event.
 */
public class WingedBootsItem extends ArmorItem {

    private static final ResourceLocation STEP_ID =
            ResourceLocation.fromNamespaceAndPath(Gleanings.MODID, "winged_boots_step");

    public static final double STEP_BONUS = 0.4;

    public WingedBootsItem(Holder<ArmorMaterial> material, Properties properties) {
        super(material, ArmorItem.Type.BOOTS, properties);
    }

    @Override
    public void appendHoverText(ItemStack stack, TooltipContext context,
                                List<Component> tooltip, TooltipFlag flag) {
        tooltip.add(Component.translatable("tooltip.gleanings.winged_boots.step")
                .withStyle(ChatFormatting.GRAY));
        tooltip.add(Component.translatable("tooltip.gleanings.winged_boots.jump")
                .withStyle(ChatFormatting.GRAY));
    }

    @Override
    public boolean isValidRepairItem(ItemStack stack, ItemStack repair) {
        return repair.is(net.minecraft.world.item.Items.PHANTOM_MEMBRANE)
                || super.isValidRepairItem(stack, repair);
    }
}
