"""HK416 finishes drawn by eye from Turt's two supplied rifle views.

The design coordinates are (z, y) in HK416 model units, muzzle at the left.
Each side uses the same drawing, even where the bolt interrupts the receiver.
"""
from math import sin

from PIL import Image, ImageDraw

from gun_skins import export


SCALE = 32


def xy(z, y):
    return round((z+17)*SCALE), round((10-y)*SCALE)


class Art:
    def __init__(self):
        self.sheet = Image.new("RGBA", (29*SCALE, 13*SCALE))
        self.draw = ImageDraw.Draw(self.sheet)

    def shape(self, color, *points):
        self.draw.polygon([xy(*p) for p in points], color)

    def line(self, color, width, *points):
        self.draw.line([xy(*p) for p in points], color, width, joint="curve")

    def dot(self, color, z, y, radius):
        self.draw.ellipse((xy(z-radius, y+radius), xy(z+radius, y-radius)), color)

    def metallic(self, z, y):
        """Small recessed screw with a slot and a reflected edge."""
        self.dot("#969696", z, y-.02, .11)
        self.dot("#211f21", z, y, .1)
        self.dot("#545255", z, y, .06)
        self.line("#191819", 1, (z-.04,y-.04), (z+.04,y+.04))

    def at(self, z, y):
        r, g, b, a = self.sheet.getpixel(xy(z, y))
        return (r, g, b) if a else None


