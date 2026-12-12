package com.modernarmory.block;

import com.modernarmory.gunsmith.GunsmithCraftMenu;
import com.modernarmory.gunsmith.GunsmithTableBlockEntity;
import com.modernarmory.menu.GunsmithMenu;
import com.modernarmory.registry.ModBlockEntities;

import net.minecraft.core.BlockPos;
import net.minecraft.network.chat.Component;
import net.minecraft.world.InteractionResult;
import net.minecraft.world.SimpleMenuProvider;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.inventory.ContainerLevelAccess;
import net.minecraft.world.level.Level;
import net.minecraft.world.level.block.Block;
import net.minecraft.world.level.block.EntityBlock;
import net.minecraft.world.level.block.entity.BlockEntity;
import net.minecraft.world.level.block.entity.BlockEntityTicker;
import net.minecraft.world.level.block.entity.BlockEntityType;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.phys.BlockHitResult;

/**
 * The Gunsmith Table, with two tabs: Craft (make guns and attachments from blueprints, gunsmith.GunsmithCraftMenu)
 * and Attachments (fit parts onto a gun, menu.GunsmithMenu). It opens on Craft. Its block entity keeps the
 * materials on the blueprint grid and the work done.
 */
public class GunsmithTableBlock extends Block implements EntityBlock {
    private static final Component TITLE = Component.translatable("container.turtsarmory.gunsmith");

    public GunsmithTableBlock(Properties properties) {
        super(properties);
    }

    @Override
    protected InteractionResult useWithoutItem(BlockState state, Level level, BlockPos pos, Player player, BlockHitResult hit) {
        if (!level.isClientSide) openCraft(player, level, pos);
        return InteractionResult.sidedSuccess(level.isClientSide);
    }

    /** Opens the Craft tab of the table at {@code pos}. */
    public static void openCraft(Player player, Level level, BlockPos pos) {
        if (level.getBlockEntity(pos) instanceof GunsmithTableBlockEntity table)
            player.openMenu(new SimpleMenuProvider((id, inv, p) -> new GunsmithCraftMenu(id, inv, table), TITLE));
    }

    /** Opens the Attachments tab of the table at {@code pos}. */
    public static void openAttachments(Player player, Level level, BlockPos pos) {
        player.openMenu(new SimpleMenuProvider((id, inv, p) -> new GunsmithMenu(id, inv, ContainerLevelAccess.create(level, pos)), TITLE));
    }

    @Override
    public BlockEntity newBlockEntity(BlockPos pos, BlockState state) {
        return new GunsmithTableBlockEntity(pos, state);
    }

    @Override
    @SuppressWarnings("unchecked")
    public <T extends BlockEntity> BlockEntityTicker<T> getTicker(Level level, BlockState state, BlockEntityType<T> type) {
        if (level.isClientSide || type != ModBlockEntities.GUNSMITH_TABLE.get()) return null;
        return (BlockEntityTicker<T>) (BlockEntityTicker<GunsmithTableBlockEntity>) GunsmithTableBlockEntity::serverTick;
    }

    @Override
    protected void onRemove(BlockState state, Level level, BlockPos pos, BlockState newState, boolean movedByPiston) {
        if (!state.is(newState.getBlock()) && level.getBlockEntity(pos) instanceof GunsmithTableBlockEntity table)
            table.dropContents(level, pos);
        super.onRemove(state, level, pos, newState, movedByPiston);
    }
}
