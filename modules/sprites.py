from dataclasses import dataclass
from enum import StrEnum
from functools import lru_cache

from modules.display_utils import Colors, cap_if_enabled

_VEHICLE_GAP_PIXELS = 6
# one row of a 7 pixel tall font, see the NOTE above the sprites
_MAX_SPRITE_ROWS = 7
# how long an animated sprite shows each of its two frames. Four a second reads as wings flapping and legs stepping
SPRITE_FRAME_SECONDS = 0.25


class AnimationDirection(StrEnum):
    LEFT_TO_RIGHT = "R"
    RIGHT_TO_LEFT = "L"


# "." pixels are transparent, every other character is drawn with its legend color. Colors entries are
# capped once when display_utils is imported, and capping a capped color again can shift a channel by one
# through rounding, so only the raw colors defined here go through cap_if_enabled
SPRITE_COLOR_LEGEND = {
    "R": Colors.RED,
    "S": Colors.SILVER,
    "Y": Colors.YELLOW,
    "G": Colors.GREEN,
    "C": Colors.CREAM,
    "B": Colors.BLUE,
    "K": Colors.GRAY,
    # dark gray, such as window glass or the far end of a contrail. Not part of Colors as it is too dim for text
    "D": cap_if_enabled((70, 70, 70)),
    "W": Colors.WHITE,
    # a deep orange keeps a pumpkin's yellow carved face looking lit from inside. COLOR_LUMINANCE_CAP pulls
    # yellow down to the brightness of brighter oranges, so only a dimmer orange stays darker than the face
    "O": Colors.MUNI_LESS,
    "P": Colors.PURPLE,
    "N": cap_if_enabled((255, 90, 120)),  # pink, saturated since Colors.PINK reads near white on LEDs
    "M": cap_if_enabled((140, 20, 50)),  # pig snout and hooves, dark enough to stand out under the cap
    "H": cap_if_enabled((100, 55, 20)),  # brown, such as cow hide or a reindeer
    "E": cap_if_enabled((0, 110, 0)),  # dark green, such as creeper mottling
    "Z": cap_if_enabled((0, 150, 90)),  # zombie skin
    "T": Colors.CYAN,  # zombie shirt
    "A": cap_if_enabled((255, 120, 0)),  # pumpkin orange, as "O" is too deep to read as orange beside red
    "F": cap_if_enabled((200, 130, 80)),  # tan, such as santa's face or a cork
    "V": cap_if_enabled((150, 0, 255)),  # violet, the bottom stripe of a rainbow, as "P" is too dim beside the others
    "X": Colors.MAGENTA,  # firework sparks and party lights
    "L": cap_if_enabled((110, 110, 120)),  # a faint contrail, lighter than "D" where it leaves the jet
}

# NOTE: sprites are 7 pixels tall to fill one row of a 7 pixel tall font, taller fonts leave headroom
# in the row while shorter fonts will have the convoy spill into neighboring rows

# muni-style bus: silver with a red band, lit windows, headlight up front
_BUS_SPRITE = [
    ".RRRRRRRRRRRR.",
    ".SSSSSSSSSSSS.",
    ".SYYSYYSYYSYS.",
    ".SYYSYYSYYSYS.",
    ".RRRRRRRRRRRW.",
    ".SSSSSSSSSSSS.",
    "..KK......KK..",
]

# f-line-style streetcar: green over cream with lit windows
_STREETCAR_SPRITE = [
    "..GGGGGGGGGGGG..",
    ".GGGGGGGGGGGGGG.",
    ".GYYGYYGYYGYYGG.",
    ".GYYGYYGYYGYYGG.",
    ".CCCCCCCCCCCCCC.",
    ".GGGGGGGGGGGGGG.",
    "..KK........KK..",
]

# bart-style subway car: silver with dark windows and a blue stripe
_SUBWAY_CAR_SPRITE = [
    "..SSSSSSSSSSSS..",
    ".SSSSSSSSSSSSSS.",
    ".SDDSSDDSSDDSSS.",
    ".SBBBBBBBBBBBBS.",
    ".SSSSSSSSSSSSSS.",
    ".SSSSSSSSSSSSSS.",
    "..KK........KK..",
]

# halloween ghost bus: a white sheet in the shape of a bus with hollow windows, a wavy hem where its
# wheels should be, and an eerie green headlight
_GHOST_BUS_SPRITE = [
    "..WWWWWWWWWW..",
    ".WWWWWWWWWWWW.",
    ".W..W..W..W.W.",
    ".W..W..W..W.W.",
    ".WWWWWWWWWWWG.",
    ".WWWWWWWWWWWW.",
    ".W.WW.WW.WW.W.",
]

# halloween pumpkin coach: a jack-o'-lantern on wheels with a lit carved face and a green stem
_PUMPKIN_COACH_SPRITE = [
    ".......GG.......",
    "..OOOOOOOOOOOO..",
    ".OOOYYOOOOYYOOO.",
    ".OOOOOOOOOOOOOO.",
    ".OOYYOYYYYOYYOO.",
    "..OOOOOOOOOOOO..",
    "..KK........KK..",
]