def dragon():
    a = Art()
    shape, line = a.shape, a.line
    coal, shadow, rust = "#180e12", "#4e1716", "#93221a"
    red, hot, amber, cream = "#db2a15", "#ff5118", "#ff9b32", "#fff3c0"

    # The long jaw sits entirely on the magazine well. Project the mane
    # onto the wider receiver and the exposed side of the bolt.
    def place(x,y):
        return (-4+(x-40)/175 if x <= 390 else -2+(x-390)/139, 6.95-(y-154)*.009)
    def fill(c,*pts):
        shape(c, *(place(*p) for p in pts))
    def stroke(c,w,*pts):
        line(c,w,*(place(*p) for p in pts))
    def tuft(c,x,y,w,h,r):
        # Split the tip and give each lock a hooked silhouette.
        fill(c,(x,y),(x+w*.27,y+h*.4-r),(x+w*.56,y+h*.48-r*.42),
             (x+w*.76,y+h*.62-r*.5),(x+w,y+h),
             (x+w*.67,y+h*.65+r*.21),(x+w*.78,y+h*.86+r*.23),
             (x+w*.57,y+h*.58+r*.23),(x+w*.12,y+h*.4+r))
    # Broad flame shapes trail toward the charging handle.
    fill(rust,(241,387),(374,285),(473,245),(532,192),(517,216),
         (620,189),(601,206),(709,200),(891,234),(953,269),(931,350),
         (897,327),(955,422),(845,414),(921,523),(795,482),(858,555),
         (710,471),(505,472),(373,527),(275,439))
    fill(red,(270,379),(376,271),(520,223),(504,242),(604,181),
         (581,214),(731,214),(878,259),(823,274),(941,285),(864,316),
         (704,323),(853,396),(767,368),(877,482),(763,445),(821,525),
         (674,440),(504,461),(384,496),(310,445))
    for x,y,w,h,r in [(267,359,277,-133,47),(352,314,218,-79,31),
                        (403,329,302,-121,33),(427,358,276,-91,40),
                        (527,262,235,-29,30),(413,421,338,-96,38),
                        (390,452,286,-38,32),(567,374,303,70,44),
                        (573,381,277,154,33),(721,360,204,128,27),
                        (640,235,226,27,21),(688,305,154,-36,15)]:
        tuft(hot,x,y,w,h,r)
        tuft(amber,x,y,w*.93,h*.91,r*.57)
        if x < 460:
            tuft(cream,x,y,w*.72,h*.76,r*.26)
    # Dark negative space between the long snout and the vertical mandible.
    fill(shadow,(119,515),(278,440),(331,412),(372,536),(355,679),
         (319,650),(267,569),(221,527))
    fill("#341617",(137,517),(249,465),(321,421),(348,527),
         (339,635),(298,604),(262,514))
    # Mandible with a continuous bone edge and a hook at the chin.
    fill(cream,(310,430),(354,415),(474,436),(401,549),(380,609),
         (365,664),(337,676),(308,661),(299,633),(334,645),(339,543),
         (356,491))
    fill(red,(323,434),(365,423),(438,464),(383,550),(357,655),
         (340,666),(313,650),(344,653),(353,511))
    fill(amber,(370,516),(406,510),(381,553),(368,631),(349,660),
         (356,628),(351,548))
    for i in range(7):
        x,y = 345-2*i,503+i*21
        fill(cream,(x+23,y-7),(x-9,y+4),(x-3,y+16),(x+16,y+24))
        fill(hot,(x+17,y),(x+1,y+7),(x+13,y+19))
    for x,y,w,h in [(346,474,190,-103),(355,508,218,-97),
                     (367,563,200,-76),(364,603,99,-115),
                     (439,485,185,-111),(475,392,236,-94)]:
        tuft(hot,x,y,w,h,22)
        tuft(cream,x,y,w*.85,h*.9,13)
    fill(cream,(308,440),(334,399),(385,410),(439,444),(393,485),
         (402,518),(361,467),(341,468))
    fill(coal,(323,436),(340,409),(372,417),(382,440),(353,430),(339,451))
    # Jagged crimson skull, white ridge and hooked maxillary teeth.
    fill(cream,(104,503),(118,463),(137,440),(193,418),(247,349),
         (320,322),(385,373),(336,414),(301,435),(267,471),(243,478),
         (216,484),(153,501))
    fill(hot,(112,492),(149,448),(196,426),(257,353),(324,343),
         (384,378),(340,394),(297,432),(283,459),(246,461),(175,481))
    fill(red,(158,461),(212,424),(232,431),(262,375),(295,381),
         (327,345),(315,393),(284,409),(261,447),(201,463))
    for x,y,w,h in [(107,486,34,52),(128,484,43,50),(163,480,27,23),
                     (188,475,27,22),(213,469,25,20),(234,464,28,47),
                     (257,455,29,18)]:
        fill(cream,(x,y),(x+4,y+h*.61),(x+w,y+h),
             (x+w*.67,y+h*.44),(x+w,y-4))
        fill(amber,(x+6,y),(x+10,y+h*.54),(x+w*.79,y+h*.81),(x+w*.55,y))
    fill(coal,(118,452),(137,443),(146,455),(134,476),(135,456))
    stroke(amber,2,(166,465),(184,445),(201,436),(224,417))
    stroke(cream,2,(156,469),(195,438),(228,401),(255,366))
    stroke(cream,2,(249,460),(257,437),(282,410),(314,385),(314,365))
    fill(shadow,(244,411),(255,380),(282,369),(278,400),(255,422))
    fill(coal,(239,414),(249,385),(288,367),(278,397))
    fill("#ffffff",(248,407),(257,388),(278,376),(270,394),(261,402))
    stroke(cream,2,(109,483),(113,510),(139,536))
    stroke(cream,2,(134,483),(144,516),(171,534))
    stroke(cream,2,(238,420),(246,384),(267,362),(304,346))
    stroke(amber,2,(240,415),(262,426),(268,437))
    stroke(cream,2,(293,388),(318,375),(358,383),(388,378))
    stroke(cream,2,(291,426),(322,402),(357,406))
    for x,y,w,h in [(284,319,178,-59),(337,326,191,-91),(376,361,235,-94),
                    (438,393,170,-92),(446,464,163,-36),(482,385,156,-44),
                    (557,431,161,19),(582,440,164,40),(613,406,151,22)]:
        tuft(cream if x < 450 else amber,x,y,w,h,6)
    a.dot(coal,*place(390,480),.08)
    a.dot(red,*place(674,371),.08)

    # Torn lacquer on the fore-end, stock and magazine.
    for x,y,w,h in [(-10.85,4.47,1.52,1.83), (-9.58,4.46,1.16,2.28),
                    (-8.05,4.62,1.62,2.12), (-6.3,4.92,.67,1.69),
                    (-4.12,5.87,.96,1.03), (5.04,6.56,1.31,-1.53),
                    (6.54,6.63,1.65,-1.83), (8.17,6.68,.92,-1.67),
                    (7.6,2.53,1.94,1.65), (-4.2,-1.49,1.44,3.24),
                    (-3.58,-1.93,1.64,3.51), (-2.81,-2.03,.78,2.29)]:
        def slash(color, pts):
            shape(color, *((x+w*p,y+h*q) for p,q in pts))
        slash("#911f19", [(0,0),(.12,.32),(.5,.55),(.4,.64),(.88,1),
                           (1,.97),(.69,.54),(.27,.27),(.6,.72)])
        slash("#ed3722", [(0,0),(.19,.37),(.54,.53),(.48,.78),(.98,1),
                           (.59,.67),(.66,.52),(.29,.32)])
        slash("#ff7241", [(.14,.2),(.68,.57),(.31,.35)])
    return a


