# -*- coding: utf-8 -*-
"""
竹子处理器
处理粪便竹子的生长和交互逻辑
"""

import random
from baseHandler import BaseHandler
from ... import modConfig


class BambooHandler(BaseHandler):
    """竹子方块处理器"""
    
    BLOCK_IDS = modConfig.POOP_BAMBOO_ID
    
    def on_destroy(self, args):
        """竹子被破坏"""
        fullName = args["fullName"]
        dimensionId = args["dimensionId"]
        x, y, z = args["x"], args["y"], args["z"]
        
        if fullName in modConfig.POOP_BAMBOO_ID:
            for eid in args["dropEntityIds"]:
                self.destroy_entity(eid)
            self.spawn_item({"newItemName": "minecraft:bamboo", "count": 1, "newAuxValue": 0}, 
                           dimensionId, (x, y, z))
            return True
        return False
    
    def on_random_tick(self, args):
        """竹子随机tick生长"""
        fullName = args["fullName"]
        x, y, z = args["posX"], args["posY"], args["posZ"]
        dimensionId = args["dimensionId"]
        
        if random.randint(1, 3) != 1:
            return False
        
        blockDict = self.get_block((x, y - 1, z), dimensionId)
        if blockDict["name"] == "minecraft:air":
            return True
        
        # 竹笋生长
        if fullName == "poopsky:bamboo_sapling":
            blockDict = self.get_block((x, y + 1, z), dimensionId)
            if blockDict["name"] == "minecraft:air":
                self.bamboo_grow(0, x, y, z, dimensionId)
            return True
        
        # 小叶子生长
        elif fullName == "poopsky:bamboo_small_leave":
            self.bamboo_grow(1, x, y, z, dimensionId)
            return True
        
        # 竹竿顶部生长
        elif fullName == "poopsky:bamboo_bamboo_stem":
            blockDict = self.get_block((x, y + 1, z), dimensionId)
            if blockDict["name"] == "minecraft:air":
                self.bamboo_grow(2, x, y, z, dimensionId)
            return True
        
        return False
    
    def on_use(self, args):
        """竹子被使用 - 骨粉效果"""
        pid = args["playerId"]
        blockName = args["blockName"]
        itemDict = args["itemDict"]
        dimensionId = args["dimensionId"]
        x, y, z = args["x"], args["y"], args["z"]
        
        if not itemDict:
            return False
        
        itemName = itemDict["newItemName"]
        
        # 粪便当骨粉用于竹子
        if itemName == "poopsky:poop" and blockName in modConfig.POOP_BAMBOO_ID:
            self.consume_item(pid, itemDict)
            self.call_client(pid, "OnItemUse", {})
            self.play_sound("item.bone_meal.use", pid)
            self.play_particle("poopsky:sapling_bone", (x, y, z), pid)
            
            if blockName == "poopsky:bamboo_sapling":
                blockDict = self.get_block((x, y + 1, z), dimensionId)
                if blockDict["name"] == "minecraft:air":
                    self.bamboo_grow(0, x, y, z, dimensionId)
            elif blockName == "poopsky:bamboo_leave":
                self.bamboo_grow(4, x, y, z, dimensionId)
            elif blockName == "poopsky:bamboo_small_leave":
                self.bamboo_grow(1, x, y, z, dimensionId)
            elif blockName == "poopsky:bamboo_bamboo_stem":
                self.bamboo_grow(3, x, y, z, dimensionId)
            return True
        
        # 竹子种在粪便块上
        elif itemName == "minecraft:bamboo" and blockName in modConfig.POOP_BLOCK_ID:
            if args["face"] == 1:
                blockDict = self.get_block((x, y + 1, z), dimensionId)
                if blockDict["name"] == "minecraft:air":
                    args["cancel"] = True
                    self.consume_item(pid, itemDict)
                    self.call_client(pid, "OnItemUse", {})
                    self.set_block((x, y + 1, z), {"name": "poopsky:bamboo_sapling"}, 0, dimensionId, True)
                    return True
        
        return False
    
    def on_projectile_hit(self, args):
        """粪便球命中竹子"""
        blockName = args.get("blockName")
        if not blockName or blockName not in modConfig.POOP_BAMBOO_ID:
            return False
        
        pid = args["srcId"]
        dimensionId = args["dimensionId"]
        x, y, z = args["blockPosX"], args["blockPosY"], args["blockPosZ"]
        
        self.play_sound("item.bone_meal.use", pid)
        self.play_particle("poopsky:sapling_bone", (x, y, z), pid)
        
        if blockName == "poopsky:bamboo_sapling":
            blockDict = self.get_block((x, y + 1, z), dimensionId)
            if blockDict["name"] == "minecraft:air":
                self.bamboo_grow(0, x, y, z, dimensionId)
        elif blockName == "poopsky:bamboo_leave":
            self.bamboo_grow(1, x, y, z, dimensionId)
        elif blockName == "poopsky:bamboo_bamboo_stem":
            self.bamboo_grow(3, x, y, z, dimensionId)
        
        return True
    
    def bamboo_grow(self, num, x, y, z, dimensionId):
        """
        竹子生长逻辑
        :param num: 生长模式
            0 - 竹笋变竹竿
            1 - 正常向上生长
            2 - 砍后重新生长
            3 - 骨粉催熟根部
            4 - 骨粉催熟顶部
        """
        # 竹笋变竹竿
        if num == 0:
            self.set_block((x, y, z), {"name": "poopsky:bamboo_bamboo_stem"}, 0, dimensionId, True)
            self.set_block((x, y + 1, z), {"name": "poopsky:bamboo_small_leave"}, 0, dimensionId, True)
        
        # 正常生长
        elif num == 1:
            palette = self.CF.CreateBlock(self.LID).GetBlockPaletteBetweenPos(
                dimensionId, (x, y, z), (x, y + 100, z)
            )
            dataDict = palette.SerializeBlockPalette()
            del dataDict["common"][("poopsky:bamboo_small_leave", 0)]
            if ("poopsky:bamboo_leave", 0) in dataDict["common"]:
                dataDict["common"][("poopsky:bamboo_bamboo_stem", 0)] = [0]
                dataDict["common"][("poopsky:bamboo_small_leave", 0)] = [1]
                dataDict["common"][("poopsky:bamboo_leave", 0)].append(
                    max(dataDict["common"][("poopsky:bamboo_leave", 0)]) + 1
                )
            else:
                dataDict["common"][("poopsky:bamboo_leave", 0)] = [1]
            self.CF.CreateBlock(-1).SetBlockByBlockPalette(palette, dimensionId, (x, y, z), 90, 0)
        
        # 砍后生长
        elif num == 2:
            palette = self.CF.CreateBlock(self.LID).GetBlockPaletteBetweenPos(
                dimensionId, (x, y, z), (x, y + 5, z)
            )
            dataDict = palette.SerializeBlockPalette()
            dataDict["common"][("poopsky:bamboo_small_leave", 0)] = [1]
            self.CF.CreateBlock(-1).SetBlockByBlockPalette(palette, dimensionId, (x, y, z), 90, 0)
        
        # 骨粉催熟根部
        elif num == 3:
            palette = self.CF.CreateBlock(self.LID).GetBlockPaletteBetweenPos(
                dimensionId, (x, y, z), (x, y + 100, z)
            )
            result = palette.GetLocalPosListOfBlocks("poopsky:bamboo_small_leave")
            if result:
                new_x, new_y, new_z = result[0]
                self.bamboo_grow(1, new_x + x, new_y + y, new_z + z, dimensionId)
            else:
                self.bamboo_grow(2, x, y, z, dimensionId)
        
        # 骨粉催熟顶部
        elif num == 4:
            self.set_block((x, y - 1, z), {"name": "poopsky:bamboo_bamboo_stem"}, 0, dimensionId, True, False)
            self.set_block((x, y, z), {"name": "poopsky:bamboo_small_leave"}, 0, dimensionId, True, False)
            self.set_block((x, y + 1, z), {"name": "poopsky:bamboo_leave"}, 0, dimensionId, True, False)
