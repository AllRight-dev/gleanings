package dev.gleanings.registry;

import dev.gleanings.Gleanings;
import net.minecraft.core.registries.Registries;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.sounds.SoundEvents;
import net.minecraft.world.item.ArmorItem;
import net.minecraft.world.item.ArmorMaterial;
import net.minecraft.world.item.Items;
import net.minecraft.world.item.crafting.Ingredient;
import net.neoforged.neoforge.registries.DeferredHolder;
import net.neoforged.neoforge.registries.DeferredRegister;

import java.util.List;
import java.util.Map;

/**
 * One shared armour material for the helmet and the boots.
 *
 * Both pieces are deliberately weak (1 point each, iron boots give 2): the gear is
 * a tool, and its cost is the slot. The point of registering a material at all is
 * rendering - only an ArmorItem draws on the player model, and an ArmorItem needs a
 * material to know which layer texture to use.
 */
public final class ModArmorMaterials {

    public static final DeferredRegister<ArmorMaterial> ARMOR_MATERIALS =
            DeferredRegister.create(Registries.ARMOR_MATERIAL, Gleanings.MODID);

    public static final DeferredHolder<ArmorMaterial, ArmorMaterial> GEAR =
            ARMOR_MATERIALS.register("gear", () -> new ArmorMaterial(
                    Map.of(
                            ArmorItem.Type.HELMET, 1,
                            ArmorItem.Type.BOOTS, 1
                    ),
                    12,                                   // enchantability: leather-ish
                    SoundEvents.ARMOR_EQUIP_LEATHER,
                    () -> Ingredient.of(Items.LEATHER),
                    List.of(new ArmorMaterial.Layer(
                            ResourceLocation.fromNamespaceAndPath(Gleanings.MODID, "gear"))),
                    0.0F,                                 // toughness
                    0.0F                                  // knockback resistance
            ));

    private ModArmorMaterials() {
    }
}
