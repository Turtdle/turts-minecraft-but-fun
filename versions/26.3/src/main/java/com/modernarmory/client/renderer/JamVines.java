package com.modernarmory.client.renderer;

import com.google.gson.Gson;
import com.modernarmory.ModernArmory;
import com.modernarmory.registry.ModPlayerData;
import com.mojang.blaze3d.vertex.PoseStack;
import com.mojang.blaze3d.vertex.VertexConsumer;
import java.io.InputStreamReader;
import java.nio.charset.StandardCharsets;
import java.util.ArrayList;
import java.util.List;
import java.util.Map;
import java.util.concurrent.ConcurrentHashMap;
import net.minecraft.client.Minecraft;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.phys.Vec3;

/** A mesh in the gun's local root space. Bake paths once and sample their growth at render time. */
final class JamVines {
    private record Style(int grow, int unwind, String[] colors, Map<String,double[]> wraps) {}
    private record Shape(String family, double focus, double[][] stations) {
        double[] section(double z) {
            int i=1;
            while (i < stations.length-1 && stations[i][0]>z) ++i;
            double[] a=stations[i-1], b=stations[i];
            double t=Math.clamp((z-a[0])/(b[0]-a[0]),0,1);
            return new double[]{z,a[1]+(b[1]-a[1])*t,a[2]+(b[2]-a[2])*t,a[3]+(b[3]-a[3])*t};
        }
    }
    private static <T> T read(String file, Class<T> type) {
        try (var stream=ModernArmory.class.getResourceAsStream("/assets/"+ModernArmory.MODID+"/"+file)) {
            return new Gson().fromJson(new InputStreamReader(stream,StandardCharsets.UTF_8),type);
        } catch (Exception e) { throw new IllegalStateException("Invalid "+file,e); }
    }
    private static final class Models {
        static final Style STYLE=read("jam_vines.json",Style.class);
        static final com.google.gson.JsonObject SHAPES=read("jam_shapes.json",com.google.gson.JsonObject.class);
        static final Map<String,JamVines> CACHE=new ConcurrentHashMap<>();
    }

    record Frame(JamVines vines, float growth, float drying) {
        void draw(PoseStack.Pose pose, VertexConsumer out, int light, int overlay) {
            vines.draw(pose,out,light,overlay,growth,drying);
        }
    }

    static Frame frame(String model, Player owner, float partial) {
        if (owner==null || !owner.isAlive() || owner.isSpectator() || !ModPlayerData.jammed(owner)) return null;
        long now=owner.level().getGameTime();
        float remaining=owner.getData(ModPlayerData.JAM_UNTIL)-now-partial;
        Long start=owner.getExistingDataOrNull(ModPlayerData.JAM_START);
        float age=start==null ? Models.STYLE.grow : now-start+partial;
        float growth=Math.clamp(age/Models.STYLE.grow,0f,1f);
        float drying=Math.clamp(1-remaining/Models.STYLE.unwind,0f,1f);
        if (growth<=0 || !Models.SHAPES.has(model)) return null;
        return new Frame(Models.CACHE.computeIfAbsent(model,JamVines::new),growth,drying);
    }

    static Player owner(int id) {
        var level=Minecraft.getInstance().level;
        return level!=null && level.getEntity(id) instanceof Player p ? p : null;
    }

    private record Node(Vec3 center, Vec3 normal, Vec3[] ring, float at) {}
    private record Moss(Vec3 center, Vec3 normal, Vec3 across, double size, float at) {}
    private final List<Node[]> stems=new ArrayList<>();
    private final List<Moss> moss=new ArrayList<>();
    private final int[] palette=java.util.Arrays.stream(Models.STYLE.colors).mapToInt(s->Integer.parseInt(s,16)).toArray();

