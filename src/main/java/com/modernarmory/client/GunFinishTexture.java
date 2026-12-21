package com.modernarmory.client;

import com.modernarmory.ModernArmory;
import com.modernarmory.gun.GunSkins;
import com.mojang.blaze3d.platform.NativeImage;
import java.io.IOException;
import java.util.LinkedHashMap;
import net.minecraft.client.Minecraft;
import net.minecraft.client.renderer.texture.DynamicTexture;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.world.item.ItemStack;

/** Reuse a single animated texture per model. Only allocate rolled patterns that are actually visible. */
public final class GunFinishTexture {
    private static final int CACHE_SIZE = 12;
    private static final LinkedHashMap<String, Paint> CACHE = new LinkedHashMap<>(16, .75f, true);

    private record Paint(ResourceLocation id, DynamicTexture texture, Shimmer shimmer) {}

    public static String path(ItemStack stack, String modelId) {
        String id = GunSkins.id(stack);
        if (id.isEmpty()) return modelId;
        String base = "skins/" + id + "/" + modelId;
        var finish = GunSkins.finish(id);
        int number = GunSkins.pattern(stack);
        if (finish.frames() <= 1 && number == 0) return base;
        // The rare layouts are UV-baked individually by case_hardened.py.
        if (number > 0 && !finish.gem(number).isEmpty()) return base + "_" + number;
        String path = base + (number == 0 ? "_shimmer" : "_pattern_" + number);
        Minecraft mc = Minecraft.getInstance();
        if (mc.level == null) return base;
        var manager = mc.getTextureManager();
        Paint paint = CACHE.get(path);
        if (paint == null) {
            try {
                var key = ModernArmory.id("textures/item/" + path + ".png");
                NativeImage image = read(base);
                Shimmer shimmer = null;
                try {
                    if (number > 0) plate(image, id, number);
                    else shimmer = new Shimmer(image, base, finish.frames());
                } catch (IOException | RuntimeException e) {
                    image.close();
                    throw e;
                }
                var texture = new DynamicTexture(image);
                manager.register(key, texture);
                paint = new Paint(key, texture, shimmer);
                CACHE.put(path, paint);
                if (CACHE.size() > CACHE_SIZE) manager.release(CACHE.pollFirstEntry().getValue().id());
            } catch (IOException e) {
                ModernArmory.LOGGER.warn("Unavailable gun finish {}", path, e);
                return base;
            }
        }
        if (paint.shimmer() != null) {
            int frame = Math.floorMod(mc.level.getGameTime() / Math.max(1, finish.ticksPerFrame()), finish.frames());
            paint.shimmer().update(paint.texture(), frame);
        }
        return path;
    }

    static void clear() {
        var manager = Minecraft.getInstance().getTextureManager();
        CACHE.values().forEach(p -> manager.release(p.id()));
        CACHE.clear();
    }

    private static NativeImage read(String name) throws IOException {
        try (var stream = Minecraft.getInstance().getResourceManager()
                .open(ModernArmory.id("textures/item/" + name + ".png"))) {
            return NativeImage.read(stream);
        }
    }

    private static int rgb(NativeImage image, int x, int y) {
        int c = image.getPixelRGBA(x, y);
        return (c & 0xff00ff00) | (c >> 16 & 255) | ((c & 255) << 16);
    }

    private static int clamp(int c) {
        return Math.clamp(c, 0, 255);
    }

    private static void write(NativeImage image, int x, int y, int r, int g, int b) {
        image.setPixelRGBA(x, y, 0xff000000 | clamp(b) << 16 | clamp(g) << 8 | clamp(r));
    }

    /** The mapping's red and green encode coordinates on the supplied metal sheet, blue stores light. */
    private static void plate(NativeImage output, String id, int number) throws IOException {
        try (var map = read("skins/" + id + "/mapping"); var sheet = read("skins/" + id + "/pattern")) {
            if (map.getWidth() != output.getWidth() || map.getHeight() != output.getHeight())
                throw new IOException("Incompatible finish mapping");
            int dx = number * 47;
            int dy = number * 113 + number / sheet.getWidth() * 83;
            for (int y = 0; y < output.getHeight(); y++) {
                for (int x = 0; x < output.getWidth(); x++) {
                    int uv = rgb(map, x, y);
                    int light = uv & 255;
                    if (light == 0) continue;
                    int c = rgb(sheet, ((uv >> 16 & 255) + dx) % sheet.getWidth(),
                            ((uv >> 8 & 255) + dy) % sheet.getHeight());
                    int r = c >> 16 & 255, g = c >> 8 & 255, b = c & 255;
                    r += (r-g) >> 1;
                    b += (b-g) >> 1;
                    write(output, x, y, r * light / 145, g * light / 145, b * light / 145);
                }
            }
        }
    }

    /** A phase mask keeps printed ink dark. Store only the bright pixels that actually change. */
    private static final class Shimmer {
        final int[] positions, colors;
        final int[][] tint;
        int last = -1;

        Shimmer(NativeImage image, String base, int frames) throws IOException {
            try (var phase = read(base + "_phase")) {
                int w = image.getWidth(), h = image.getHeight();
                if (phase.getWidth() != w || phase.getHeight() != h)
                    throw new IOException("Incompatible phase mask");
                int count = 0;
                for (int y=0; y<h; y++) for (int x=0; x<w; x++) {
                    if ((rgb(phase,x,y) & 255) != 0) count++;
                }
                positions = new int[count];
                colors = new int[count];
                int i = 0;
                for (int y=0; y<h; y++) for (int x=0; x<w; x++) {
                    int offset = rgb(phase,x,y) & 255;
                    if (offset == 0) continue;
                    positions[i] = y*w+x;
                    colors[i++] = offset << 24 | (rgb(image,x,y) & 0xffffff);
                }
            }
            tint = new int[frames][256*3];
            for (int f=0; f<frames; f++) for (int j=1; j<256; j++) for (int c=0; c<3; c++) {
                double p = Math.TAU * ((j-1)/254.0 - (double)f/frames);
                double hue = c*Math.TAU/3;
                tint[f][j*3+c] = (int)(14*Math.cos(p+hue) + 42*Math.pow(Math.max(0, Math.cos(2*p+hue*.25)),12));
            }
        }

        void update(DynamicTexture texture, int frame) {
            if (frame == last) return;
            var image = texture.getPixels();
            if (image == null) return;
            int[] delta = tint[frame];
            int w = image.getWidth();
            for (int i=0; i<positions.length; i++) {
                int v = colors[i], k = (v >>> 24)*3, index = positions[i];
                write(image,index%w,index/w,(v>>16 & 255)+delta[k],(v>>8 & 255)+delta[k+1],(v & 255)+delta[k+2]);
            }
            texture.upload();
            last = frame;
        }
    }

    private GunFinishTexture() {}
}