# halloween hearse: purple, as black pixels are just unlit LEDs. hollow windows, a silver landau bar on
# the rear quarter, and a long hood out front
_HEARSE_SPRITE = [
    ".PPPPPPPPPPP......",
    ".PPP....P...PP....",
    ".PSP....P...PPP...",
    ".PPPPPPPPPPPPPPPP.",
    ".PPPPPPPPPPPPPPPY.",
    "..PPPPPPPPPPPPPP..",
    "...KK.......KK....",
]

# halloween bat: red eyes, bottom rows left transparent so it flies above the road line
_BAT_SPRITE = [
    "P..P.P..P",
    "PP.RPR.PP",
    "PPPPPPPPP",
    ".P..P..P.",
    ".........",
    ".........",
    ".........",
]

# minecraft chicken jockey: a baby zombie, arms out, riding a white chicken with a yellow beak and red wattle
_CHICKEN_JOCKEY_SPRITE = [
    "...ZZ......",
    "...ZZ...WW.",
    "...TTZZ.W.Y",
    ".W.BB...WWR",
    ".WWWWWWWWW.",
    "..WWWWWWW..",
    "...Y...Y...",
]

# minecraft pig: a boxy pink body with a square head, darker snout, and a curl of tail
_PIG_SPRITE = [
    ".........NNNN.",
    ".NNNNNNNNNN.NM",
    "MNNNNNNNNNNNNM",
    ".NNNNNNNNNNNN.",
    ".NNNNNNNNN....",
    "..MM....MM....",
]

# minecraft cow: brown hide with white patches, horns, and a white muzzle
_COW_SPRITE = [
    "...........C..C.",
    "...........HHHH.",
    ".HHHWWHHHHHHH.HH",
    ".HWWWHHHWWHHHHHW",
    ".HHHHHHWWWHHHHW.",
    "..HH.....HH.....",
    "..HH.....HH.....",
]

# minecraft creeper, face on since the face is what makes it a creeper: mottled green with the face left
# unlit, as black pixels are just unlit LEDs. A narrow column like the game's mob, whose body is its tallest part,
# so the face is simplified to two eyes and a mouth to leave room for it
_CREEPER_SPRITE = [
    "GEGGE",
    "G.G.G",
    "GG.GG",
    "EGGEG",
    "GEGGE",
    "GGEGG",
    "EG.GE",
]

# thanksgiving turkey, side on and facing its direction of travel: a fanned tail of red, orange, and yellow
# feathers behind a brown body, a red head and wattle, and a yellow beak. As tall as a row, so it walks the road
_TURKEY_SPRITE = [
    ".RAY.....RR.",
    "RAYHH....RRY",
    "RAYHHHHHHRR.",
    "RAYHHHHHHH..",
    ".RAHHHHHHH..",
    "..RHHHHHH...",
    "....Y..Y....",
]

# thanksgiving mayflower: two wooden masts of cream sails with red pennants, a bowsprit out front, and a brown hull
# with a raised stern, sailing on a strip of blue water where the other sprites have wheels
_MAYFLOWER_SPRITE = [
    "....R...R....",
    "...CCC.CCC...",
    "...CCC.CCC..H",
    "HH..H...H..H.",
    "HHHHHHHHHHHH.",
    ".HHHHHHHHHH..",
    "..BBBBBBBBB..",
]

# thanksgiving pumpkin pie, a slice side on with its point leading: orange filling and a dollop of cream on a
# brown crust. Shorter than a row, so it slides along the road below the tops of the taller sprites
_PUMPKIN_PIE_SPRITE = [
    ".CC.........",
    "HAAAA.......",
    "HAAAAAAA....",
    "HAAAAAAAAAA.",
    "HHHHHHHHHHHH",
]

# thanksgiving autumn leaf, tilted as it blows along with a deep orange midrib running down into its stem, bottom
# rows left transparent so it flies above the road like the bat
_AUTUMN_LEAF_SPRITE = [
    "...AAY.",
    "..AAOA.",
    ".AAOAA.",
    ".AOAA..",
    ".H.....",
    ".......",
    ".......",
]

# rocky out of water: the last drop of water in the house, fleeing ahead of Rocky with a worried face. Bottom row left
# transparent, so it hops along above the road
_WATER_DROP_SPRITE = [
    "..T..",
    ".TTT.",
    "TTTTT",
    "T.T.T",
    "TT.TT",
    ".TTT.",
    ".....",
]

# rocky out of water: Rocky, the house's robot vacuum, angry. He is black, and black is an unlit LED, so his body is
# dark gray under a lighter rim, with a silver lidar turret and front bumper. Red eyes in a scowl, a red anger mark
# above his rim, and a dry brown mop pad. His wheels are the bottom row, so he drives on the road
_ROCKY_ANGRY_SPRITE = [
    "...........R.",
    ".....SSSS.R.R",
    ".KKKKKKKKKKK.",
    "DDDDRDDDDDDRS",
    "DDDDDRRDDRRDS",
    "DDDDDDDDDDDDS",
    ".KK.HHHHH.KK.",
]

