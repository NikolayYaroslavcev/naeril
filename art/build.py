"""Собирает картинки игры из исходников: python build.py [номера исходников, например 02 07]
Розовый фон листов становится прозрачным, предметы вырезаются по рамкам (координаты для ширины 1200)."""
import glob
import os
import sys

import numpy as np
from PIL import Image, ImageEnhance

ART = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(ART, "..", "match3", "img")
WARM = {"notes", "garland", "lights0", "lights1", "lights2", "ladle", "forge0", "forge1", "forge2", "crystal", "star", "spark", "arrow", "lamp", "spirit", "i_spark", "win", "btn_main", "btn_main_down", "btn_card_on"}  # свечение остаётся янтарным
KEEP = {"mushroom", "sphere", "berry", "drop", "fog"}  # фиолетовый и синий край не трогаем

BACKS = {"04": "bridge", "06": "tea", "08": "glade", "12": "map", "14": "hill", "16": "meeting", "24": "mills", "26": "bakery", "28": "nest",
         "30": "map2", "31": "levelbg", "38": "cg_arrive", "39": "cg_feast", "40": "cg_storm", "41": "cg_flight",
         "42": "cg_prolog1", "43": "cg_prolog2", "44": "cg_prolog3", "48": "meeting2", "49": "cg_city",
         "51": "market", "53": "foundry",
         "55": "dolls", "57": "archive", "59": "cg_record", "60": "cg_bells", "64": "cg_ladder",
         "72": "map3", "73": "meeting3", "74": "cg_camp", "75": "cg_seed", "76": "cg_ambush", "77": "cg_marsh", "134": "meeting4",
         # высокие фоны мест 1:1 для вытянутых экранов (village.js кладёт их под обычный фон)
         "110": "bridge_tall", "111": "tea_tall", "112": "glade_tall", "113": "mills_tall", "114": "bakery_tall",
         "115": "nest_tall", "116": "market_tall", "117": "foundry_tall",
         "133": "dolls_tall", "135": "archive_tall", "136": "pier_tall", "137": "stilts_tall", "138": "willow_tall",
         "139": "hall0_tall", "140": "hall1_tall", "141": "hall2_tall", "142": "hall3_tall", "143": "hall4_tall"}