    private JamVines(String model) {
        Shape shape=new Gson().fromJson(Models.SHAPES.get(model),Shape.class);
        // Pitch, thickness, handedness and how far the counter-winding branch travels.
        double[] tune=Models.STYLE.wraps.get(shape.family);
        double rear=shape.stations[0][0], nose=shape.stations[shape.stations.length-1][0], span=rear-nose;
        double phase=(model.hashCode()&255)*.007-.9;
        double turns=Math.max(1.65,span/tune[0]);
        wind(shape,rear,nose,phase,turns*tune[2],tune[1],0,.93);
        // Two gnarled runners bridge the coils and fork over either shoulder of the receiver.
        wind(shape,rear,nose+span*.09,phase,0,tune[1]*.95,.02,.94);
        wind(shape,rear,nose+span*.21,phase+Math.PI,0,tune[1]*.84,.06,.88);
        // A second tendril binds the action. On a pump or belt feed it starts farther forward.
        double anchor=Math.clamp(shape.focus,rear-span*.68,rear-span*.18);
        double begin=Math.min(rear,anchor+span*.2);
        double end=Math.max(nose,begin-span*tune[3]);
        wind(shape,begin,end,phase+2.3,-tune[2]*(begin-end)/tune[0]*1.14,tune[1]*.74,.13,.83);
        if (shape.family.equals("belt") || shape.family.equals("sniper") || shape.family.equals("shotgun"))
            wind(shape,nose,nose+span*.28,phase-1,tune[2]*1.45,tune[1]*.64,.46,.95);
    }

    private static double rounded(double x) { return Math.copySign(Math.pow(Math.abs(x),.47),x); }

    private void wind(Shape shape,double from,double to,double phase,double turns,double width,double start,double finish) {
        boolean runner=turns==0;
        int count=runner ? (int)Math.ceil(Math.abs(from-to)*3.4) : (int)Math.ceil(Math.abs(turns)*22);
        Node[] nodes=new Node[count+1];
        for (int i=0;i<=count;i++) {
            double u=(double)i/count, z=from+(to-from)*u;
            double wave=Math.sin(u*9.5+phase)*.44+Math.sin(u*24+phase)*.17;
            double angle=phase+turns*u*Math.PI*2+wave;
            if (runner) {
                double spread=.57+wave+.17*Math.sin(z*2.5);
                angle=Math.cos(phase)>0 ? spread : Math.PI-spread;
            }
            double x=rounded(Math.cos(angle)), y=rounded(Math.sin(angle));
            double[] r=shape.section(z);
            double thick=width*(1.02+.17*Math.sin(z*2+phase)+.11*Math.sin(i*1.7))*Math.min(1,.10+(1-u)*(runner?3:9));
            double lift=thick*(runner?.86:.66);
            Vec3 surface=new Vec3(x*(r[2]+lift),r[1]+y*(r[3]+lift),z);
            Vec3 normal=new Vec3(x*x*x,y*y*y,0).normalize();
            Vec3 axis=new Vec3(-normal.y,normal.x,0);
            Vec3 across=runner ? axis : new Vec3(0,0,Math.signum(turns*(to-from))).subtract(axis.scale(.4)).normalize();
            Vec3[] ring=new Vec3[5];
            for (int j=0;j<5;j++) {
                double a=j*Math.PI*.4;
                ring[j]=surface.add(normal.scale(Math.cos(a)*thick)).add(across.scale(Math.sin(a)*thick*1.15));
            }
            float at=(float)(start+(finish-start)*u);
            nodes[i]=new Node(surface,normal,ring,at);
            // Uneven moss clumps growing out from the bark on either side. Leave the sights clear.
            if (i>2 && i<count-2 && Math.abs(x)>.70 && (runner ? i%9==3 : i%7==2)) {
                for (int j=-1;j<=1;j++) {
                    double size=thick*(j==0?1.12:.85)*(1+.26*Math.sin(i+j));
                    Vec3 center=surface.add(normal.scale(thick*.86)).add(across.scale(thick*j*.86))
                            .add(runner ? new Vec3(0,0,thick*j*1.15) : axis.scale(thick*j*.92));
                    moss.add(new Moss(center,normal,axis,size,at+.015f*Math.abs(j)));
                }
            }
        }
        stems.add(nodes);
    }