# rocky out of water: a rough-edged tumbleweed rolling behind him, since the floor is a desert now
_TUMBLEWEED_SPRITE = [
    "H...A..",
    ".AHHAH.",
    "AH.A.HA",
    ".HA.AH.",
    "HA.H.AH",
    ".HAHHA.",
    "..H..A.",
]

# rocky out of water: a cactus bringing up the rear of the desert
_CACTUS_SPRITE = [
    "..G..",
    "G.G..",
    "G.G.G",
    "GGG.G",
    "..GGG",
    "..G..",
    "..G..",
]

# rocky refilled: Rocky happy, with cyan eyes closed into a smile and a wet blue mop pad
_ROCKY_HAPPY_SPRITE = [
    ".....SSSS....",
    ".KKKKKKKKKKK.",
    "DDDDDTDDDDTDS",
    "DDDDTDTDDTDTS",
    "DDDDDDDDDDDDS",
    ".KK.BBBBB.KK.",
]

# rocky refilled: the water drop, smiling now that it is home, hopping along behind him
_WATER_DROP_HAPPY_SPRITE = [
    "..T..",
    ".TTT.",
    "TTTTT",
    "T.T.T",
    "T...T",
    ".TTT.",
    ".....",
]

# christmas rudolph, leading the sleigh: a brown reindeer with antlers, a cream tail and a red nose. His legs
# gallop between frames
_RUDOLPH_SPRITE = [
    ".......H.H.",
    "........H..",
    "........HHR",
    "C.HHHHHHHH.",
    ".HHHHHHHH..",
    ".H.H...H.H.",
    ".H.H...H.H.",
]

_RUDOLPH_SECOND_FRAME = [
    ".......H.H.",
    "........H..",
    "........HHR",
    "C.HHHHHHHH.",
    ".HHHHHHHH..",
    ".H.H...H.H.",
    "H...H.H...H",
]

# christmas reindeer, as rudolph with a brown nose, galloping out of step with him
_REINDEER_SPRITE = [
    ".......H.H.",
    "........H..",
    "........HHH",
    "C.HHHHHHHH.",
    ".HHHHHHHH..",
    ".H.H...H.H.",
    "H...H.H...H",
]

_REINDEER_SECOND_FRAME = [
    ".......H.H.",
    "........H..",
    "........HHH",
    "C.HHHHHHHH.",
    ".HHHHHHHH..",
    ".H.H...H.H.",
    ".H.H...H.H.",
]

# christmas sleigh: santa in a red hat and white beard beside a brown sack of toys, riding a red sleigh on
# gold runners
_SLEIGH_SPRITE = [
    "......RRW.....",
    ".HH..WWWW.....",
    "HHHH.FFFW.....",
    "RRRRRWWWWRR.RR",
    "RRRRRRRRRRRRR.",
    ".RRRRRRRRRRR..",
    "YYYYYYYYYYYYYY",
]

# christmas present bringing up the rear: a green box tied with a red ribbon and bow
_GIFT_SPRITE = [
    ".R...R.",
    "..R.R..",
    "GGGRGGG",
    "GGGRGGG",
    "RRRRRRR",
    "GGGRGGG",
    "GGGRGGG",
]

# new year's firework bursting in gold, white, and magenta, its sparks twinkling between frames. Bottom rows
# left transparent, so it bursts above the road
_FIREWORK_SPRITE = [
    "Y..W..Y",
    ".Y.X.Y.",
    "WX.Y.XW",
    ".Y.X.Y.",
    "Y..W..Y",
    ".......",
    ".......",
]

_FIREWORK_SECOND_FRAME = [
    "W..X..W",
    ".W.Y.W.",
    "XY.W.YX",
    ".W.Y.W.",
    "W..X..W",
    ".......",
    ".......",
]

# new year's rocket streaking toward its firework, gold with a white nose and a spark trail that flickers
_GOLD_ROCKET_SPRITE = [
    "Y.X........",
    ".A..YYYYW..",
    "X.AYYYYYYWW",
    ".A..YYYYW..",
    "Y.X........",
    "...........",
    "...........",
]

_GOLD_ROCKET_SECOND_FRAME = [
    "X.Y........",
    ".Y..YYYYW..",
    "Y.YYYYYYYWW",
    ".Y..YYYYW..",
    "X.Y........",
    "...........",
    "...........",
]

# new year's champagne cork flying ahead of a stream of foam that ripples between frames
_CORK_SPRITE = [
    "W..W......",
    ".W..W..FF.",
    "WWWWWWFFFF",
    ".W..W..FF.",
    "W..W......",
    "..........",
    "..........",
]

_CORK_SECOND_FRAME = [
    ".W..W.....",
    "W..W...FF.",
    "WWWWWWFFFF",
    "W..W...FF.",
    ".W..W.....",
    "..........",
    "..........",
]

# new year's party bus: purple in a party hat, its window lights and streamers blinking between gold and
# magenta
_PARTY_BUS_SPRITE = [
    ".........X....",
    "........XYX...",
    "YPPPPPPPPPPPP.",
    "XPYXPYXPYXPYP.",
    "YPPPPPPPPPPPW.",
    ".PPPPPPPPPPPP.",
    "..KK......KK..",
]

