# -*- coding: utf-8 -*-

# Mod名字
MOD_NAME = "PoopSky"

# Mod版本
MOD_VERSION = "1.0.0"

# 服务端系统
SERVER_SYSTEM = "ServerSystem"
SERVER_SYSTEM_PATH = MOD_NAME + "Scripts.server.serverListen.ServerListen"

# 客户端系统
CLIENT_SYSTEM = "ClientSystem"
CLIENT_SYSTEM_PATH = MOD_NAME + "Scripts.client.clientListen.ClientListen"

# Ui
UI_BASE_PATH = MOD_NAME + "Scripts.client.ui."

#拉屎厕所id
POOP_TOILET_ID = [ 
                "poopsky:toilet_oak",
                "poopsky:toilet_acacia",
                "poopsky:toilet_bamboo",
                "poopsky:toilet_big_oak",
                "poopsky:toilet_birch",
                "poopsky:toilet_cherry",
                "poopsky:toilet_crimson",
                "poopsky:toilet_jungle",
                "poopsky:toilet_mangrove",
                "poopsky:toilet_spruce",
                "poopsky:toilet_warped",
                "poopsky:toilet_stone",
                "poopsky:toilet_cobblestone",
                "poopsky:toilet_smooth_stone",
                "poopsky:toilet_stonebrick",
                "poopsky:toilet_stonebrick_mossy",
                "poopsky:toilet_cobblestone_mossy",
                "poopsky:toilet_black",
                "poopsky:toilet_blue",
                "poopsky:toilet_brown",
                "poopsky:toilet_cyan",
                "poopsky:toilet_gray",
                "poopsky:toilet_green",
                "poopsky:toilet_light_blue",
                "poopsky:toilet_lime",
                "poopsky:toilet_magenta",
                "poopsky:toilet_orange",
                "poopsky:toilet_pink",

                "poopsky:toilet_color",
                "poopsky:toilet_red",
                "poopsky:toilet_yellow",
                "poopsky:toilet_silver",
                "poopsky:toilet_purple",
                "poopsky:toilet_white",
                "poopsky:toilet_default",
                

            ]
#可变岩浆厕所id
TO_LAVA_TOILET_ID = [
    "poopsky:toilet_black",
                "poopsky:toilet_blue",
                "poopsky:toilet_brown",
                "poopsky:toilet_cyan",
                "poopsky:toilet_gray",
                "poopsky:toilet_green",
                "poopsky:toilet_light_blue",
                "poopsky:toilet_lime",
                "poopsky:toilet_magenta",
                "poopsky:toilet_orange",
                "poopsky:toilet_pink",

                "poopsky:toilet_color",
                "poopsky:toilet_red",
                "poopsky:toilet_yellow",
                "poopsky:toilet_silver",
                "poopsky:toilet_purple",
                "poopsky:toilet_white"
]
#岩浆厕所id
LAVA_TOILET_ID = [
                "poopsky:toilet_red_lava",
                "poopsky:toilet_yellow_lava",
                "poopsky:toilet_silver_lava",
                "poopsky:toilet_purple_lava",
                "poopsky:toilet_white_lava",
                "poopsky:toilet_black_lava",
                "poopsky:toilet_blue_lava",
                "poopsky:toilet_brown_lava",
                "poopsky:toilet_cyan_lava",
                "poopsky:toilet_gray_lava",
                "poopsky:toilet_green_lava",
                "poopsky:toilet_light_blue_lava",
                "poopsky:toilet_lime_lava",
                "poopsky:toilet_magenta_lava",
                "poopsky:toilet_orange_lava",
                "poopsky:toilet_pink_lava",
                "poopsky:toilet_color_lava"
]
#所有厕所id
ALL_TOILET_ID = POOP_TOILET_ID + TO_LAVA_TOILET_ID + LAVA_TOILET_ID

#粪便方块id
POOP_BLOCK_ID = ["poopsky:poop_block","poopsky:poop_block_2","poopsky:poop_block_3"]