def coords(cube, face, i, j, w, h):
    _, y0, z0 = cube.origin
    _, sy, sz = cube.size
    u, v = (i+.5)/w, (j+.5)/h
    z = z0+sz*{"west": u, "east": 1-u, "north": 0, "south": 1, "up": v, "down": 1-v}[face]
    y = y0+sy*(1 if face == "up" else 0 if face == "down" else 1-v)
    return z, y


def tone(rgb, value):
    return tuple(max(0, min(255, round(c+value))) for c in rgb)


def howl():
    drawing = dragon()

    def paint(bone, cube, face, i, j, w, h, base):
        if bone.startswith("att_") or bone in ("trigger", "front_sight", "charging_handle"):
            return None
        z, y = coords(cube, face, i, j, w, h)
        fleck = ((i*23+j*59+i*j*7)%13)-6
        if face in ("east", "west"):
            art = drawing.at(z,y)
            if art:
                return tone(art, fleck)
        if bone == "muzzle_default":
            return (183,34,24) if -14.85 < z < -14.3 else None
        if bone == "barrel":
            return (202,35,22) if z < -12.7 else None
        if bone == "rear_sight":
            return (241,65,23) if y > 8.4 and face in ("east","west") else None
        if bone == "grip" or (bone == "stock_default" and z < 5):
            return tone((151,29,21), fleck + 17*sin(z*3.14))
        if cube.material == "rubber":
            return None
        if face == "up" or y > 6.85:
            return (202,32,23) if -8.1 < z < 2 or 5 < z < 6 else None
        if bone == "magazine_default":
            groove = -18 if (z*3)%1 < .26 else 0
            return tone((87,52,46), fleck+groove+6*sin(7*z+y*4))
        if bone == "handguard" and cube.origin[1] == 3.75:
            return None
        groove = -9 if bone == "handguard" and (z*1.37)%1 < .06 else 0
        warm = max(0, 1-abs(z+2)/4)
        return tone((50+33*warm,45-8*warm,44-12*warm),
                    fleck + groove + 7*sin(4*z-3*y) + 3*sin(11*z+4*y))
    return paint


