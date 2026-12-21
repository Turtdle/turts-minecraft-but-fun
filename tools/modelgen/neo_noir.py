"""Neo-Noir USP45. Run this file to bake the unsuppressed model and GUI sprites.

The slide and grip use two hand-drawn vector panels. Each panel is sampled
in the part's own coordinates so the grooves, release and raised grip plates
line up even though they have different atlas resolutions.
"""
from PIL import Image, ImageDraw, ImageFont

INK = "#171320"
BLACK = "#0d0b18"
PLUM = "#332033"
ROSE = "#f43e82"
PINK = "#ff62a7"
RUBY = "#b42869"
BLUE = "#52d9fa"
DEEP = "#495696"
LILAC = "#a380c3"
WHITE = "#dfedff"
SILVER = "#abbad7"
SCALE = 128  # 32 * 128 = 4096 px atlas
SS = 4


def artwork():
    # Coordinate system follows the supplied left profile. Only the pistol
    # is painted. Accessories retain their own metal and polymer materials.
    art = Image.new("RGB", (640 * SS, 450 * SS), INK)
    pen = ImageDraw.Draw(art)

    def point(x, y):
        return round((x-740)*SS), round((y-270)*SS)

    def path(color, width, *knots):
        # A pair is a corner, a sextuplet continues the path as a cubic.
        pts = [point(*knots[0])]
        x, y = knots[0]
        for k in knots[1:]:
            if len(k) == 2:
                pts.append(point(*k))
                x, y = k
            else:
                a, b, c, d, e, f = k
                for n in range(1, 33):
                    t = n/32
                    q = 1-t
                    pts.append(point(q**3*x + 3*q*q*t*a + 3*q*t*t*c + t**3*e,
                                     q**3*y + 3*q*q*t*b + 3*q*t*t*d + t**3*f))
                x, y = e, f
        if width:
            pen.line(pts, color, round(width*SS), joint='curve')
        else:
            pen.polygon(pts, color)

    def oval(x, y, r, color, ry=None):
        ry = ry or r
        pen.ellipse([point(x-r,y-ry),point(x+r,y+ry)], color)

    # The ice-blue enamel above the slide melts into a black ink silhouette.
    path(WHITE, 0, (758,285),(1328,285),(1338,424),(1321,424),
         (1314,360,1305,313,1262,300),(1241,300),(1203,293),(1165,300),
         (1144,310),(1128,307),(1113,330),(1105,312),(1072,301),
         (1090,312),(1094,327),(1059,300,1037,313,1018,327),
         (1006,321),(1002,307),(970,323),(927,350),(897,358),
         (882,347),(864,343),(846,352),(825,340),(770,324))
    path(SILVER, 0, (774,315),(788,307),(811,305),(838,320),
         (863,316),(888,327),(930,318),(883,341),(857,333),(822,337),(775,325))
    path(INK, 0, (805,289),(910,289),(922,314),(899,318),(880,315),
         (881,321),(868,316),(854,317),(825,305),(787,305))
    path(INK, 1.3, (912,291),(926,313))
    path(BLUE, 0, (897,293),(905,293),(912,306),(904,306))
    pen.text(point(837,294), "USP  NOIR", fill=BLUE,
             font=ImageFont.load_default(size=12*SS))
    # Collar folds and two diagonal slashes over the forward rail.
    path(BLACK, 2, (771,323),(798,302,830,314,851,336))
    path(ROSE, 0, (772,324),(797,325),(817,331),(808,339),(773,334))
    path(RUBY, 0, (776,344),(805,345),(816,352),(802,349))
    path(PINK, 0, (818,341),(824,328),(840,319),(835,330),(859,335),
         (845,340),(838,340),(837,349),(826,345))
    path(INK, 2.5, (799,339),(826,318))
    path(BLACK, 3, (846,338),(855,331),(883,336),(897,328))
    path(BLACK, 2, (877,338),(887,318),(902,332))
    path(RUBY, 0, (825,388),(840,379),(847,360),(841,359),(845,350),
         (868,349),(863,357),(855,368),(847,393))
    path(PINK, 0, (848,366),(851,354),(856,354))
    path(BLACK, 3, (783,357),(835,367),(847,373),(836,389))
    path(DEEP, 0, (825,399),(840,403),(840,442),(826,443))
    path(INK, 0, (845,437),(845,405),(877,335),(884,342),
         (909,319),(983,304),(908,348),(870,410),(868,439))
    path(RUBY, 0, (846,407),(879,344),(892,352),(867,407))
    path(PINK, 0, (862,379),(877,346),(891,350),(883,358))
    path(DEEP, 0, (847,407),(867,407),(866,442),(847,442))
    path(LILAC, 0, (875,347),(901,325),(933,321),(903,334),(891,353))
    path(ROSE, 0, (889,354),(909,336),(938,328),(910,345),(898,355))
    path(RUBY, 0, (896,355),(932,365),(942,374),(910,366),(936,379))
    path(PINK, 0, (916,356),(946,328),(971,317),(957,334),(939,345),(942,337))
    path(INK, 0, (978,290),(1011,296),(1075,292),(1076,303),(981,306))
    path(LILAC, 0, (995,333),(1005,306),(1014,304),(1003,327))
    path(ROSE, 0, (1014,343),(1027,323),(1053,317),(1032,326),
         (1057,351),(1027,333),(1034,346))
    path(SILVER, 0, (996,352),(1025,310),(1042,308),(1022,329))
    path(RUBY, 0, (1068,345),(1096,336),(1115,317),(1102,340),(1072,351))
    # Foreshortened sleeve and a row of hardware.
    path(LILAC, 0, (952,398),(938,385),(964,354),(992,349),
         (1024,366),(997,359),(980,362),(1020,368),(969,371),(951,385),
         (993,379),(1033,382),(1003,398))
    path(BLACK, 0, (948,384),(965,361),(987,355),(1011,366),(975,360),
         (968,367),(993,365),(966,373))
    path(WHITE, 0, (947,376),(975,353),(1001,349),(989,355),(969,360))
    path(BLACK, 0, (965,389),(1034,373),(1065,389),(1023,385))
    path(WHITE, 0, (970,384),(1023,371),(1058,385),(1022,377))
    path(ROSE, 0, (1038,399),(1061,385),(1102,387),(1077,393),(1066,415),(1074,393))
    for x,y,r in ((1083,375,4),(1100,372,4),(1092,400,6),(1054,403,6)):
        oval(x,y,r+1,BLACK)
        oval(x,y-1,r,RUBY)
        oval(x+1,y,r*.65,INK)
        oval(x-2,y-3,1,PINK)

    # Tilted portrait. Keep the eyes clear of the slide's stepped edge.
    path(PLUM, 0, (1135,340),(1163,307),(1221,295),(1257,310),
         (1304,352),(1313,393),(1292,432),(1181,414),(1145,387))
    path(BLACK, 0, (1104,375),(1128,323),(1161,301),(1211,293),(1244,300),
         (1256,350),(1234,418),(1198,388),(1144,385))
    path(ROSE, 0, (1110,359),(1134,318),(1143,322),(1136,325),(1128,349))
    path(RUBY, 0, (1125,359),(1143,323),(1152,316),(1140,342))
    path(ROSE, 0, (1137,356),(1147,323),(1161,311),(1184,308),
         (1212,302,1234,331,1226,380),(1221,403),(1188,395),
         (1160,384),(1136,382))
    path(WHITE, 0, (1147,339),(1152,315),(1160,303),(1188,305),
         (1212,304),(1216,322),(1202,316),(1181,329),(1174,337),(1164,336))
    path(BLUE, 0, (1146,346),(1167,339),(1193,324),(1211,319),
         (1198,332),(1174,341),(1161,341))
    path(PINK, 0, (1146,368),(1153,348),(1174,340),(1167,365),(1161,378),(1146,377))
    path(RUBY, 0, (1188,340),(1211,322),(1218,352),(1198,356),
         (1187,350),(1172,368),(1171,356))
    path(PINK, 0, (1187,342),(1198,349),(1190,369),(1176,367))
    path(RUBY, 0, (1206,360),(1217,372),(1221,404),(1190,393),(1186,380))
    # Drooped upper lids cover most of the iris. The gaze is off to one side.
    for x,y,side in ((1203,341,-1),(1201,384,1)):
        def lid(*points):
            return [(x+a,y+b*side) for a,b in points]

        path(BLACK,0,*lid((-2,-10),(-6,-4),(-6,4),(-2,10),(3,12),(5,6),
                          (4,-1),(2,-5)))
        path(WHITE,0,*lid((-2,-8),(-5,-2),(-4,5),(0,9),(2,7),
                          (2,0),(1,-5)))
        oval(x-1,y-2,4.2,DEEP,5.1)
        oval(x-2,y-2,2.8,BLUE,4)
        oval(x,y-3,3.7,BLACK,3.2)
        oval(x-3,y-4,1.15,WHITE)
        # Broad lid swept down toward the outside, with a pointed wing.
        path(BLACK,0,*lid((-2,-11),(4,-6),(5,2),(4,10),(0,16),
                          (1,10),(1,4),(1,-3)))
        path(PLUM,1.4,*lid((4,-8),(7,0),(6,7)))
        for j in range(4):
            path(INK,1.4,*lid((4,j*2.5),(7-j*.6,3+j*3)))
        path(BLACK,1.2,*lid((-5,1),(-7,7),(-5,10)))
        path(INK,0,*lid((11,-11),(14,-6),(15,4),(12,12),
                         (13,1),(12,-5)))
    path(INK, 1.5, (1197,364),(1180,359),(1176,365),(1182,371))
    path(BLACK, 0, (1181,365),(1186,363),(1190,366),(1184,366),(1184,370))
    path(LILAC, 0, (1178,363),(1182,359),(1184,360))
    path(RUBY, 0, (1163,351),(1166,359),(1164,365),(1165,370),
         (1161,379),(1157,374),(1156,364),(1159,356))
    path(BLACK, 0, (1163,350),(1162,359),(1163,365),(1163,371),
         (1161,378),(1159,374),(1159,363))
    path(WHITE, 1.2, (1161,359),(1160,365),(1161,370))
    path(PLUM, 1.6, (1155,361),(1154,369),(1157,374))
    # Stray hair across the forehead and a pointed metal clasp.
    path(INK, 2, (1205,302),(1193,311,1168,322,1144,321))
    path(INK, 1.4, (1204,299),(1197,312,1162,333,1135,333))
    path(BLACK, 1.6, (1192,304),(1170,346,1167,368,1176,387))
    path(BLACK, 1.3, (1182,302),(1150,353,1140,363,1146,385))
    path(INK, 1.5, (1192,302),(1180,328),(1181,352))
    path(INK, 0, (1169,304),(1176,293),(1208,293),(1203,304),(1182,310))
    path(WHITE, 0, (1176,302),(1181,295),(1202,294),(1196,299),(1187,300),(1185,295))
    path(SILVER, 0, (1224,390),(1289,382),(1300,390),(1295,411),(1231,403))
    path(INK, 0, (1230,395),(1284,386),(1296,391),(1290,407),(1230,401))
    path(PINK, 1.7, (1233,396),(1272,392),(1287,395))
    # Hand and cuff under jaw.
    path(DEEP, 0, (1099,396),(1119,386),(1153,383),(1190,395),(1174,423),(1103,425))
    path(RUBY, 0, (1111,387),(1148,382),(1186,387),(1175,396),(1162,392),(1124,398))
    path(WHITE, 0, (1121,400),(1148,396),(1169,398),(1153,404),(1121,410))
    path(LILAC, 0, (1122,414),(1151,403),(1184,396),(1167,417),(1146,422),(1122,422))
    for i in range(4):
        x = 1147 + i*8
        path(INK, 2, (x,403-i*2),(x+1,419-i*2),(x+8,423-i*2))
    path(BLACK, 3, (1114,390),(1102,422))
    path(BLACK, 3, (1122,391),(1118,425))

    # Hair forms a single sweep down the grip and around three pink studs.
    path(SILVER, 2.5, (1206,298),(1259,290,1287,306,1299,339))
    path(WHITE, 2, (1224,298),(1248,300,1258,303,1268,319))
    path(BLUE, 2.4, (1249,294),(1311,308,1335,384,1310,428))
    path(DEEP, 2, (1232,300),(1302,306,1325,393,1295,429))
    path(PINK, 1.6, (1235,389),(1278,375,1262,355,1261,330))
    path(LILAC, 1.2, (1243,391),(1284,381,1296,376,1274,342))
    path(LILAC, 1.6, (1233,315),(1245,348,1240,368,1232,389))
    path(WHITE, 0, (1211,302),(1229,309),(1243,326),(1236,321),(1227,312))
    path(WHITE, 0, (1233,304),(1247,310),(1259,321),(1248,318))
    path(DEEP, 0, (1134,430),(1174,423),(1281,417),(1252,434),(1138,434))
    path(WHITE, 0, (1190,618),(1213,637,1234,680,1297,676),
         (1334,675,1338,641,1345,613),(1356,652),
         (1333,685,1321,699,1284,699),(1230,696),(1204,659))
    path(BLACK, 6, (1195,657),(1229,631))
    path(BLACK, 5, (1211,692),(1241,654))
    path(BLACK, 5, (1331,682),(1307,649))
    path(BLACK, 5, (1357,654),(1320,630))
    path(BLUE, 2.4, (1311,391),(1306,432,1265,444,1298,500),
         (1338,564,1352,647,1308,663),(1253,680,1210,645,1202,588))
    path(RUBY, 2, (1303,409),(1277,442,1273,475,1303,523))
    path(DEEP, 3.5, (1297,419),(1215,459,1314,534,1319,573),
         (1348,700,1222,670,1218,582))
    path(BLUE, 2.8, (1279,484),(1290,530,1330,546,1324,607))
    path(LILAC, 2, (1277,421),(1182,470,1334,552,1308,625))
    path(DEEP, 2, (1232,440),(1270,494,1207,552,1245,599),(1263,616,1280,615,1286,608))
    path(BLUE, 2, (1269,567),(1301,585,1290,616,1285,620))
    path(BLUE, 2, (1221,570),(1228,631,1289,655,1293,636))
    for i in range(7):
        x = 1136 + i*11
        bend = (3-i)*10
        x2, y2 = 1170 + 10*i, 522 + i*11
        path(LILAC if i % 2 else RUBY, 1.9,
             (x,439),(x+23,447,x2+bend,498,x2,y2))
        path(DEEP, 1.6, (x2,y2),(x2-bend/2,y2+46,x2+25,645,1288,669))
        path(BLUE, 0, (x2-5,478+i*3),(x2+3,502+i*5),(x2,525+i*3))
    for x, y in ((1250,545),(1261,585),(1271,628)):
        oval(x,y,12,BLACK)
        oval(x-1,y-1,9,ROSE)
        oval(x,y+2,7,RUBY)
        oval(x+1,y+3,6,INK,4)
        path(BLACK, 2, (x-9,y+1),(x+8,y))
        oval(x-4,y-5,1.5,PINK)
    for x, y in ((1215,650),(1330,640),(1275,687),(778,413),(782,425)):
        oval(x,y,5,BLACK)
        oval(x,y,3,BLUE)
        oval(x-1,y-1,1.3,WHITE)
    return art.resize((1280,900),Image.Resampling.LANCZOS)


