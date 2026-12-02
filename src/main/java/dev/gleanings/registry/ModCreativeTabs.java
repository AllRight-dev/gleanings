package dev.gleanings.registry;

import dev.gleanings.Gleanings;
import net.minecraft.core.registries.Registries;
import net.minecraft.network.chat.Component;
import net.minecraft.world.item.CreativeModeTab;
import net.minecraft.world.item.ItemStack;
import net.neoforged.neoforge.registries.DeferredHolder;
import net.neoforged.neoforge.registries.DeferredRegister;

/**
 * The mod's own creative tab.
 *
 * Items used to be spread across the vanilla tabs, which made them look like they
 * had always been there but also made them impossible to find as a set - and a
 * player browsing Combat had no way to know the boots and the shield belonged to
 * the same mod. One tab, ordered by use: materials, then the weapons, then the gear.
 */
public final class ModCreativeTabs {

    public static final DeferredRegister<CreativeModeTab> TABS =
            DeferredRegister.create(Registries.CREATIVE_MODE_TAB, Gleanings.MODID);

    public static final DeferredHolder<CreativeModeTab, CreativeModeTab> MAIN = TABS.register("main",
            () -> CreativeModeTab.builder()
                    .title(Component.translatable("itemGroup.gleanings"))
                    .icon(() -> new ItemStack(ModItems.RESONANCE_CORE.get()))
                    .displayItems((params, output) -> {
                        // materials
                        output.accept(ModItems.WASHED_ROTTEN_FLESH.get());
                        output.accept(ModItems.RESONANCE_CORE.get());
                        output.accept(ModItems.RESONANCE_DREGS.get());
                        output.accept(ModItems.RESONANCE_STRING.get());
                        output.accept(ModBlocks.HEAVY_CORE_ITEM.get());

                        // tools and weapons
                        output.accept(ModItems.RESONANCE_TOME.get());
                        output.accept(ModItems.RESONANCE_BOW.get());
                        output.accept(ModItems.HEAVY_SHIELD.get());

                        // worn gear, in slot order
                        output.accept(ModItems.MINING_HELMET.get());
                        output.accept(ModItems.EARPLUGS.get());
                        output.accept(ModItems.WINGED_BOOTS.get());

                        // blocks
                        output.accept(ModBlocks.HEAVY_DEEPSLATE_ITEM.get());
                    })
                    .build());

    private ModCreativeTabs() {
    }
}