def asiimov():
    a = Art()
    orange, black, gray = "#ff6416", "#29272a", "#a29d94"
    chalk, carbon, tangerine = (242,244,232), (42,41,43), (255,98,17)
    # White enameled panels. The black triangles and little orange registration
    # tabs use the same slant as the diagonal across the top of the receiver.
    a.shape(orange, (-.56,7.2), (.18,7.2), (.18,6.04), (-.56,5.06),
            (-1.24,5.06), (-.56,6.06))
    a.shape(black, (-.28,5.06), (.77,5.06), (.27,4.47))
    a.shape(black, (-4,5.11), (-4,2), (-2.63,2))
    a.line(gray, 2, (-3.83,5.11), (-2.46,2))
    a.line(gray, 2, (-1.98,4.2), (-1.98,2.11))
    a.shape(orange, (-3.3,5.06), (-1.4,5.06), (-1.72,4.66), (-2.79,4.66))
    a.line(gray, 2, (-3.57,5.88), (-3.4,5.69), (-1.43,5.69), (-1.26,5.87))
    a.line(black, 3, (-3.94,2.05), (-2.04,2.05))
    a.line(black, 4, (-1.03,4.62), (-.56,4.62))
    a.line(gray, 1, (.62,4.12), (1.57,5.22), (1.57,5.93))
    a.line(gray, 1, (-3.72,6.3), (-3.38,6.66), (-.8,6.66))
    a.line(gray, 1, (-3.12,2.84), (-2.19,2.84))
    a.line(gray, 1, (-3.05,2.7), (-2.56,2.7))
    for i in range(5):
        x = -3.1 + .15*i
        a.line(black, 2, (x,4.19), (x+.13,4.44))
    for x,y in ((-3.8,6.59), (-2.17,2.24), (-2.11,4.88), (-.25,4.28),
                (1.54,4.32), (1.76,6.76), (5.26,4.77)):
        a.metallic(x,y)
    # Split chevrons on the stock and magazine.
    for x,y in ((-3.4,-.37),(6.29,5.48)):
        a.shape(orange,(x,y),(x+.5,y+.24),(x+.24,y-.24))
        a.shape(orange,(x+.48,y-.24),(x+.75,y+.24),(x+1.07,y+.24),(x+.8,y-.24))
        a.shape(black,(x+.96,y-.24),(x+1.22,y+.24),(x+1.98,y+.24),(x+1.71,y-.24))
        a.line(black,1,(x+.09,y-.42),(x+.71,y-.42))
        a.line(orange,2,(x+.84,y-.42),(x+1.16,y-.42))
    a.line(black, 2, (-3.71,1.94), (-3.71,-1.63))
    a.shape(black,(5.13,6.5),(5.38,6.5),(6.62,4.5),(6.39,4.5))
    a.shape(orange,(8.09,3.9),(9.65,3.9),(9.65,3.04),(8.64,3.04))
    a.shape(black,(6.5,3.89),(7.2,3.89),(8.23,2.5),(7.51,2.5))

    def paint(bone, cube, face, i, j, w, h, base):
        if bone.startswith("att_") or bone in ("trigger","grip","charging_handle"):
            return None
        z, y = coords(cube, face, i, j, w, h)
        fleck = ((i*23+j*59+i*j*7)%7)-3
        if face in ("east","west"):
            art = a.at(z, y)
            if art:
                return tone(art, fleck)
        color = chalk
        if bone == "stock_default":
            if z < 5 or cube.material == "rubber" or y < 4.26:
                color = carbon
            elif z > 7.94 + (y-5.4)*.18:
                color = tangerine
        elif bone == "handguard":
            if cube.origin[1] in (6.5,3.75) or z < -9.84:
                color = carbon
            elif z < -9 or z > -4.27:
                color = tangerine
            if (z*1.28)%1 < .045 and cube.origin[1] == 4.25:
                fleck -= 54
        elif bone == "front_sight":
            if cube.origin[1] == 7.5 and cube.size[0] < .5:
                color = carbon
        elif bone in ("barrel","muzzle_default"):
            if -13.69 < z < -13.58 or -14.21 < z < -14.12 or z > -12.67 or z < -15.55:
                color = carbon
        elif bone == "rear_sight":
            color = tangerine if y < 7.7 or y > 8.53 else carbon
        elif bone == "receiver":
            if y < 3.05 and z > -2 or cube.material == "barrel_steel":
                color = carbon
            elif y > 6.84 or -.56 < z < .18 and y > 6.04:
                color = tangerine
        elif bone == "magazine_default":
            if y < -1.54:
                color = tangerine
            elif (z*2)%1 < .12:
                fleck -= 32
        if face == "down":
            fleck -= 25
        elif face in ("west", "east") and j in (0,h-1):
            fleck -= 26
        return tone(color, fleck)
    return paint


if __name__ == "__main__":
    export("hk416", "howl", howl(), scale=SCALE)
    export("hk416", "asiimov", asiimov(), scale=SCALE)
