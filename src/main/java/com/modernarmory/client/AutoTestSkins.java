package com.modernarmory.client;

import static com.modernarmory.client.AutoTest.*;

import com.modernarmory.ModernArmory;
import com.modernarmory.gun.GunSkins;
import com.modernarmory.item.GunItem;
import com.modernarmory.registry.ModDataComponents;
import java.util.HashSet;
import net.minecraft.client.Minecraft;
import net.minecraft.world.item.ItemStack;

/** Run with -Pscenario=skins. Exercise real server commands, component sync, icon caching and both cameras. */
final class AutoTestSkins {
    private record Sample(String gun, String finish) {}
    private static final Sample[] SAMPLES = {
            new Sample("deagle", ""), new Sample("deagle", "golden"), new Sample("deagle", "pearl"),
            new Sample("ak47", "golden"), new Sample("ak47", "wild_lotus"), new Sample("awm", "sun_dragon"),
            new Sample("usp", "neo_noir")
    };

    private static final Sample[][] EXTRA = {
            {new Sample("hk416", "asiimov"), new Sample("hk416", "spider_lily"),
             new Sample("hk416", "falak"), new Sample("hk416", "howl"),
             new Sample("ak47", "crane_flight"), new Sample("ak47", "autoexec"),
             new Sample("ak47", "vulcan"), new Sample("ak47", "case_hardened")},
            {new Sample("awm", "pearl"), new Sample("awm", "gungnir"), new Sample("awm", "desert_hydra"),
             new Sample("awm", "asiimov"), new Sample("awm", "wildfire"), new Sample("awm", "atheris"), new Sample("deagle", "blaze"),
             new Sample("ak47", "starlit_odyssey")},
            {new Sample("anaconda", "sakura"), new Sample("anaconda", "aristocrat"),
             new Sample("anaconda", "bladestorm"), new Sample("anaconda", "minima"),
             new Sample("anaconda", "fade"), new Sample("anaconda", "amber_fade"),
             new Sample("anaconda", "crazy_8"), new Sample("anaconda", "tango"), new Sample("anaconda", "blaze")},
            {new Sample("deagle", "heirloom"), new Sample("deagle", "kumicho_dragon"),
             new Sample("deagle", "conspiracy"), new Sample("deagle", "sunset_storm"), new Sample("deagle", "pilot"),
             new Sample("usp", "pearl"), new Sample("usp", "the_traitor")}
    };

    private static boolean passed;
    private static int pearl;
    private static Object icon;

