# -*- coding: utf-8 -*-
"""
粪便方块处理器
处理粪便方块、粪便片、粪便树相关逻辑：
- 粪便块破坏/放置
- 粪便片堆叠
- 粪便树苗生长
- 粪便骨粉效果
- 粪便树叶衰变
"""

import random
from itertools import chain
from baseHandler import BaseHandler
from ... import modConfig


class PoopBlockHandler(BaseHandler):
    """粪便方块处理器"""
    
    BLOCK_IDS = (modConfig.POOP_BLOCK_ID + modConfig.POOP_HEIGHT_ID + 
                 modConfig.POOP_LEAF_ID + ["poopsky:poop_sapling", "poopsky:poop_log",
                 "poopsky:dried_poop_block"])
    
    def on_destroy(self, args):
        """粪便方块被破坏"""
        fullName = args["fullName"]
        pid = args["playerId"]
        dimensionId = args["dimensionId"]
        x, y, z = args["x"], args["y"], args["z"]
        
        # 粪便树叶
        if fullName == "poopsky:poop_leave":
            for eid in args["dropEntityIds"]:
                self.destroy_entity(eid)
            itemDict = self.get_player_item(pid)
            if itemDict and itemDict["newItemName"] == "minecraft:shears":
                self.spawn_item({"newItemName": "poopsky:poop_leave", "count": 1, "newAuxValue": 0}, 
                               dimensionId, (x, y, z))
            else:
                self.spawn_item({"newItemName": "poopsky:maggots_seeds", "count": random.randint(0, 3), "newAuxValue": 0}, 
                               dimensionId, (x, y, z))
            return True
        
        # 粪便原木
        elif fullName == "poopsky:poop_log":
            for eid in args["dropEntityIds"]:
                self.destroy_entity(eid)
            itemDict = self.get_player_item(pid)
            # 检查精准采集附魔 (16,1)
            if itemDict and (16, 1) in itemDict.get("enchantData", []):
                self.spawn_item({"newItemName": "poopsky:poop_log", "count": 1, "newAuxValue": 0}, 
                               dimensionId, (x, y, z))
            else:
                self.spawn_item({"newItemName": "poopsky:spall", "count": random.randint(1, 10), "newAuxValue": 0}, 
                               dimensionId, (x, y, z))
            return True
        
        # 粪便块
        elif fullName in modConfig.POOP_BLOCK_ID:
            for eid in args["dropEntityIds"]:
                self.destroy_entity(eid)
            self.spawn_item({"newItemName": "poopsky:poop", "count": 1, "newAuxValue": 0}, 
                           dimensionId, (x, y, z))
            return True
        
        return False
    
    def on_try_place(self, args):
        """尝试放置粪便方块"""
        fullName = args["fullName"]
        dimensionId = args["dimensionId"]
        x, y, z = args["x"], args["y"], args["z"]
        
        # 粪便片不能叠放在粪便片上
        if fullName == "poopsky:poop_height1":
            blockDict = self.get_block((x, y - 1, z), dimensionId)
            if blockDict["name"] in modConfig.POOP_HEIGHT_ID:
                args["cancel"] = True
                return True
        
        # 粪便原木根据放置面设置朝向
        elif fullName == "poopsky:poop_log":
            face = args["face"]
            if face <= 1:
                args["auxData"] = 0
            elif 2 <= face <= 3:
                args["auxData"] = 2
            else:
                args["auxData"] = 4
            return True
        
        # 粪便块随机变体
        elif fullName in modConfig.POOP_BLOCK_ID:
            randomNum = random.randint(1, 10)
            if randomNum == 1:
                args["fullName"] = "poopsky:poop_block_2"
            elif randomNum == 2:
                args["fullName"] = "poopsky:poop_block_3"
            return True
        
        return False
    
    def on_random_tick(self, args):
        """粪便方块随机tick"""
        fullName = args["fullName"]
        x, y, z = args["posX"], args["posY"], args["posZ"]
        dimensionId = args["dimensionId"]
        
        # 粪便树苗生长
        if fullName == "poopsky:poop_sapling":
            if random.randint(1, 3) == 1:
                blockDict = self.get_block((x, y - 1, z), dimensionId)
                if blockDict["name"] == "minecraft:air":
                    return True
                # 检查空间是否足够
                sourcePalette = self.CF.CreateBlock(-1).GetBlockPaletteBetweenPos(
                    dimensionId, (x - 1, y + 1, z - 1), (x + 1, y + 5, z + 1)
                )
                if not sourcePalette:
                    self.CF.CreateGame(self.LID).PlaceStructure(
                        None, (x - 2, y - 1, z - 2), 
                        "poopsky:poop_tree{}".format(random.randint(1, 4)), 
                        dimensionId, 0
                    )
            return True
        
        # 粪便块在滴水石上方变成泥土
        elif fullName in modConfig.POOP_BLOCK_ID:
            if random.randint(1, 3) == 1:
                blockDict = self.get_block((x, y - 2, z), dimensionId)
                if blockDict and blockDict["name"] == "minecraft:pointed_dripstone":
                    self.set_block((x, y, z), {"name": "minecraft:dirt"}, 0, dimensionId, True)
            return True
        
        # 干燥粪便块在岩浆上变成沙子
        elif fullName == "poopsky:dried_poop_block":
            if random.randint(1, 3) == 1:
                blockDict = self.get_block((x, y + 1, z), dimensionId)
                if blockDict and blockDict["name"] == "minecraft:lava":
                    self.set_block((x, y, z), {"name": "minecraft:sand"}, 0, dimensionId, True)
                    # 给所有玩家成就
                    for pid in self.serverApi.GetPlayerList():
                        self.add_achievement(pid, "poopsky_sand", 1)
            return True
        
        # 粪便树叶衰变
        elif fullName in modConfig.POOP_LEAF_ID:
            sourcePalette = self.CF.CreateBlock(-1).GetBlockPaletteBetweenPos(
                dimensionId, (x - 3, y - 2, z - 3), (x + 3, y + 2, z + 3)
            )
            result = sourcePalette.GetLocalPosListOfBlocks("poopsky:poop_log")
            if not result:
                self.set_block((x, y, z), {"name": "minecraft:air"}, 1, dimensionId, True)
            return True
        
        return False
    
    def on_neighbor_changed(self, args):
        """粪便块邻接变化 - 生成村民"""
        blockName = args["blockName"]
        toBlockName = args["toBlockName"]
        dimensionId = args["dimensionId"]
        posX, posY, posZ = args["posX"], args["posY"], args["posZ"]
        neighborPosY = args["neighborPosY"]
        neighborPosX, neighborPosZ = args["neighborPosX"], args["neighborPosZ"]
        
        if blockName in modConfig.POOP_BLOCK_ID:
            if toBlockName == "minecraft:carved_pumpkin":
                # 检查南瓜是否在粪便块正上方
                if posY == neighborPosY - 1 and posX == neighborPosX and posZ == neighborPosZ:
                    # 生成村民
                    eid = self.server.CreateEngineEntityByTypeStr(
                        'minecraft:villager_v2', (posX, posY + 1, posZ + 0.25), (0, 0), dimensionId
                    )
                    # 给所有玩家成就
                    for pid in self.serverApi.GetPlayerList():
                        self.add_achievement(pid, "poopsky_villager", 1)
                    # 延迟检查村民
                    self.add_timer(1/20, self._check_village, {
                        "pos": (posX, posY, posZ), 
                        "dimensionId": dimensionId, 
                        "eid": eid
                    })
                    return True
        return False
    
    def _check_village(self, args):
        """检查并处理村民生成"""
        x, y, z = args["pos"]
        dimensionId = args["dimensionId"]
        eid = args["eid"]
        
        alive = self.CF.CreateGame(self.LID).IsEntityAlive(eid)
        if alive:
            dropList = self.CF.CreateEntityComponent(eid).GetEntitiesBySelector(
                "@e[type=item,r=3,x={},y={},z={}]".format(x, y, z)
            )
            self.set_block((x, y, z), {"name": "minecraft:air"}, 1, dimensionId, True)
            self.set_block((x, y + 1, z), {"name": "minecraft:air"}, 1, dimensionId, True)
            NewdropList = self.CF.CreateEntityComponent(eid).GetEntitiesBySelector(
                "@e[type=item,r=3,x={},y={},z={}]".format(x, y, z)
            )
            # 移除新生成的掉落物
            extra_eids = list(set(NewdropList) - set(dropList))
            for extra_eid in extra_eids:
                self.destroy_entity(extra_eid)
            self.CF.CreatePersistence(eid).SetPersistence(True)
    
    def on_use(self, args):
        """粪便方块被使用"""
        pid = args["playerId"]
        blockName = args["blockName"]
        itemDict = args["itemDict"]
        dimensionId = args["dimensionId"]
        x, y, z = args["x"], args["y"], args["z"]
        
        if not itemDict:
            return False
        
        itemName = itemDict["newItemName"]
        
        # 粪便当骨粉使用
        if itemName == "poopsky:poop":
            return self._handle_poop_fertilizer(args)
        
        # 粪便片堆叠
        elif itemName == "poopsky:poop_height1":
            if args["face"] == 1 and blockName in modConfig.POOP_HEIGHT_ID:
                args["cancel"] = True
                block_height = blockName[-1:]
                self.consume_item(pid, itemDict)
                self.call_client(pid, "OnItemUse", {})
                block_height = str(int(block_height) + 1)
                if block_height == '7':
                    self.set_block((x, y, z), {"name": "poopsky:poop_block"}, 0, dimensionId, True)
                else:
                    self.set_block((x, y, z), {"name": "poopsky:poop_height" + block_height}, 0, dimensionId, True)
                return True
        
        # 水瓶将粪便块变成苔藓块
        elif itemName == "minecraft:potion" and itemDict["newAuxValue"] == 0:
            if blockName in modConfig.POOP_BLOCK_ID:
                self.consume_item(pid, itemDict)
                self.call_client(pid, "OnItemUse", {})
                self.give_item(pid, {"newItemName": "minecraft:glass_bottle", "count": 1, "newAuxValue": 0})
                self.play_sound("cauldron.fillpotion", pid)
                self.set_block((x, y, z), {"name": "minecraft:moss_block"}, 0, dimensionId, True)
                self.play_sound("mob.dolphin.splash", pid)
                return True
        
        return False
    
    def _handle_poop_fertilizer(self, args):
        """处理粪便作为骨粉的效果"""
        pid = args["playerId"]
        blockName = args["blockName"]
        itemDict = args["itemDict"]
        dimensionId = args["dimensionId"]
        x, y, z = args["x"], args["y"], args["z"]
        
        # 对粪便块使用 - 催生植物
        if blockName in modConfig.POOP_BLOCK_ID:
            self.consume_item(pid, itemDict)
            self.call_client(pid, "OnItemUse", {})
            palette = self.CF.CreateBlock(pid).GetBlockPaletteBetweenPos(
                -1, (x - 3, y - 2, z - 3), (x + 3, y + 2, z + 3), False
            )
            results = [palette.GetLocalPosListOfBlocks(block_id) for block_id in modConfig.POOP_BLOCK_ID]
            poop_pos_list = list(chain.from_iterable(results))
            air_pos_list = palette.GetLocalPosListOfBlocks("minecraft:air")
            matched_A = self._find_matching_elements(poop_pos_list, air_pos_list)
            
            self.play_sound("item.bone_meal.use", pid)
            self.play_particle("poopsky:poop_bone", (x, y, z), pid)
            
            if matched_A:
                for new_x, new_y, new_z in matched_A:
                    self.set_block(
                        (new_x + x - 3, new_y + y - 2, new_z + z - 3),
                        random.choice(modConfig.POOP_PLANT_DICT), 0, dimensionId, True
                    )
            return True
        
        # 对粪便树苗使用 - 催熟
        elif blockName == "poopsky:poop_sapling":
            self.consume_item(pid, itemDict)
            self.call_client(pid, "OnItemUse", {})
            sourcePalette = self.CF.CreateBlock(pid).GetBlockPaletteBetweenPos(
                -1, (x - 1, y + 1, z - 1), (x + 1, y + 5, z + 1)
            )
            self.play_sound("item.bone_meal.use", pid)
            self.play_particle("poopsky:sapling_bone", (x, y, z), pid)
            if not sourcePalette:
                self.CF.CreateCommand(self.LID).SetCommand(
                    "/structure load poopsky:poop_tree{} {} {} {}".format(
                        random.randint(1, 4), x - 2, y - 1, z - 2
                    )
                )
            return True
        
        return False
    
    def _find_matching_elements(self, A, B):
        """找到B中在A正上方的位置"""
        qualified = []
        for point in B:
            x, y, z = point
            candidate = (x, y - 1, z)
            if candidate in A:
                qualified.append(point)
        return qualified
    
    def on_projectile_hit(self, args):
        """粪便球命中粪便方块"""
        blockName = args.get("blockName")
        if not blockName:
            return False
        
        pid = args["srcId"]
        dimensionId = args["dimensionId"]
        x, y, z = args["blockPosX"], args["blockPosY"], args["blockPosZ"]
        
        # 对粪便块使用
        if blockName in modConfig.POOP_BLOCK_ID:
            palette = self.CF.CreateBlock(pid).GetBlockPaletteBetweenPos(
                -1, (x - 3, y - 2, z - 3), (x + 3, y + 2, z + 3), False
            )
            results = [palette.GetLocalPosListOfBlocks(block_id) for block_id in modConfig.POOP_BLOCK_ID]
            poop_pos_list = list(chain.from_iterable(results))
            air_pos_list = palette.GetLocalPosListOfBlocks("minecraft:air")
            matched_A = self._find_matching_elements(poop_pos_list, air_pos_list)
            
            self.play_sound("item.bone_meal.use", pid)
            self.play_particle("poopsky:poop_bone", (x, y, z), pid)
            
            if matched_A:
                for new_x, new_y, new_z in matched_A:
                    self.set_block(
                        (new_x + x - 3, new_y + y - 2, new_z + z - 3),
                        random.choice(modConfig.POOP_PLANT_DICT), 0, dimensionId, True
                    )
            return True
        
        # 对粪便树苗使用
        elif blockName == "poopsky:poop_sapling":
            sourcePalette = self.CF.CreateBlock(pid).GetBlockPaletteBetweenPos(
                -1, (x - 1, y + 1, z - 1), (x + 1, y + 5, z + 1)
            )
            self.play_sound("item.bone_meal.use", pid)
            self.play_particle("poopsky:sapling_bone", (x, y, z), pid)
            if not sourcePalette:
                self.CF.CreateCommand(self.LID).SetCommand(
                    "/structure load poopsky:poop_tree{} {} {} {}".format(
                        random.randint(1, 4), x - 2, y - 1, z - 2
                    )
                )
            return True
        
        return False