# Эффекты на чёрном фоне (лист 45): фон не вырезается, в игре они кладутся с mix-blend-mode: screen. Сетка 4×3.
FX = "spark fog thorns dust beam ring pollen steps leaves splash halo salute".split()
# имя: (слева, сверху, справа, снизу, ширина результата)
ITEMS = {
    "02": {"naeril": (20, 0, 312, 675, 0), "moh": (270, 0, 468, 675, 0), "faelan": (475, 0, 735, 675, 0),
           "ivenna": (745, 0, 975, 675, 0), "liel": (982, 0, 1180, 675, 0)},
    "03": {name: (n % 5 * 240, n // 5 * 337, n % 5 * 240 + 240, n // 5 * 337 + 337, 160) for n, name in
           enumerate("berry leaf drop star mushroom thorns fog arrow sphere spark".split())},
    "05": {"deck0": (20, 75, 400, 262, 560), "deck1": (410, 90, 790, 262, 560), "deck2": (805, 85, 1175, 262, 560),
           "rails0": (30, 290, 395, 447, 540), "rails1": (420, 300, 780, 447, 540), "rails2": (815, 300, 1165, 447, 540),
           "crystal": (120, 460, 300, 670, 150), "garland": (420, 490, 785, 640, 560), "lily": (840, 490, 1125, 645, 200),
           "board": (120, 685, 300, 882, 200), "notes": (430, 705, 765, 840, 400), "boat": (850, 660, 1135, 882, 280)},
    "07": {"roof0": (100, 30, 412, 292, 640), "roof1": (445, 30, 752, 292, 640), "roof2": (785, 30, 1095, 292, 640),
           "sign0": (155, 308, 360, 503, 220), "sign1": (495, 308, 700, 503, 220), "sign2": (838, 308, 1048, 503, 220),
           "table0": (100, 525, 418, 692, 360), "table1": (505, 525, 695, 692, 220), "table2": (850, 522, 1040, 692, 220),
           "chair": (188, 688, 330, 886, 150), "cups": (495, 718, 700, 868, 160), "flowers": (835, 705, 1055, 876, 240)},
    "09": {"tree0": (60, 25, 370, 330, 380), "tree1": (440, 25, 775, 330, 380), "tree2": (820, 25, 1150, 330, 380),
           "center0": (80, 338, 350, 617, 300), "center1": (435, 338, 765, 617, 340), "center2": (840, 338, 1125, 617, 320),
           "stone": (120, 622, 365, 895, 180), "lamp": (530, 618, 670, 895, 110), "moh-scarf": (860, 618, 1085, 895, 0)},
    "13": {"ward0": (60, 80, 395, 422, 260), "ward1": (455, 80, 745, 422, 260), "spirit": (825, 95, 1095, 400, 300),
           "beast": (60, 490, 395, 825, 340), "hedgehog": (455, 490, 745, 825, 300), "mist": (795, 490, 1145, 825, 340)},
}
ITEMS["11"] = {f"ground{n}": (30, y0, 1170, y0 + 260, 600) for n, y0 in enumerate((36, 324, 612))}
for num, state in (("17", 0), ("18", 1)):  # существа до и после: потерянные и вспомнившие себя
    ITEMS[num] = {f"{name}{state}": (x0, y0, x0 + 360, y0 + 370, 300) for name, x0, y0 in (
        ("slime", 50, 70), ("golem", 420, 70), ("shroom", 800, 70), ("wolf", 50, 465), ("armor", 420, 465), ("stump", 800, 465))}
ITEMS["19"] = {"dragon0": (25, 190, 595, 715, 560), "dragon1": (598, 190, 1180, 715, 560)}
ITEMS["22"] = {"burst": (660, 55, 1045, 432, 300)}
# Глава 2, Ветряной Холм.
ITEMS["23"] = {"bran": (48, 38, 317, 647, 0), "mira": (344, 97, 580, 646, 0), "sim": (607, 238, 829, 645, 0), "tarven": (828, 54, 1187, 616, 0)}
ITEMS["25"] = {"sails0": (53, 39, 347, 332, 400), "sails1": (455, 39, 745, 329, 400), "sails2": (855, 40, 1147, 332, 400),
               "quern0": (79, 353, 320, 513, 260), "quern1": (477, 349, 723, 514, 260), "quern2": (877, 342, 1124, 514, 260),
               "bunting": (53, 540, 347, 654, 400), "ribbons": (531, 522, 669, 683, 160), "vane": (909, 523, 1092, 683, 200),
               "flour": (116, 687, 284, 867, 180), "sheaf": (477, 693, 723, 868, 260), "boot": (876, 693, 1124, 869, 260)}
ITEMS["27"] = {"oven0": (60, 39, 351, 330, 320), "oven1": (464, 39, 736, 330, 320), "oven2": (848, 38, 1149, 332, 320),
               "bsign0": (87, 332, 313, 509, 240), "bsign1": (484, 333, 716, 516, 240), "bsign2": (884, 332, 1117, 516, 240),
               "btable0": (48, 528, 351, 703, 340), "btable1": (488, 532, 712, 696, 240), "btable2": (849, 536, 1152, 691, 340),
               "bread": (94, 698, 304, 867, 220), "pie": (484, 712, 717, 866, 240), "jug": (897, 703, 1104, 867, 220)}
ITEMS["29"] = {"hay0": (31, 87, 370, 283, 360), "hay1": (428, 90, 772, 276, 360), "hay2": (828, 84, 1169, 285, 360),
               "band0": (71, 329, 333, 543, 260), "band1": (473, 331, 735, 543, 260), "band2": (872, 310, 1138, 541, 260),
               "kite0": (102, 563, 297, 865, 220), "kite1": (473, 586, 734, 853, 260), "kite2": (888, 577, 1125, 856, 260)}
# Интерфейс: рамки и кнопки растягиваются через border-image, поэтому режутся крупно.
ITEMS["32"] = {"naeril_calm": (22, 120, 319, 570, 0), "naeril_laugh": (321, 120, 607, 570, 0), "naeril_sad": (616, 120, 888, 570, 0), "naeril_wow": (887, 120, 1185, 570, 0)}
ITEMS["33"] = {"dialog": (112, 26, 1088, 274, 1200)}
ITEMS["34"] = {name: box + (420,) for name, box in zip(
    "btn_main btn_main_down btn_moss btn_moss_down btn_off nameplate btn_card btn_card_on".split(),
    [(70, 54, 569, 220), (631, 62, 1130, 213), (66, 256, 573, 434), (628, 264, 1134, 427),
     (70, 472, 569, 638), (653, 487, 1109, 624), (70, 682, 569, 850), (631, 681, 1131, 851)])}
ITEMS["35"] = {name: box + (128,) for name, box in zip(
    "i_spark i_moves i_quests i_menu i_sound i_mute i_back i_lock i_ok i_bead i_map i_book".split(),
    [(71, 66, 249, 263), (385, 58, 522, 271), (643, 61, 851, 268), (927, 76, 1152, 253),
     (51, 347, 270, 554), (372, 347, 562, 560), (636, 385, 856, 516), (965, 343, 1113, 557),
     (60, 645, 263, 836), (344, 635, 563, 850), (657, 638, 836, 842), (924, 662, 1154, 824)])}
ITEMS["36"] = {"frame": (142, 70, 1049, 1131, 800)}
ITEMS["37"] = {"win": (34, 121, 585, 319, 520), "lose": (615, 135, 1165, 319, 520), "card_truth": (159, 383, 461, 821, 300), "card_hope": (739, 383, 1042, 821, 300)}
ITEMS["46"] = {"ornament": (50, 16, 1150, 293, 900)}
# Рамки 16.12.2026 найдены по промежуткам розового фона (лист 47 – Ведан вместо Веты).
ITEMS["47"] = {name: box + (0,) for name, box in zip("vedan vedan_write vedan_laugh vedan_sad".split(),
               [(52, 31, 295, 659), (336, 43, 609, 658), (636, 38, 863, 659), (887, 44, 1151, 660)])}
ITEMS["65"] = {name: box + (0,) for name, box in zip("daren daren_lamp daren_letter daren_laugh".split(),
               [(50, 111, 354, 655), (357, 13, 636, 655), (639, 114, 865, 655), (943, 123, 1144, 655)])}
ITEMS["124"] = {name: box + (0,) for name, box in zip("moh_happy moh_sleep moh_find moh_scarf".split(),
                [(27, 192, 316, 485), (330, 308, 602, 496), (622, 199, 933, 494), (958, 176, 1174, 503)])}
# 61: капли с находками и колокол (bell_idle молчит, bell0 звенит, bell1 успокоен).
ITEMS["61"] = {name: box + (160,) for name, box in zip("find find_button find_coin bell_idle bell0 bell1".split(),
               [(121, 91, 316, 385), (502, 91, 698, 385), (884, 91, 1079, 385), (94, 518, 344, 811), (444, 502, 756, 821), (857, 518, 1106, 811)])}
ITEMS["56"] = {name: box + (300,) for name, box in zip(
    "stage0 stage1 stage2 strings0 strings1 strings2 oldman0 oldman1 oldman2 dancers minibell pinwheels".split(),
    [(43, 21, 257, 208), (369, 6, 531, 222), (646, 9, 858, 220), (47, 240, 253, 438), (358, 241, 540, 438), (660, 246, 841, 439),
     (72, 464, 232, 666), (373, 461, 531, 666), (671, 462, 832, 667), (46, 690, 253, 888), (364, 689, 536, 887), (656, 690, 854, 888)])}
ITEMS["58"] = {name: box + (300,) for name, box in zip(
    "shelf0 shelf1 shelf2 ink0 ink1 ink2 book0 book1 book2 quills readlamp cards".split(),
    [(167, 15, 389, 220), (504, 16, 698, 221), (815, 23, 1028, 214), (210, 235, 351, 444), (539, 234, 681, 444), (858, 234, 1009, 443),
     (161, 464, 386, 663), (471, 485, 729, 642), (795, 491, 1050, 638), (179, 689, 378, 890), (543, 680, 657, 893), (818, 700, 1027, 878)])}
# Глава 3, Звонград: жители, площадь, литейный двор. Строки 3 и 4 листа 52 слиты свечением фонарей, поэтому заданы руками.
ITEMS["50"] = {"gorn": (25, 51, 318, 657, 0), "tilda": (348, 74, 594, 656, 0), "nisa": (656, 155, 855, 656, 0), "yan": (972, 153, 1125, 656, 0)}
ITEMS["52"] = {"tea0": (62, 33, 354, 310, 380), "tea1": (461, 44, 739, 310, 380), "tea2": (836, 37, 1147, 310, 380),
               "plate0": (52, 341, 364, 477, 300), "plate1": (445, 333, 755, 485, 300), "plate2": (819, 332, 1165, 485, 300),
               "lights0": (34, 505, 382, 680, 420), "lights1": (425, 505, 776, 680, 420), "lights2": (818, 505, 1167, 662, 420),
               "rope0": (45, 684, 383, 868, 380), "rope1": (423, 684, 769, 868, 380), "basket": (877, 670, 1103, 870, 220)}
ITEMS["54"] = {"forge0": (101, 13, 299, 228, 300), "forge1": (485, 13, 714, 228, 300), "forge2": (904, 13, 1096, 227, 300),
               "tongue0": (103, 241, 296, 442, 160), "tongue1": (503, 241, 698, 442, 160), "tongue2": (899, 240, 1100, 444, 160),
               "door0": (96, 456, 304, 671, 260), "door1": (495, 456, 705, 671, 260), "door2": (896, 456, 1104, 671, 260),
               "bell_new": (111, 685, 288, 891, 240), "bell_old": (500, 685, 700, 890, 240), "ladle": (887, 696, 1114, 879, 220)}
# Пепельная орда (лист без номера: номера 55–109 заняты промптами), python build.py orcs_a
ITEMS["orcs_a"] = {"gob": (103, 130, 369, 434, 0), "orc": (461, 49, 765, 434, 0), "shaman": (814, 81, 1123, 434, 0),
                   "troll": (60, 477, 385, 863, 0), "chief": (445, 467, 732, 868, 0), "skarn": (835, 472, 1069, 868, 0)}
# Одиночные картинки 121–130 (15.12.2026): рамка – весь кадр. На розовом фоне – как обычные предметы.
ITEMS.update({"129": {"paw": (0, 0, 1200, 1200, 160)}, "130": {"walker": (0, 0, 1200, 1600, 0)}, "128": {"window": (0, 0, 1200, 1600, 600)}})
# Фигурки жителей для сцен (лист 127, сетка 4×2): pp_ – маленькие люди на месте, _sit – сидят после квеста.
ITEMS["127"] = {name: (n % 4 * 300 + 6, n // 4 * 337 + 6, n % 4 * 300 + 294, n // 4 * 337 + 331, 0) for n, name in
                enumerate("pp_faelan pp_faelan_sit pp_ivenna pp_ivenna_sit pp_liel pp_bran pp_mira pp_sim".split())}
# На чёрном фоне: (имя, размер, усиление непрозрачности). Фишкам (светлячок, кристалл) тёмный контур нужен плотным,
# туман и вспышка остаются полупрозрачными, как эффекты листа 45.
DARK = {"121": ("firefly", 200, 3.0), "122": ("prism", 200, 3.0), "123": ("fog_tile", 256, 1.0), "126": ("fx_combo", 256, 1.0)}
BACKS["125"] = "world_map"
# Заставка при запуске (118–120, 16.12.2026): занавес лозы, навершие посоха на чёрном, цветок в трёх стадиях.
ITEMS["118"] = {"vine": (0, 0, 1200, 2133, 700)}
DARK["119"] = ("staff_top", 512, 1.0)
ITEMS["120"] = {f"flower{n}": (n * 400, 0, n * 400 + 400, 675, 160) for n in range(3)}
BACKS["63"] = "cg_team"
# 16.12.2026: Шанти (капля-кот и настоящий кот), жители Звонграда, враги и магия. Рамки найдены по промежуткам фона, 71 – руками.
ITEMS["62"] = {name: box + (0,) for name, box in zip("shanti shanti_joy shanti_sad shanti_sleep".split(),
               [(40, 189, 284, 504), (315, 171, 580, 489), (599, 330, 887, 504), (899, 312, 1162, 492)])}
ITEMS["131"] = {name: box + (0,) for name, box in zip("shanti_turn shanti_cat shanti_bag".split(),
                [(52, 139, 444, 553), (444, 131, 721, 560), (744, 276, 1161, 549)])}
ITEMS["132"] = {name: box + (0,) for name, box in zip("pp_gorn pp_gorn_sit pp_tilda pp_tilda_sit pp_nisa pp_yan pp_kids pp_shroom".split(),
                [(69, 21, 229, 333), (344, 64, 534, 329), (686, 26, 824, 330), (947, 65, 1158, 330), (63, 383, 247, 663), (377, 400, 533, 666), (622, 394, 877, 659), (935, 380, 1161, 663)])}
ITEMS["70"] = {name: box + (160,) for name, box in zip("e_arrow e_ash e_web e_shield e_sack e_feathers".split(),
               [(83, 91, 340, 408), (431, 185, 768, 373), (829, 92, 1143, 408), (69, 514, 365, 813), (468, 516, 719, 809), (864, 519, 1123, 813)])}
ITEMS["71"] = {name: box + (0,) for name, box in zip("cast_naeril cast_vedan cast_gorn cast_daren cast_shanti".split(),
               [(10, 110, 365, 546), (290, 120, 490, 546), (495, 150, 740, 546), (745, 130, 1022, 546), (945, 320, 1195, 546)])}
ITEMS["68"] = {name: box + (0,) for name, box in zip("skarn_stand skarn_cast skarn_attack skarn_fallen".split(),
               [(46, 147, 279, 607), (279, 49, 587, 617), (580, 135, 920, 620), (915, 250, 1181, 620)])}
# Главы 4–5 и эпилог (нарисованы 16.12.2026, код глав ещё не написан). Имена кадров – как в docs/глава4.md, тропа4.md, глава5.md.
BACKS.update({"79": "pier", "81": "stilts", "83": "willow", "90": "map4", "96": "hall0", "97": "hall1", "98": "hall2", "99": "hall3", "100": "hall4",
              "85": "cg_notch", "86": "cg_letter", "87": "cg_raid", "89": "cg_castle", "92": "cg_mercy", "93": "cg_troll", "94": "cg_gate",
              "95": "cg_allies", "66": "cg_wind", "102": "cg_leave", "103": "cg_tower", "104": "cg_song", "105": "cg_shadow",
              "106": "cg_spring", "107": "cg_lights", "149": "cg_chord", "108": "cg_years", "109": "cg_valley", "151": "cg_well", "153": "cg_well_team"})
def grid_items(names, boxes, width):
    return {n: b + (width,) for n, b in zip(names.split(), boxes)}
ITEMS["78"] = grid_items("taven oda kaira olh", [(41, 51, 291, 665), (341, 89, 559, 657), (642, 308, 859, 656), (912, 52, 1160, 665)], 0)
ITEMS["80"] = grid_items("pdeck0 pdeck1 pdeck2 net0 net1 net2 wlight0 wlight1 wlight2 notchpost flatboat fishbasket",
    [(35, 33, 365, 226), (432, 34, 768, 225), (834, 33, 1166, 225), (70, 220, 330, 458), (472, 221, 730, 455), (872, 221, 1129, 455),
     (45, 469, 354, 655), (446, 466, 754, 656), (861, 476, 1139, 649), (96, 674, 283, 888), (415, 683, 775, 883), (873, 679, 1116, 881)], 300)
ITEMS["82"] = grid_items("sroof0 sroof1 sroof2 hearth0 hearth1 hearth2 embroid0 embroid1 embroid2 fence0 fence1 bellpost",
    [(138, 35, 437, 213), (455, 30, 745, 214), (760, 40, 1050, 208), (176, 264, 406, 430), (471, 273, 728, 424), (814, 234, 1001, 446),
     (156, 467, 424, 657), (472, 464, 728, 656), (780, 471, 1052, 662), (164, 683, 415, 879), (466, 678, 735, 881), (839, 672, 975, 886)], 300)
ITEMS["84"] = grid_items("wboat0 wboat1 wboat2 wprop wring wlilies wdrawing wnotches wwreath",
    [(31, 45, 368, 278), (431, 56, 770, 280), (829, 77, 1169, 271), (41, 341, 361, 574), (434, 354, 765, 563), (828, 334, 1169, 576),
     (38, 632, 364, 867), (431, 637, 769, 862), (860, 621, 1140, 877)], 300)
ITEMS["88"] = grid_items("root0 root1 root2 lily0 lily1 lily2",
    [(36, 107, 363, 394), (414, 77, 783, 428), (827, 91, 1169, 400), (49, 576, 350, 769), (440, 545, 761, 787), (828, 532, 1172, 807)], 160)
ITEMS["91"] = grid_items("carrier carrier_free keeper", [(49, 176, 348, 652), (453, 171, 742, 653), (825, 40, 1159, 665)], 0)
ITEMS["101"] = grid_items("yorven0 yorven1 yorven2", [(61, 64, 313, 665), (444, 61, 746, 666), (842, 58, 1147, 666)], 0)
FX69 = "seal rings flame water thorns ash".split()
# Лист 150 на чёрном, сетка 3×2: вспышки парных приёмов спутников (PAIRS в game.js), fx_pair_*.
FX150 = "aim forge map star drop fireflies".split()  # лист 69 на чёрном, сетка 3×2: fx_seal, fx_rings, ...
CROP = {"72": (0, 230, 1200, 1830)}  # карта чащи нарисована 9:16, карта тропы 3:4
# Нарезаны, но заменены лучшими вариантами (16.12.2026, art/unused.py): не создавать заново.
DROP = set("i_bead i_lock i_moves nameplate find_button find_coin bell_idle rope0 slime0".split())
WIPE = {"naeril": (273, 385, 320, 675), "moh": (260, 0, 312, 384),  # кусочки соседей по листу; можно списком прямоугольников
        # лист 71: фигуры стоят тесно – луч посоха над Веданом, Ведан справа от Наэриль, Шанти под мечом Дарена
        "cast_naeril": (292, 185, 365, 546), "cast_vedan": ((290, 110, 365, 182), (290, 110, 322, 215)), "cast_daren": (946, 330, 1022, 546)}


def cut_background(im, name):
    a = np.asarray(im.convert("RGB")).astype(float)
    pink = np.clip((np.minimum(a[..., 0], a[..., 2]) - a[..., 1]) / 255, 0, 1)
    m = np.where(pink < 0.30, 0, np.clip((pink - 0.30) / 0.62, 0, 1))
    alpha = 1 - m
    rgb = np.clip((a - m[..., None] * np.array([255, 0, 254])) / np.maximum(alpha, 0.05)[..., None], 0, 255)
    r, g, b = rgb[..., 0], rgb[..., 1], rgb[..., 2]
    if name in KEEP:
        spill = (m > 0) & (np.minimum(r, b) > g + 25)
        b = np.where(spill, np.minimum(b, g + 25), b)
    else:
        spill = np.minimum(r, b) > g + 8
        if name == "ornament":  # ореол кристалла и светлячков: из сиреневого в бело-голубой
            halo = spill
            r = np.where(halo, g, r)
            b = np.where(halo, np.minimum(255, g + 30), b)
        elif name in WARM:
            g = np.where(spill, np.maximum(g, r * 0.72), g)
            b = np.where(spill, np.minimum(b, g * 0.6), b)
        else:
            b = np.where(spill, g + 8, b)
            r = np.where(spill, np.minimum(r, g + 22), r)
    return Image.fromarray(np.dstack([r, g, b, alpha * 255]).clip(0, 255).astype("uint8"), "RGBA")


def trim(im):
    solid = np.asarray(im)[..., 3] > 40
    ys, xs = np.where(solid.any(1))[0], np.where(solid.any(0))[0]
    return im.crop((xs[0], ys[0], xs[-1] + 1, ys[-1] + 1))


def screen_alpha(im):
    """Эффект на чёрном -> прозрачный: яркость становится прозрачностью, цвет делится на неё.
    Обычное наложение такой картинки выглядит как screen, а mix-blend-mode на телефоне замораживал поле на полсекунды."""
    import numpy as np
    rgb = np.asarray(im.convert("RGB")).astype(np.float32)
    a = rgb.max(axis=2, keepdims=True)
    col = np.where(a > 0, rgb * 255 / np.maximum(a, 1), 0)
    return Image.fromarray(np.concatenate([col, a], axis=2).clip(0, 255).astype(np.uint8), "RGBA")


def sheet(path):
    name = os.path.basename(path)
    digits = len(name) - len(name.lstrip("0123456789"))  # все цифры в начале: 110_x – лист 110, а не 11
    return name[:digits] if digits else name.split(".")[0]


def build(path):
    num = sheet(path)
    im = Image.open(path).convert("RGB")
    if num == "01":
        im.resize((1080, 1920), Image.LANCZOS).save(os.path.join(OUT, "title.jpg"), quality=82, optimize=True, progressive=True)
    elif num == "45":
        w, h = im.width / 4, im.height / 3
        for n, name in enumerate(FX):
            x, y = n % 4 * w, n // 4 * h
            fx = im.crop((round(x + w * 0.03), round(y + h * 0.03), round(x + w * 0.97), round(y + h * 0.97))).resize((256, 256), Image.LANCZOS)
            screen_alpha(fx).save(os.path.join(OUT, f"fx_{name}.webp"), quality=85, method=6)
    elif num in ("69", "150"):
        w, h = im.width / 3, im.height / 2
        for n, name in enumerate(FX69 if num == "69" else ["pair_" + x for x in FX150]):
            x, y = n % 3 * w, n // 3 * h
            fx = im.crop((round(x + w * 0.03), round(y + h * 0.03), round(x + w * 0.97), round(y + h * 0.97))).resize((256, 256) if num == "69" else (400, 400), Image.LANCZOS)
            fx = screen_alpha(fx)
            if num == "150":  # вспышка пары крупная и поверх поля: плотнее, иначе тонет в фишках
                fx.putalpha(fx.getchannel("A").point(lambda v: min(255, v * 2)))
            fx.save(os.path.join(OUT, f"fx_{name}.webp"), quality=85, method=6)
    elif num in DARK:
        name, size, boost = DARK[num]
        p = screen_alpha(im.crop((round(im.width * 0.03), round(im.height * 0.03), round(im.width * 0.97), round(im.height * 0.97))))
        if boost != 1:
            p.putalpha(p.getchannel("A").point(lambda v: min(255, round(v * boost))))
        p = trim(p) if boost != 1 else p
        n = max(p.size)
        box = Image.new("RGBA", (n, n))
        box.paste(p, ((n - p.width) // 2, (n - p.height) // 2))
        box.resize((size, size), Image.LANCZOS).save(os.path.join(OUT, name + ".webp"), quality=88, method=6)
    elif num in BACKS:
        if num in CROP:  # лист выше нужного: вырезаем окно в координатах ширины 1200
            k = im.width / 1200
            im = im.crop(tuple(round(v * k) for v in CROP[num]))
        im.resize((1200, round(im.height * 1200 / im.width)), Image.LANCZOS).save(os.path.join(OUT, BACKS[num] + ".webp"), quality=80, method=6)
    for name, (x0, y0, x1, y1, width) in ITEMS.get(num, {}).items():
        if name in DROP:
            continue
        k = im.width / 1200
        part = im
        if name in WIPE:
            part = im.copy()
            for box in WIPE[name] if isinstance(WIPE[name][0], tuple) else [WIPE[name]]:
                part.paste((255, 0, 254), tuple(int(v * k) for v in box))
        p = trim(cut_background(part.crop(tuple(int(v * k) for v in (x0, y0, x1, y1))), name))
        if num == "03":
            n = int(max(p.size) * 1.06)
            box = Image.new("RGBA", (n, n))
            box.paste(p, ((n - p.width) // 2, (n - p.height) // 2))
            p = box
        p = p.resize((width, round(p.height * width / p.width)) if width else (round(p.width * 400 / p.height), 400), Image.LANCZOS)
        if name == "thorns":  # на тёмном поле терновник теряется
            light = ImageEnhance.Brightness(p.convert("RGB")).enhance(1.65)
            light.putalpha(p.getchannel("A"))
            p = light
        if name == "flower2":  # свечение было нарисовано по розовому фону: полупрозрачный ореол – в тёплый
            px = p.load()
            for y in range(p.height):
                for x in range(p.width):
                    r, g, b, a = px[x, y]
                    if 0 < a < 230 or (b > g + 6 and r > g + 6):  # и сиреневый диск под цветком
                        px[x, y] = (255, 232, 170, a * 2 // 3)
        if name == "frame":  # у нарисованной рамки нет низа: добавляем перевёрнутый верх
            band = p.crop((0, 0, p.width, round(p.height * 0.085))).transpose(Image.FLIP_TOP_BOTTOM)
            p.alpha_composite(band, (0, p.height - band.height))
        p.save(os.path.join(OUT, name + ".webp"), quality=88, method=6)
    print(os.path.basename(path))


for f in sorted(glob.glob(os.path.join(ART, "[0-9][0-9]_*.jpeg")) + glob.glob(os.path.join(ART, "[0-9][0-9][0-9]_*.jpeg")) + glob.glob(os.path.join(ART, "orcs_*.jpeg"))):
    if len(sys.argv) == 1 or sheet(f) in sys.argv[1:]:
        build(f)