_PARTY_BUS_SECOND_FRAME = [
    ".........Y....",
    "........YXY...",
    "XPPPPPPPPPPPP.",
    "YPXYPXYPXYPXP.",
    "XPPPPPPPPPPPW.",
    ".PPPPPPPPPPPP.",
    "..KK......KK..",
]

# snowboarding snowflake drifting above the road
_SNOWFLAKE_SPRITE = [
    "W.W.W",
    ".WWW.",
    "WW.WW",
    ".WWW.",
    "W.W.W",
    ".....",
    ".....",
]

# snowboarding rider, side on: a blue helmet and cyan goggles, an orange jacket with arms out for balance,
# dark pants, and a red board for wheels
_SNOWBOARDER_SPRITE = [
    ".....BB...",
    ".....TB...",
    "..AAAAAA..",
    ".A..AA..A.",
    "....DD....",
    "...D..D...",
    ".RRRRRRRR.",
]

# snowboarding snowman bringing up the rear: a dark top hat, a carrot nose, and a red scarf
_SNOWMAN_SPRITE = [
    "..DDD..",
    ".DDDDD.",
    "..WWWA.",
    "..RRR..",
    ".WWWWW.",
    ".WWWWW.",
    "..WWW..",
]

# mlk weekend dove of peace leading the flock with an olive branch in its beak, flapping between frames.
# Flies above the road
_DOVE_SPRITE = [
    "..WWW....",
    "..WWWW.WW",
    "WWWWWWWWY",
    ".WWWWWWG.",
    "......GG.",
    ".........",
    ".........",
]

_DOVE_SECOND_FRAME = [
    ".........",
    ".......WW",
    "WWWWWWWWY",
    ".WWWWWWG.",
    "..WWW.GG.",
    "...W.....",
    ".........",
]

# mlk weekend dove, flapping wings up first
_DOVE_UP_SPRITE = [
    "..WWW....",
    "..WWWW.WW",
    "WWWWWWWWY",
    ".WWWWWW..",
    ".........",
    ".........",
    ".........",
]

_DOVE_UP_SECOND_FRAME = [
    ".........",
    ".......WW",
    "WWWWWWWWY",
    ".WWWWWW..",
    "..WWW....",
    "...W.....",
    ".........",
]

# mlk weekend dove, flapping wings down first so it beats out of step with a DOVE_UP beside it
_DOVE_DOWN_SPRITE = [
    ".........",
    ".......WW",
    "WWWWWWWWY",
    ".WWWWWW..",
    "..WWW....",
    "...W.....",
    ".........",
]

_DOVE_DOWN_SECOND_FRAME = [
    "..WWW....",
    "..WWWW.WW",
    "WWWWWWWWY",
    ".WWWWWW..",
    ".........",
    ".........",
    ".........",
]

# lunar new year red lantern with gold ribs and tassels, floating above the road
_LANTERN_SPRITE = [
    "..Y..",
    ".RRR.",
    "RYRYR",
    "RYRYR",
    ".RRR.",
    "..Y..",
    ".....",
]

# lunar new year dragon dance: a long red and gold dragon with a white eye, held up by dancers whose
# legs step between frames
_DRAGON_SPRITE = [
    ".......RR.......RR.........YY..",
    "YY...RRYYRR...RRYYRR......RYRRY",
    "RRYRRYY..YYRRYY..YYRR...RRRRWRR",
    ".RRYY......YY......YYRRRYYRRRRY",
    "..R...........................R",
    "...D..D...D..D...D..D....D..D..",
    "..D....D.D....D.D....D..D....D.",
]

_DRAGON_SECOND_FRAME = [
    ".......RR.......RR.........YY..",
    "YY...RRYYRR...RRYYRR......RYRRY",
    "RRYRRYY..YYRRYY..YYRR...RRRRWRR",
    ".RRYY......YY......YYRRRYYRRRRY",
    "..R...........................R",
    "...D..D...D..D...D..D....D..D..",
    "...D..D...D..D...D..D....D..D..",
]

# valentine's arrow flying ahead of the love train: a heart for its head and pink fletching
_CUPID_ARROW_SPRITE = [
    "N..N......RR..",
    ".N..N.....RRR.",
    "..SSSSSSSS.RRR",
    ".N..N.....RRR.",
    "N..N......RR..",
    "..............",
    "..............",
]

# valentine's love train: a bart-style car in pink with a red stripe
_LOVE_TRAIN_SPRITE = [
    "..NNNNNNNNNNNN..",
    ".NNNNNNNNNNNNNN.",
    ".NDDNNDDNNDDNNN.",
    ".NRRRRRRRRRRRRN.",
    ".NNNNNNNNNNNNNW.",
    ".NNNNNNNNNNNNNN.",
    "..KK........KK..",
]

# valentine's red rose on a green stem, laid along the road
_ROSE_SPRITE = [
    "........RR.",
    ".......RRRR",
    ".....G.RRR.",
    "....G.GGR..",
    "GGGGGGG....",
    "...........",
    "...........",
]