    private void draw(PoseStack.Pose pose, VertexConsumer out, int light, int overlay, float growth, float drying) {
        for (var stem:stems) {
            Node prev=stem[0];
            Vec3[] a=ring(prev,shrink(prev,drying));
            for (int i=1;i<stem.length;i++) {
                Node n=stem[i];
                if (growth<=prev.at) break;
                double radius=Math.clamp((growth-n.at)*20,0,1)*shrink(n,drying);
                Vec3[] b=ring(n,radius);
                if (growth<n.at) {
                    Vec3 end=prev.center.lerp(n.center,(growth-prev.at)/(n.at-prev.at));
                    java.util.Arrays.fill(b,end);
                }
                for (int j=0;j<5;j++) {
                    int k=(j+1)%5;
                    int shade=j==0?2:j==4?3:j==1?1:0;
                    if ((i*7+j*11)%13<2 && shade>0) shade--;
                    face(pose,out,light,overlay,dry(palette[shade],drying),n.normal,a[j],a[k],b[k],b[j]);
                }
                a=b;
                prev=n;
            }
        }
        for (Moss m:moss) {
            double scale=Math.clamp((growth-m.at)*11,0,1)*Math.clamp(1-drying*2.2,0,1);
            if (scale<=0) continue;
            double r=scale*m.size;
            Vec3 x=m.across.scale(r), z=new Vec3(0,0,r*.82);
            Vec3 a=m.center.subtract(x).subtract(z), b=m.center.add(x).subtract(z);
            Vec3 c=m.center.add(x).add(z), d=m.center.subtract(x).add(z);
            Vec3 lift=m.normal.scale(r*.65);
            Vec3 e=a.add(lift), f=b.add(lift), g=c.add(lift), h=d.add(lift);
            int green=dry(palette[5],drying);
            face(pose,out,light,overlay,green,m.normal,e,f,g,h);
            face(pose,out,light,overlay,palette[4],m.normal,a,b,f,e);
            face(pose,out,light,overlay,green,m.normal,b,c,g,f);
            face(pose,out,light,overlay,palette[4],m.normal,c,d,h,g);
            face(pose,out,light,overlay,green,m.normal,d,a,e,h);
            Vec3 patch=lift.scale(.035);
            face(pose,out,light,overlay,dry(palette[6],drying),m.normal,
                    e.add(patch),e.add(patch).add(x),e.add(patch).add(x).add(z),e.add(patch).add(z));
        }
    }

    private static double shrink(Node n,float dry) {
        return Math.clamp(1.5-dry*1.8-n.at*.52,0,1);
    }

    private int dry(int color,float t) {
        if (t==0) return color;
        int end=palette[7];
        return ((int)((color>>16)*(1-t)+(end>>16)*t)<<16)
                | ((int)(((color>>8)&255)*(1-t)+((end>>8)&255)*t)<<8)
                | (int)((color&255)*(1-t)+(end&255)*t);
    }

    private static Vec3[] ring(Node n,double scale) {
        if (scale==1) return n.ring;
        Vec3[] result=new Vec3[n.ring.length];
        for (int i=0;i<result.length;i++) result[i]=n.center.lerp(n.ring[i],scale);
        return result;
    }

    private static void face(PoseStack.Pose pose,VertexConsumer out,int light,int overlay,int color,
                             Vec3 normal,Vec3 a,Vec3 b,Vec3 c,Vec3 d) {
        vertex(pose,out,light,overlay,color,normal,a,0,0);
        vertex(pose,out,light,overlay,color,normal,b,1,0);
        vertex(pose,out,light,overlay,color,normal,c,1,1);
        vertex(pose,out,light,overlay,color,normal,d,0,1);
    }

    private static void vertex(PoseStack.Pose pose,VertexConsumer out,int light,int overlay,int color,
                               Vec3 n,Vec3 p,float u,float v) {
        out.addVertex(pose,(float)p.x/16,(float)p.y/16,(float)p.z/16)
                .setColor(color>>16,(color>>8)&255,color&255,255).setUv(u,v)
                .setOverlay(overlay).setLight(light).setNormal(pose,(float)n.x,(float)n.y,(float)n.z);
    }
}