SIDE = artwork().load()


def pixel(bone, cube, face, i, j, w, h, base):
    if bone.startswith("att_") or bone in ("trigger", "hammer") or (bone == "barrel" and cube.origin[2] < -2):
        return None
    x0, y0, z0 = cube.origin
    sx, sy, sz = cube.size
    if y0 >= 6.25:  # preserve the three-dot sights
        return None
    u, v = (i+.5)/w, (j+.5)/h
    if face in ("east", "west"):
        z = z0 + sz*(u if face == "west" else 1-u)
        y = y0 + sy*(1-v)
        if bone == "grip":
            # Grip UVs are local to the -14 degree raked handle.
            ax, ay = 1130 + z*92 + (4.5-y)*20, max(431, 429 + (4.5-y)*117)
        elif bone in ("slide","handguard","receiver","controls","barrel") and y >= 4 and z <= 2.5:
            ax = 773 + (z+3.5)*92
            ay = 293 + (6.25-y)*89 if y >= 5 else 404.25 + (5-y)*66
        else:
            if bone == "magazine_default" and sy < .3:
                if .06 < v < .19:
                    return 78,189,234
                for ring in (.18,.88):
                    if ((u - ring)*8)**2 + (v-.63)**2 < .022:
                        return 196,224,237
            return 42,36,46
        # Mirror only the enamel lettering on the reverse side.
        if face == "east" and 833 < ax < 896 and ay < 308:
            ax = 1729 - ax
        return SIDE[int((ax-740)*2),int((ay-270)*2)]
    if bone == "slide":
        if face == "up" and y0+sy > 6.2:
            x = abs(x0+u*sx)
            z = z0+v*sz
            if x > .62:
                return 210,229,254
            if x > .58:
                return 18,14,29
            if x > .55:
                return 81,221,255
            # Inlaid chevrons on the top edge, visible when aiming.
            if abs(z + 1.95 - x*.8) < .15 or abs(z - 1.35 - x*.8) < .11:
                return 235,54,132
            if abs(z + 2.2 - x*.8) < .05 or abs(z - 1.1 - x*.8) < .05:
                return 84,205,248
            return 40,30,52
        if face in ("north","south") and sy > 1:
            if v < .075:
                return 210,229,254
            if abs(abs(u-.5)-.38+.16*v*v) < .018:
                return 70,197,234
    if bone == "grip" and face == "south":
        if abs(abs(u-.5)-.36+.3*v*v) < .018:
            return 75,168,219
    return 22,18,30


if __name__ == "__main__":
    from gun_skins import export
    export("usp", "neo_noir", pixel, scale=SCALE)