# valentine's heart beating between a big and a small frame, floating above the road
_HEART_SPRITE = [
    ".RR.RR.",
    "RRRRRRR",
    "RRRRRRR",
    ".RRRRR.",
    "..RRR..",
    "...R...",
    ".......",
]

_HEART_SECOND_FRAME = [
    ".......",
    "..R.R..",
    ".RRRRR.",
    "..RRR..",
    "...R...",
    ".......",
    ".......",
]

# st. patrick's shamrock blowing along above the road: three notched leaves on a dark green stem
_SHAMROCK_SPRITE = [
    "..GG.GG..",
    "..GGGGG..",
    "GG.GGG.GG",
    "GGGG.GGGG",
    ".GG.E.GG.",
    "...E.....",
    ".........",
]

# st. patrick's leprechaun running with his gold: a green hat with a gold buckle, an orange beard, and
# legs that run between frames
_LEPRECHAUN_SPRITE = [
    "..GGG..",
    "..GYG..",
    ".GGGGG.",
    "..FFF..",
    "..AAAF.",
    ".GGGG..",
    ".G..G..",
]

_LEPRECHAUN_SECOND_FRAME = [
    "..GGG..",
    "..GYG..",
    ".GGGGG.",
    "..FFF..",
    "..AAAF.",
    ".GGGG..",
    "..GG...",
]

# st. patrick's gold coin rolling out of the leprechaun's pot, spinning from its face to its edge
_GOLD_COIN_SPRITE = [
    ".YYY.",
    "YYAYY",
    "YAYAY",
    "YYAYY",
    ".YYY.",
]

_GOLD_COIN_SECOND_FRAME = [
    "..Y..",
    ".YAY.",
    ".YAY.",
    ".YAY.",
    "..Y..",
]

# st. patrick's gold coin, spinning edge first so it turns out of step with a GOLD_COIN beside it
_GOLD_COIN_EDGE_SPRITE = [
    "..Y..",
    ".YAY.",
    ".YAY.",
    ".YAY.",
    "..Y..",
]

_GOLD_COIN_EDGE_SECOND_FRAME = [
    ".YYY.",
    "YYAYY",
    "YAYAY",
    "YYAYY",
    ".YYY.",
]

# easter bunny hopping, in the air in one frame and landed in the other, with pink ears
_BUNNY_SPRITE = [
    ".....W.W.",
    ".....NWN.",
    ".....WWW.",
    "..WWWWWWD",
    "WWWWWWW..",
    ".WWWWWW..",
    ".........",
]

_BUNNY_SECOND_FRAME = [
    ".........",
    ".....W.W.",
    ".....NWN.",
    ".....WWW.",
    "..WWWWWWD",
    "WWWWWWW..",
    ".WWWWWW..",
]

# easter egg striped in cyan, gold, and pink
_EGG_SPRITE = [
    "..TT..",
    ".TTTT.",
    "YYYYYY",
    "NNNNNN",
    "TTTTTT",
    ".YYYY.",
    "..NN..",
]

# easter chick: yellow with an orange beak and feet
_CHICK_SPRITE = [
    "..YY.",
    ".YYDA",
    ".YYY.",
    "YYYY.",
    "YYYY.",
    ".YY..",
    ".A.A.",
]

# pride rainbow flag flying from a silver pole
_PRIDE_FLAG_SPRITE = [
    "RRRRRRRRS",
    "AAAAAAAAS",
    "YYYYYYYYS",
    "GGGGGGGGS",
    "BBBBBBBBS",
    "VVVVVVVVS",
    "........S",
]

# pride rainbow bus: the muni bus in rainbow stripes with dark windows
_RAINBOW_BUS_SPRITE = [
    ".RRRRRRRRRRRR.",
    ".AAAAAAAAAAAA.",
    ".YDDYDDYDDYDY.",
    ".GDDGDDGDDGDG.",
    ".BBBBBBBBBBBW.",
    ".VVVVVVVVVVVV.",
    "..KK......KK..",
]

# pride rainbow streetcar: the f-line streetcar in rainbow stripes with dark windows
_RAINBOW_STREETCAR_SPRITE = [
    "..RRRRRRRRRRRR..",
    ".AAAAAAAAAAAAAA.",
    ".YDDYDDYDDYDDYY.",
    ".GDDGDDGDDGDDGG.",
    ".BBBBBBBBBBBBBB.",
    ".VVVVVVVVVVVVVV.",
    "..KK........KK..",
]

# independence day firework bursting in red, white, and blue, its colors swapping between frames. Bursts
# above the road
_FIREWORK_USA_SPRITE = [
    "R..W..B",
    ".R.W.B.",
    "WWW.WWW",
    ".B.W.R.",
    "B..W..R",
    ".......",
    ".......",
]

_FIREWORK_USA_SECOND_FRAME = [
    "B..W..R",
    ".B.W.R.",
    "WWW.WWW",
    ".R.W.B.",
    "R..W..B",
    ".......",
    ".......",
]

# independence day rocket, red and white with a flame that flickers between frames
_ROCKET_SPRITE = [
    "..........",
    "A.RRRRRW..",
    "YAWWWWWRW.",
    "A.RRRRRW..",
    "..........",
    "..........",
    "..........",
]