#骨粉作用方块id
BONE_POWDER_BLOCK_ID = ["minecraft:wheat",
                        "minecraft:carrots",
                        "minecraft:potatoes",
                        "minecraft:pitcher_crop",
                        "minecraft:beetroot",
                        "minecraft:torchflower_crop",
                        "minecraft:melon_stem",
                        "minecraft:pumpkin_stem",
                        "minecraft:bamboo_sapling",
                        "minecraft:bamboo",
                        "minecraft:cocoa",
                        "minecraft:sweet_berry_bush",
                        "minecraft:cave_vines_plant",
                        "minecraft:cave_vines",
                        "minecraft:sea_pickle",
                        "minecraft:reeds",
                        "minecraft:bush",
                        "minecraft:firefly_bush",
                        "minecraft:short_dry_grass",
                        "minecraft:tall_dry_grass",
                        #花,凋灵玫瑰和火把花除外
                        "minecraft:dandelion",
                        "minecraft:azure_bluet",
                        "minecraft:red_tulip",
                        "minecraft:orange_tulip",
                        "minecraft:white_tulip",
                        "minecraft:pink_tulip",
                        "minecraft:poppy",
                        "minecraft:oxeye_daisy",
                        "minecraft:blue_orchid",
                        "minecraft:cornflower",
                        "minecraft:closed_eyeblossom",
                        "minecraft:open_eyeblossom",
                        "minecraft:allium",
                        "minecraft:lily_of_the_valley",
                        "minecraft:sunflower",
                        "minecraft:lilac",
                        "minecraft:peony",
                        "minecraft:pitcher_plant",
                       
                       "minecraft:pink_petals",
                       "minecraft:wildflowers",
                       "minecraft:short_grass",
                        "minecraft:tall_grass",
                        "minecraft:fern",
                        "minecraft:large_fern",
                        "minecraft:seagrass",
                        "minecraft:yellow_flower",
                        #树苗
                        "minecraft:oak_sapling",
                        "minecraft:spruce_sapling",
                        "minecraft:birch_sapling",
                        "minecraft:jungle_sapling",
                        "minecraft:acacia_sapling",
                        "minecraft:dark_oak_sapling",
                        "minecraft:mangrove_propagule",
                        "minecraft:cherry_sapling",
                        "minecraft:pale_oak_sapling",

                        "minecraft:azalea",
                        "minecraft:flowering_azalea",
                        "minecraft:red_mushroom",
                        "minecraft:brown_mushroom",
                        "minecraft:crimson_fungus",
                        "minecraft:warped_fungus",
                        "minecraft:kelp",
                        "minecraft:weeping_vines",
                        "minecraft:weeping_vines_plant",
                        "minecraft:twisting_vines",
                        "minecraft:twisting_vines_plant",
                        "minecraft:grass",
                        "minecraft:grass_block",
                        "minecraft:netherrack",
                        "minecraft:crimson_nylium",
                        "minecraft:warped_nylium",
                        "minecraft:moss_block",
                        "minecraft:pale_moss_block",
                        "minecraft:dirt_with_roots",
                        "minecraft:glow_lichen",
                        "minecraft:small_dripleaf_block",
                        "minecraft:big_dripleaf",
                        "minecraft:pale_hanging_moss"

                       
]

#粪便生成方块字典
POOP_PLANT_DICT = [{"name":"poopsky:poop_height1","aux":0},{"name":"poopsky:poop_height1","aux":0},{"name":"poopsky:poop_height1","aux":0},
                   {"name":"poopsky:poop_sapling"},{"name":"poopsky:bamboo_sapling"},{"name":"minecraft:air"},{"name":"minecraft:air"},
                   {"name":"minecraft:air"},{"name":"minecraft:air"},{"name":"minecraft:air"},{"name":"minecraft:air"}]

#粪便片id
POOP_HEIGHT_ID = ["poopsky:poop_height1","poopsky:poop_height2","poopsky:poop_height3","poopsky:poop_height4","poopsky:poop_height5",
"poopsky:poop_height6","poopsky:poop_height7"]

#粪便树可以种植的方块id
POOP_PLANTABLE_ID = ["poopsky:poop_block","poopsky:poop_block_2","poopsky:poop_block_3","minecraft:grass",
                     "minecraft:grass_block","minecraft:dirt"]

#粪便竹子方块id
POOP_BAMBOO_ID = ["poopsky:bamboo_small_leave","poopsky:bamboo_bamboo_stem","poopsky:bamboo_leave","poopsky:bamboo_sapling"]

#蛆作物id
MAGGOTS_CROP_ID = ["poopsky:maggots_state0","poopsky:maggots_state1","poopsky:maggots_state2","poopsky:maggots_state3","poopsky:maggots_state4",
                   "poopsky:maggots_state5","poopsky:maggots_state6","poopsky:maggots_state7"
]

#原版作物种子id
MINECRAFT_SEED_ID = ["minecraft:wheat_seeds","minecraft:potato","minecraft:poisonous_potato","minecraft:carrot",
                     "minecraft:beetroot_seeds","minecraft:melon_seeds","minecraft:pumpkin_seeds","minecraft:torchflower_seeds",
                     "minecraft:cactus","minecraft:sugar_cane","minecraft:cocoa_beans","minecraft:red_mushroom","minecraft:brown_mushroom",
                     "minecraft:sweet_berries","minecraft:glow_berries","minecraft:kelp","minecraft:sea_pickle",
                     "minecraft:nether_wart","minecraft:crimson_fungus","minecraft:warped_fungus","minecraft:bamboo"
]
#粪便桶可堆肥id
COMPOOPERS_ID = ["poopsky:compooper0","poopsky:compooper1","poopsky:compooper2"]

#原版树苗id
MINECRAFT_SAPLING_ID = ["minecraft:oak_sapling","minecraft:spruce_sapling","minecraft:birch_sapling","minecraft:jungle_sapling",
                       "minecraft:acacia_sapling","minecraft:dark_oak_sapling","minecraft:mangrove_propagule","minecraft:cherry_sapling"
]

#可堆粪便物品id
CAN_COMPOOP_ITEM_ID = ["poopsky:poop","poopsky:poop_bread","poopsky:poop_ball"] + POOP_BLOCK_ID + POOP_HEIGHT_ID

#可堆尿桶id
COMPOOPERS_LIQUD_ID = ["poopsky:compooper1_liqud","poopsky:compooper2_liqud","poopsky:compooper0"]

#所有堆粪桶id
ALL_COMPOOPER_ID = COMPOOPERS_ID + COMPOOPERS_LIQUD_ID + ["poopsky:compooper3","poopsky:compooper4","poopsky:compooper3_liqud","poopsky:compooper4_liqud"]

#粪便树叶
POOP_LEAF_ID = ["poopsky:poop_leave","poopsky:poop_leave_gold","poopsky:poop_leave_iron"]