    static void script() {
        at(20, () -> {
            passed = true;
            buildRange();
            cmd("gamemode creative");
            cmd("clear @s");
            for (var sample : SAMPLES) {
                String finish = sample.finish.isEmpty() ? "" : ",turtsarmory:gun_skin=\"" + sample.finish + "\"";
                cmd("give @s turtsarmory:" + sample.gun + "[turtsarmory:ammo=5" + finish + "]");
            }
            cmd("give @s turtsarmory:ak47[turtsarmory:gun_skin=\"golden\",turtsarmory:attachments={OPTIC:\"red_dot\"}]");
            cmd("give @s turtsarmory:usp[turtsarmory:gun_skin=\"golden\"]");
        });
        at(40, AutoTestSkins::checkStacks);
        at(47, () -> {
            var stack = Minecraft.getInstance().player.getInventory().getItem(2);
            check(stack.getItem() instanceof GunItem gun && shimmerHash(stack, gun) != pearl
                    && GunIcons.texture(gun, stack).equals(icon), "moving pearl, stable icon");
        });
        int next = photograph(50, SAMPLES, 1);
        for (var batch : EXTRA) {
            at(next, () -> {
                var mc = Minecraft.getInstance();
                mc.player.getInventory().selected = 0;
            });
            at(next + 4, () -> {
                cmd("clear @s");
                for (var s : batch) cmd("give @s turtsarmory:" + s.gun + "[turtsarmory:gun_skin=\"" + s.finish + "\"]");
            });
            at(next + 15, () -> {
                var inv = Minecraft.getInstance().player.getInventory();
                var icons = new HashSet<Object>();
                for (int i=0; i<batch.length; i++) {
                    var item = inv.getItem(i);
                    var sample = batch[i];
                    check(item.getItem() instanceof GunItem gun && sample.gun.equals(gun.gunId())
                            && sample.finish.equals(GunSkins.id(item)) && icons.add(GunIcons.texture(gun, item))
                            && Minecraft.getInstance().getResourceManager().getResource(ModernArmory.id(
                            "textures/item/skins/" + sample.finish + "/" + gun.modelId() + ".png")).isPresent(),
                            sample.toString());
                }
            });
            for (int i = 0; i < batch.length; i++) {
                if (!batch[i].finish.equals("pearl")) continue;
                int slot = i;
                at(next + 16, () -> {
                    var stack = Minecraft.getInstance().player.getInventory().getItem(slot);
                    pearl = stack.getItem() instanceof GunItem gun ? shimmerHash(stack, gun) : 0;
                });
                at(next + 23, () -> {
                    var stack = Minecraft.getInstance().player.getInventory().getItem(slot);
                    check(stack.getItem() instanceof GunItem gun && pearl != 0 && shimmerHash(stack, gun) != pearl,
                            "Printstream shimmer on " + batch[slot].gun);
                });
            }
            next = photograph(next + 17, batch, 0);
            if (batch == EXTRA[0]) {
                next = checkRolls(next);
            }
        }
        at(next, () -> {
            cmd("clear @s");
            for (String skin : new String[]{"", "pearl", "the_traitor", "neo_noir"}) {
                String finish = skin.isEmpty() ? "" : ",turtsarmory:gun_skin=\"" + skin + "\"";
                cmd("give @s turtsarmory:usp[turtsarmory:attachments={MUZZLE:\"suppressor_9mm\"}" + finish + "]");
            }
        });
        at(next + 14, () -> {
            var inv = Minecraft.getInstance().player.getInventory();
            var icons = new HashSet<Object>();
            for (int i = 0; i < 4; i++) {
                var fitted = inv.getItem(i);
                var bare = fitted.copy();
                bare.remove(ModDataComponents.ATTACHMENTS.get());
                check(fitted.getItem() instanceof GunItem gun
                        && com.modernarmory.attachment.GunStats.of(gun, fitted).suppressed()
                        && !com.modernarmory.attachment.GunStats.of(gun, bare).suppressed()
                        && GunSkins.id(bare).equals(GunSkins.id(fitted))
                        && icons.add(GunIcons.texture(gun, fitted)) && icons.add(GunIcons.texture(gun, bare)),
                        "USP suppressor on and off " + i);
            }
        });
        next = photograph(next + 16, new Sample[]{new Sample("usp_suppressed", "default"),
                new Sample("usp_suppressed", "pearl"), new Sample("usp_suppressed", "the_traitor"),
                new Sample("usp_suppressed", "neo_noir")}, 0);
        at(next, () -> {
            ModernArmory.LOGGER.info("[autotest] skins -> {}", passed ? "PASS" : "FAIL");
            finish();
        });
    }

    private static int photograph(int next, Sample[] samples, int first) {
        for (int i = first; i < samples.length; ++i) {
            int slot = i;
            String label = "skin_" + samples[i].finish + "_" + samples[i].gun;
            at(next, () -> {
                var mc = Minecraft.getInstance();
                mc.player.getInventory().selected = slot;
                look(180, 0);
                mc.player.setYHeadRot(180);
                mc.player.yHeadRotO = 180;
                mc.player.yBodyRot = mc.player.yBodyRotO = 180;
            });
            at(next + 36, () -> shot(label));
            at(next + 38, () -> {
                var mc = Minecraft.getInstance();
                cameraFromStand(e -> e.getY() < -58);
                mc.options.hideGui = true;
                mc.options.fov().set(30);
            });
            at(next + 47, () -> shot(label + "_side"));
            at(next + 49, () -> {
                var mc = Minecraft.getInstance();
                mc.setCameraEntity(mc.player);
                mc.options.hideGui = false;
                mc.options.fov().set(70);
            });
            next += 52;
        }
        return next;
    }

    private static int shimmerHash(ItemStack stack, GunItem gun) {
        String path = GunFinishTexture.path(stack, gun.modelId());
        var texture = Minecraft.getInstance().getTextureManager().getTexture(ModernArmory.id("textures/item/" + path + ".png"));
        if (!(texture instanceof net.minecraft.client.renderer.texture.DynamicTexture dynamic)) return 0;
        var img = dynamic.getPixels();
        int hash = 0;
        for (int y=0; y<img.getHeight(); y+=31) for (int x=0; x<img.getWidth(); x+=31)
            hash = hash*31 + img.getPixelRGBA(x,y);
        return hash;
    }