_ROCKET_SECOND_FRAME = [
    "..........",
    "Y.RRRRRW..",
    "AYWWWWWRW.",
    "Y.RRRRRW..",
    "..........",
    "..........",
    "..........",
]

# independence day bald eagle: brown wings flapping between frames, a white head and tail, a gold beak
_EAGLE_SPRITE = [
    ".HHH.......",
    "..HHHH..WW.",
    "WWHHHHHHWWY",
    "...HHHH....",
    "...........",
    "...........",
    "...........",
]

_EAGLE_SECOND_FRAME = [
    "...........",
    "........WW.",
    "WWHHHHHHWWY",
    "..HHHHHH...",
    "..HHHH.....",
    ".HHH.......",
    "...........",
]

# labor day dump truck: yellow with a load of brown dirt
_DUMP_TRUCK_SPRITE = [
    "..............",
    "HHHHHHH.......",
    "YYYYYYYY.YYY..",
    "YYYYYYYY.YDDY.",
    "YYYYYYYYYYYYYW",
    ".KKKKKKKKKKKK.",
    "..KK.KK...KK..",
]

# labor day cement mixer: a silver drum whose red stripes turn between frames, and a red cab
_CEMENT_MIXER_SPRITE = [
    "..............",
    "...SSSSS......",
    ".SSRSSRSS.RRR.",
    ".SRSSRSSR.RDDR",
    "..SSSSSS..RRRW",
    ".KKKKKKKKKKKK.",
    "..KK.KK...KK..",
]

_CEMENT_MIXER_SECOND_FRAME = [
    "..............",
    "...SSSSS......",
    ".SSSRSSRS.RRR.",
    ".SSRSSRSS.RDDR",
    "..SSSSSS..RRRW",
    ".KKKKKKKKKKKK.",
    "..KK.KK...KK..",
]

# labor day excavator: an orange cab on gray tracks, its arm reaching forward to a gold bucket
_EXCAVATOR_SPRITE = [
    ".......AAA....",
    "......A...A...",
    ".AAAAAA....A..",
    ".ADDAAA....YY.",
    ".AAAAAA.....Y.",
    "KKKKKKKK......",
    ".KSKSKSK......",
]

# fleet week blue angel: a navy blue jet with a gold stripe and a faint contrail fading behind it. Flies
# above the road
_BLUE_ANGEL_SPRITE = [
    "........B.........",
    ".......BB.........",
    "DDDLLLBBBBBBBBBBD.",
    ".......YYYYYYYYBBB",
    ".........BBB......",
    "..................",
    "..................",
]

# fleet week navy ship, gray on a strip of blue water
_NAVY_SHIP_SPRITE = [
    "........K.......",
    ".......KKK......",
    "......KKKKK.....",
    "..KKKKKKKKKKK...",
    ".SSSSSSSSSSSSSS.",
    "..SSSSSSSSSSSSS.",
    "...BBBBBBBBBBB..",
]

# halloween bat's second frame, wings down, so it flaps
_BAT_SECOND_FRAME = [
    "...P.P...",
    "...RPR...",
    "PPPPPPPPP",
    "PP.PPP.PP",
    "P...P...P",
    ".........",
    ".........",
]

# april fools: the normal convoy upside down, wheels in the air and roofs on the road
_UPSIDE_DOWN_BUS_SPRITE = _BUS_SPRITE[::-1]
_UPSIDE_DOWN_STREETCAR_SPRITE = _STREETCAR_SPRITE[::-1]
_UPSIDE_DOWN_SUBWAY_CAR_SPRITE = _SUBWAY_CAR_SPRITE[::-1]

