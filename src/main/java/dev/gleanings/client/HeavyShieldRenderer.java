package dev.gleanings.client;

import com.mojang.blaze3d.vertex.PoseStack;
import com.mojang.blaze3d.vertex.VertexConsumer;
import net.minecraft.client.Minecraft;
import net.minecraft.client.model.ShieldModel;
import net.minecraft.client.model.geom.EntityModelSet;
import net.minecraft.client.model.geom.ModelLayers;
import net.minecraft.client.renderer.BlockEntityWithoutLevelRenderer;
import net.minecraft.client.renderer.MultiBufferSource;
import net.minecraft.client.renderer.entity.ItemRenderer;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.world.item.ItemDisplayContext;
import net.minecraft.world.item.ItemStack;

/**
 * Draws the heavy shield with vanilla's own shield model, only with our texture.
 *
 * This replaces the hand-written `elements` model, which could not be made to sit
 * on the arm: vanilla's shield is not an item model at all, it is
 * `builtin/entity` plus this renderer, and that renderer is what supplies the arm
 * attachment, the offhand angle and the blocking pose. Approximating it with boxes
 * produced a plate that floated beside the player and filled the screen in first
 * person.
 *
 * The model is baked from ModelLayers.SHIELD, so the geometry is literally
 * vanilla's - only the texture differs.
 */
public class HeavyShieldRenderer extends BlockEntityWithoutLevelRenderer {

    public static final ResourceLocation TEXTURE = ResourceLocation.fromNamespaceAndPath(
            "gleanings", "textures/entity/shield/heavy_shield_base.png");

    private ShieldModel model;

    public HeavyShieldRenderer(EntityModelSet models) {
        super(Minecraft.getInstance().getBlockEntityRenderDispatcher(), models);
        this.model = new ShieldModel(models.bakeLayer(ModelLayers.SHIELD));
    }

    @Override
    public void renderByItem(ItemStack stack, ItemDisplayContext context, PoseStack pose,
                             MultiBufferSource buffers, int light, int overlay) {
        pose.pushPose();
        // vanilla flips the shield model before drawing it; without this it renders
        // inside-out and upside down
        pose.scale(1.0F, -1.0F, -1.0F);
        VertexConsumer consumer = ItemRenderer.getFoilBufferDirect(
                buffers, this.model.renderType(TEXTURE), true, stack.hasFoil());
        this.model.handle().render(pose, consumer, light, overlay);
        this.model.renderToBuffer(pose, consumer, light, overlay);
        pose.popPose();
    }
}
