package com.modernarmory.gun;

import com.modernarmory.ModernArmory;
import com.modernarmory.item.GunItem;
import com.modernarmory.registry.ModDataComponents;
import com.mojang.brigadier.arguments.IntegerArgumentType;
import com.mojang.brigadier.arguments.StringArgumentType;
import com.mojang.brigadier.exceptions.CommandSyntaxException;

import net.minecraft.commands.CommandSourceStack;
import net.minecraft.commands.Commands;
import net.minecraft.commands.SharedSuggestionProvider;
import net.minecraft.network.chat.Component;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.world.item.ItemStack;
import net.neoforged.bus.api.SubscribeEvent;
import net.neoforged.fml.common.EventBusSubscriber;
import net.neoforged.neoforge.event.RegisterCommandsEvent;

/** Admin preview on the held gun: {@code /gunskin <finish> [pattern]} or {@code /gunskin clear}. */
@EventBusSubscriber(modid = ModernArmory.MODID)
public final class GunSkinCommand {
    @SubscribeEvent
    static void register(RegisterCommandsEvent event) {
        event.getDispatcher().register(Commands.literal("gunskin")
                .requires(Commands.hasPermission(Commands.LEVEL_GAMEMASTERS))
                .then(Commands.literal("clear").executes(ctx -> apply(ctx.getSource(), "", 0)))
                .then(Commands.argument("finish", StringArgumentType.word())
                        .suggests((ctx, builder) -> SharedSuggestionProvider.suggest(
                                GunSkins.options(ctx.getSource().getPlayerOrException().getMainHandItem()), builder))
                        .executes(ctx -> apply(ctx.getSource(), StringArgumentType.getString(ctx, "finish"), 0))
                        .then(Commands.argument("pattern", IntegerArgumentType.integer(1))
                                .executes(ctx -> apply(ctx.getSource(), StringArgumentType.getString(ctx, "finish"),
                                        IntegerArgumentType.getInteger(ctx, "pattern"))))));
    }

    private static int apply(CommandSourceStack source, String id, int pattern) throws CommandSyntaxException {
        ServerPlayer player = source.getPlayerOrException();
        ItemStack stack = player.getMainHandItem();
        if (!(stack.getItem() instanceof GunItem)) {
            source.sendFailure(Component.literal("Hold a gun in your main hand."));
            return 0;
        }
        if ("printstream".equals(id)) id = "pearl";
        // Zero means the optional argument was omitted. Reject bad rolls before changing the finish.
        if (pattern != 0) {
            GunSkins.Finish finish = GunSkins.finish(id);
            if (finish == null || !GunSkins.supports(stack, id)) {
                source.sendFailure(Component.literal("That finish isn't available for this gun."));
                return 0;
            }
            if (pattern < 1 || pattern > finish.patterns()) {
                source.sendFailure(Component.literal(finish.patterns() == 0 ? "This finish has no patterns."
                        : "Choose a pattern from 1 to " + finish.patterns() + "."));
                return 0;
            }
        }
        if (!GunSkins.apply(stack, id)) {
            source.sendFailure(Component.literal("That finish isn't available for this gun."));
            return 0;
        }
        if (pattern != 0) stack.set(ModDataComponents.GUN_PATTERN.get(), pattern);
        player.getInventory().setChanged();
        player.containerMenu.broadcastChanges();
        int number = GunSkins.pattern(stack);
        String result = id.isEmpty() ? "Finish cleared." : "Applied " + id + (number > 0 ? " #" + number : "") + ".";
        source.sendSuccess(() -> Component.literal(result), false);
        return 1;
    }

    private GunSkinCommand() {}
}