# these keys are the names DEPARTURE_ANIMATION_SPRITES and the convoy animation accept, keep ENVIRONMENT.md's
# list of valid sprite names in sync
SPRITES_BY_NAME = {
    "BUS": _BUS_SPRITE,
    "STREETCAR": _STREETCAR_SPRITE,
    "SUBWAY_CAR": _SUBWAY_CAR_SPRITE,
    "GHOST_BUS": _GHOST_BUS_SPRITE,
    "PUMPKIN_COACH": _PUMPKIN_COACH_SPRITE,
    "HEARSE": _HEARSE_SPRITE,
    "BAT": _BAT_SPRITE,
    "CHICKEN_JOCKEY": _CHICKEN_JOCKEY_SPRITE,
    "PIG": _PIG_SPRITE,
    "COW": _COW_SPRITE,
    "CREEPER": _CREEPER_SPRITE,
    "TURKEY": _TURKEY_SPRITE,
    "MAYFLOWER": _MAYFLOWER_SPRITE,
    "PUMPKIN_PIE": _PUMPKIN_PIE_SPRITE,
    "AUTUMN_LEAF": _AUTUMN_LEAF_SPRITE,
    "WATER_DROP": _WATER_DROP_SPRITE,
    "ROCKY_ANGRY": _ROCKY_ANGRY_SPRITE,
    "TUMBLEWEED": _TUMBLEWEED_SPRITE,
    "CACTUS": _CACTUS_SPRITE,
    "ROCKY_HAPPY": _ROCKY_HAPPY_SPRITE,
    "WATER_DROP_HAPPY": _WATER_DROP_HAPPY_SPRITE,
    "RUDOLPH": _RUDOLPH_SPRITE,
    "REINDEER": _REINDEER_SPRITE,
    "SLEIGH": _SLEIGH_SPRITE,
    "GIFT": _GIFT_SPRITE,
    "FIREWORK": _FIREWORK_SPRITE,
    "GOLD_ROCKET": _GOLD_ROCKET_SPRITE,
    "CORK": _CORK_SPRITE,
    "PARTY_BUS": _PARTY_BUS_SPRITE,
    "SNOWFLAKE": _SNOWFLAKE_SPRITE,
    "SNOWBOARDER": _SNOWBOARDER_SPRITE,
    "SNOWMAN": _SNOWMAN_SPRITE,
    "DOVE": _DOVE_SPRITE,
    "DOVE_UP": _DOVE_UP_SPRITE,
    "DOVE_DOWN": _DOVE_DOWN_SPRITE,
    "LANTERN": _LANTERN_SPRITE,
    "DRAGON": _DRAGON_SPRITE,
    "CUPID_ARROW": _CUPID_ARROW_SPRITE,
    "LOVE_TRAIN": _LOVE_TRAIN_SPRITE,
    "ROSE": _ROSE_SPRITE,
    "HEART": _HEART_SPRITE,
    "SHAMROCK": _SHAMROCK_SPRITE,
    "LEPRECHAUN": _LEPRECHAUN_SPRITE,
    "GOLD_COIN": _GOLD_COIN_SPRITE,
    "GOLD_COIN_EDGE": _GOLD_COIN_EDGE_SPRITE,
    "UPSIDE_DOWN_BUS": _UPSIDE_DOWN_BUS_SPRITE,
    "UPSIDE_DOWN_STREETCAR": _UPSIDE_DOWN_STREETCAR_SPRITE,
    "UPSIDE_DOWN_SUBWAY_CAR": _UPSIDE_DOWN_SUBWAY_CAR_SPRITE,
    "BUNNY": _BUNNY_SPRITE,
    "EGG": _EGG_SPRITE,
    "CHICK": _CHICK_SPRITE,
    "PRIDE_FLAG": _PRIDE_FLAG_SPRITE,
    "RAINBOW_BUS": _RAINBOW_BUS_SPRITE,
    "RAINBOW_STREETCAR": _RAINBOW_STREETCAR_SPRITE,
    "FIREWORK_USA": _FIREWORK_USA_SPRITE,
    "ROCKET": _ROCKET_SPRITE,
    "EAGLE": _EAGLE_SPRITE,
    "DUMP_TRUCK": _DUMP_TRUCK_SPRITE,
    "CEMENT_MIXER": _CEMENT_MIXER_SPRITE,
    "EXCAVATOR": _EXCAVATOR_SPRITE,
    "BLUE_ANGEL": _BLUE_ANGEL_SPRITE,
    "NAVY_SHIP": _NAVY_SHIP_SPRITE,
}

# the animated sprites' second frames. A convoy alternates each one with its frame in SPRITES_BY_NAME as it drives
_SECOND_FRAMES_BY_NAME = {
    "BAT": _BAT_SECOND_FRAME,
    "RUDOLPH": _RUDOLPH_SECOND_FRAME,
    "REINDEER": _REINDEER_SECOND_FRAME,
    "FIREWORK": _FIREWORK_SECOND_FRAME,
    "GOLD_ROCKET": _GOLD_ROCKET_SECOND_FRAME,
    "CORK": _CORK_SECOND_FRAME,
    "PARTY_BUS": _PARTY_BUS_SECOND_FRAME,
    "DOVE": _DOVE_SECOND_FRAME,
    "DOVE_UP": _DOVE_UP_SECOND_FRAME,
    "DOVE_DOWN": _DOVE_DOWN_SECOND_FRAME,
    "DRAGON": _DRAGON_SECOND_FRAME,
    "HEART": _HEART_SECOND_FRAME,
    "LEPRECHAUN": _LEPRECHAUN_SECOND_FRAME,
    "GOLD_COIN": _GOLD_COIN_SECOND_FRAME,
    "GOLD_COIN_EDGE": _GOLD_COIN_EDGE_SECOND_FRAME,
    "BUNNY": _BUNNY_SECOND_FRAME,
    "FIREWORK_USA": _FIREWORK_USA_SECOND_FRAME,
    "ROCKET": _ROCKET_SECOND_FRAME,
    "EAGLE": _EAGLE_SECOND_FRAME,
    "CEMENT_MIXER": _CEMENT_MIXER_SECOND_FRAME,
}