    private static int checkRolls(int next) {
        at(next, () -> {
            var spec = GunSkins.finish("case_hardened");
            int blue = 0, gold = 0;
            for (int n=1; n<=spec.patterns(); n++) {
                if (!spec.gem(n).isEmpty()) {
                    var key = ModernArmory.id("textures/item/skins/case_hardened/ak47_" + n + ".png");
                    check(Minecraft.getInstance().getResourceManager().getResource(key).isPresent(), "gem texture #" + n);
                }
                if (spec.gem(n).equals("blue")) blue++;
                if (spec.gem(n).equals("gold")) gold++;
            }
            check(spec.patterns()==1000 && blue==10 && gold==10, "gem distribution");
            cmd("gunskin case_hardened 661");
        });
        at(next+10, () -> {
            var held = Minecraft.getInstance().player.getMainHandItem();
            check(GunSkins.pattern(held)==661 && GunSkins.gem(held).equals("blue"), "blue gem command");
            shot("skin_case_blue");
            cmd("gunskin case_hardened 420");
        });
        at(next+22, () -> {
            var held = Minecraft.getInstance().player.getMainHandItem();
            check(GunSkins.pattern(held)==420 && GunSkins.gem(held).equals("gold"), "gold gem command");
            shot("skin_case_gold");
            cmd("gunskin case_hardened 1001");
            cmd("gunskin pearl");
        });
        at(next+32, () -> {
            check(GunSkins.pattern(Minecraft.getInstance().player.getMainHandItem())==420, "invalid patterns rejected");
            cmd("gunskin clear");
        });
        at(next+42, () -> {
            var held = Minecraft.getInstance().player.getMainHandItem();
            check(GunSkins.id(held).isEmpty() && !held.has(ModDataComponents.GUN_PATTERN.get()), "clear");
            cmd("gunskin case_hardened");
        });
        at(next+52, () -> {
            var held = Minecraft.getInstance().player.getMainHandItem();
            check(held.has(ModDataComponents.GUN_PATTERN.get()) && GunSkins.pattern(held)>0, "random roll");
        });
        return next+55;
    }

    private static void checkStacks() {
        var mc = Minecraft.getInstance();
        var inv = mc.player.getInventory();
        var sprites = new HashSet<Object>();
        for (int i = 0; i < SAMPLES.length; ++i) {
            ItemStack stack = inv.getItem(i);
            var sample = SAMPLES[i];
            if (!(stack.getItem() instanceof GunItem gun)) {
                check(false, "missing " + sample);
                continue;
            }
            String path = GunFinishTexture.path(stack, gun.modelId());
            String base = sample.finish.isEmpty() ? gun.modelId() : "skins/" + sample.finish + "/" + gun.modelId();
            check(sample.gun.equals(gun.gunId()) && sample.finish.equals(GunSkins.id(stack))
                    && path.startsWith(base) && gun.ammo(stack) == 5
                    && mc.getResourceManager().getResource(ModernArmory.id("textures/item/" + base + ".png")).isPresent()
                    && !stack.getHoverName().getString().contains("skin.turtsarmory."), sample.toString());
            var texture = GunIcons.texture(gun, stack);
            check(sprites.add(texture), "unique icon " + sample);
            if (i == 2) {
                pearl = shimmerHash(stack, gun);
                icon = texture;
            }
        }
        ItemStack attached = inv.getItem(7).copy();
        check(attached.getItem() instanceof GunItem gun && sprites.add(GunIcons.texture(gun, attached)),
                "fitted sight changes icon");
        ItemStack before = attached.copy();
        check(!GunSkins.apply(attached, "pearl") && GunSkins.apply(attached, "wild_lotus")
                && GunSkins.apply(attached, "") && !attached.has(ModDataComponents.GUN_SKIN.get())
                && GunSkins.apply(attached, "golden") && ItemStack.isSameItemSameComponents(before, attached),
                "reject wrong finish and preserve attachments");
        ItemStack wrong = inv.getItem(8);
        check(wrong.getItem() instanceof GunItem gun && GunSkins.id(wrong).isEmpty()
                && GunFinishTexture.path(wrong, gun.modelId()).equals(gun.modelId()), "invalid finish falls back");
    }

    private static void check(boolean ok, String label) {
        passed &= ok;
        ModernArmory.LOGGER.info("[autotest] skin {} -> {}", label, ok ? "PASS" : "FAIL");
    }

    private AutoTestSkins() {}
}
