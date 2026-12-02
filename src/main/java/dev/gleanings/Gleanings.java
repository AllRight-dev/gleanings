package dev.gleanings;

import dev.gleanings.registry.ModArmorMaterials;
import dev.gleanings.registry.ModBlocks;
import dev.gleanings.registry.ModCreativeTabs;
import dev.gleanings.registry.ModEffects;
import dev.gleanings.registry.ModItems;
import net.neoforged.bus.api.IEventBus;
import net.neoforged.fml.ModContainer;
import net.neoforged.fml.common.Mod;

@Mod(Gleanings.MODID)
public class Gleanings {
    public static final String MODID = "gleanings";

    public Gleanings(IEventBus modBus, ModContainer container) {
        ModItems.ITEMS.register(modBus);
        ModBlocks.BLOCKS.register(modBus);
        ModEffects.MOB_EFFECTS.register(modBus);
        ModArmorMaterials.ARMOR_MATERIALS.register(modBus);
        ModCreativeTabs.TABS.register(modBus);
    }
}