def validate_sprite(sprite_name: str, sprite: list[str]):
    """Raises a ValueError naming the sprite unless it can be drawn and mirrored safely

    Rows must share one width because mirroring reverses each row in place, and an unknown character would
    otherwise only fail mid-draw and take the display down with it
    """
    if not 0 < len(sprite) <= _MAX_SPRITE_ROWS:
        raise ValueError(f"Sprite {sprite_name} must have 1 to {_MAX_SPRITE_ROWS} rows, has {len(sprite)}")
    if len({len(row) for row in sprite}) != 1:
        raise ValueError(f"Sprite {sprite_name} rows must all be the same width")
    unknown_chars = {char for row in sprite for char in row if char != "." and char not in SPRITE_COLOR_LEGEND}
    if unknown_chars:
        raise ValueError(f"Sprite {sprite_name} uses characters missing from the legend: {sorted(unknown_chars)}")


def validate_second_frame(sprite_name: str, sprite: list[str], second_frame: list[str]):
    """Raises a ValueError naming the sprite unless its second frame is valid and the same size as its first, so a
    convoy's layout never shifts as its sprites animate"""
    validate_sprite(sprite_name, second_frame)
    if (len(second_frame), len(second_frame[0])) != (len(sprite), len(sprite[0])):
        raise ValueError(f"Sprite {sprite_name} second frame must be the same size as its first")


for _sprite_name, _sprite in SPRITES_BY_NAME.items():
    validate_sprite(_sprite_name, _sprite)
for _sprite_name, _second_frame in _SECOND_FRAMES_BY_NAME.items():
    validate_second_frame(_sprite_name, SPRITES_BY_NAME[_sprite_name], _second_frame)


def _sprite_frames(sprite_name: str):
    """A sprite's frames: its SPRITES_BY_NAME frame, then its second frame if it is animated"""
    second_frame = _SECOND_FRAMES_BY_NAME.get(sprite_name)
    return [SPRITES_BY_NAME[sprite_name]] + ([second_frame] if second_frame is not None else [])


@dataclass(frozen=True)
class Convoy:
    """A row of sprites laid out left to right as they appear on the display

    frames are each sprite's frames, one or two, x_offsets are each sprite's left edge relative to the convoy's left
    edge, width spans every sprite and the gaps between them, and height is the tallest sprite
    """

    frames: tuple[tuple[tuple[str, ...], ...], ...]
    x_offsets: tuple[int, ...]
    width: int
    height: int


# bounded since convoy animation requests choose their own sprites, so the possible inputs come from the network.
# The departure convoys are two of these and stay cached among the few recent requests
@lru_cache(maxsize=32)
def build_convoy(sprite_names: tuple[str, ...], direction: AnimationDirection):
    """Lays out the named sprites as a convoy driving in the given direction, the first name leading

    Args:
        sprite_names (tuple[str, ...]): names from SPRITES_BY_NAME, leading sprite first, a tuple so it can be cached
        direction (AnimationDirection): the direction the convoy drives

    Returns:
        Convoy: the laid out convoy
    """
    # sprites are drawn facing right and drive left to right with the leading sprite rightmost
    frames = [_sprite_frames(sprite_name) for sprite_name in reversed(sprite_names)]
    if direction == AnimationDirection.RIGHT_TO_LEFT:
        # mirror the sprites and reverse their order so the leading sprite still leads when driving right to left
        frames = [[[row[::-1] for row in frame] for frame in sprite_frames] for sprite_frames in reversed(frames)]

    x_offsets: list[int] = []
    next_x_offset = 0
    for sprite_frames in frames:
        x_offsets.append(next_x_offset)
        next_x_offset += len(sprite_frames[0][0]) + _VEHICLE_GAP_PIXELS
    return Convoy(
        frames=tuple(tuple(tuple(frame) for frame in sprite_frames) for sprite_frames in frames),
        x_offsets=tuple(x_offsets),
        width=next_x_offset - _VEHICLE_GAP_PIXELS,
        height=max(len(sprite_frames[0]) for sprite_frames in frames),
    )


def draw_sprite(canvas, sprite, x_pos: int, y_pos: int):
    """Draws a sprite onto a canvas with its top-left corner at (x_pos, y_pos)

    Args:
        canvas: canvas to draw the sprite onto, out of bounds pixels are clipped by SetPixel
        sprite: rows of sprite characters, see SPRITE_COLOR_LEGEND
        x_pos (int): x position of the top-left corner of the sprite
        y_pos (int): y position of the top-left corner of the sprite
    """
    for y_offset, row in enumerate(sprite):
        for x_offset, char in enumerate(row):
            if char != ".":
                canvas.SetPixel(x_pos + x_offset, y_pos + y_offset, *SPRITE_COLOR_LEGEND[char])


def draw_convoy(canvas, convoy: Convoy, x_pos: int, road_y_pos: int, frame_index: int = 0):
    """Draws a convoy with its left edge at x_pos, every sprite resting on the road line just above road_y_pos

    Sprites share a road line rather than a top edge so every wheel touches the same row of pixels whatever
    each sprite's height. frame_index counts up as the convoy drives, alternating each animated sprite's frames
    """
    for sprite_frames, sprite_x_offset in zip(convoy.frames, convoy.x_offsets):
        sprite = sprite_frames[frame_index % len(sprite_frames)]
        draw_sprite(canvas, sprite, x_pos + sprite_x_offset, road_y_pos - len(sprite))
