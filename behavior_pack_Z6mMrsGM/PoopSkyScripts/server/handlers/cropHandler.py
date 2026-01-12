# -*- coding: utf-8 -*-
"""
作物处理器
处理蛆作物和原版作物的骨粉效果
"""

import random
from baseHandler import BaseHandler
from ... import modConfig


class CropHandler(BaseHandler):
    """作物方块处理器"""
    
    BLOCK_IDS = modConfig.MAGGOTS_CROP_ID + modConfig.BONE_POWDER_BLOCK_ID
    
    def on_destroy(self, args):
        """蛆作物被破坏"""
        fullName = args["fullName"]
        dimensionId = args["dimensionId"]
        x, y, z = args["x"], args["y"], args["z"]
        
        if fullName in modConfig.MAGGOTS_CROP_ID:
            for eid in args["dropEntityIds"]:
                self.destroy_entity(eid)
            # 成熟的蛆作物掉落随机种子
            if fullName == "poopsky:maggots_state7":
                self.spawn_item({
                    "newItemName": random.choice(modConfig.MINECRAFT_SEED_ID),
                    "count": 1, 
                    "newAuxValue": 0
                }, dimensionId, (x, y, z))
            else:
                self.spawn_item({
                    "newItemName": "poopsky:maggots_seeds",
                    "count": 1, 
                    "newAuxValue": 0
                }, dimensionId, (x, y, z))
            return True
        return False
    
    def on_random_tick(self, args):
        """蛆作物随机tick生长"""
        fullName = args["fullName"]
        x, y, z = args["posX"], args["posY"], args["posZ"]
        dimensionId = args["dimensionId"]
        
        if fullName in modConfig.MAGGOTS_CROP_ID:
            if random.randint(1, 3) == 1:
                stage = fullName[-1]
                if stage == "7":
                    return True
                new_stage = int(stage) + 1
                self.set_block(
                    (x, y, z), 
                    {"name": "poopsky:maggots_state{}".format(new_stage)}, 
                    0, dimensionId, True
                )
            return True
        return False
    
    def on_use(self, args):
        """作物被使用 - 粪便骨粉效果"""
        pid = args["playerId"]
        blockName = args["blockName"]
        itemDict = args["itemDict"]
        dimensionId = args["dimensionId"]
        x, y, z = args["x"], args["y"], args["z"]
        face = args["face"]
        
        if not itemDict:
            return False
        
        itemName = itemDict["newItemName"]
        
        # 粪便对原版作物使用
        if itemName == "poopsky:poop" and blockName in modConfig.BONE_POWDER_BLOCK_ID:
            self._use_bone_meal(pid, itemDict, x, y, z, dimensionId, face)
            return True
        
        # 粪便对蛆作物使用
        if itemName == "poopsky:poop" and blockName in modConfig.MAGGOTS_CROP_ID:
            stage = blockName[-1]
            self.consume_item(pid, itemDict)
            self.call_client(pid, "OnItemUse", {})
            self.play_sound("item.bone_meal.use", pid)
            self.play_particle("poopsky:sapling_bone", (x, y, z), pid)
            new_stage = int(stage) + random.randint(1, 4)
            if new_stage > 6:
                new_stage = 7
            self.set_block(
                (x, y, z), 
                {"name": "poopsky:maggots_state" + str(new_stage)}, 
                0, dimensionId, True
            )
            return True
        
        # 浓稠药水将石头变成深板岩
        if itemName == "minecraft:potion" and itemDict["newAuxValue"] == 3:
            if blockName == "minecraft:stone":
                self.consume_item(pid, itemDict)
                self.call_client(pid, "OnItemUse", {})
                self.give_item(pid, {"newItemName": "minecraft:glass_bottle", "count": 1, "newAuxValue": 0})
                self.play_sound("cauldron.fillpotion", pid)
                self.set_block((x, y, z), {"name": "minecraft:deepslate"}, 0, dimensionId, True)
                self.play_sound("mob.dolphin.splash", pid)
                return True
        
        return False
    
    def _use_bone_meal(self, pid, itemDict, x, y, z, dimensionId, face):
        """使用骨粉效果（通过背包临时替换实现）"""
        self.consume_item(pid, itemDict)
        
        # 保存原物品
        temp = self.CF.CreateItem(pid).GetPlayerItem(
            self.serverApi.GetMinecraftEnum().ItemPosType.INVENTORY, 35, True
        )
        if not temp:
            temp = {'itemName': 'minecraft:bone_meal', 'count': 0}
        
        # 临时设置骨粉
        itemsDict = {'itemName': 'minecraft:bone_meal', 'count': 1}
        itemsDictMap = {(0, 35): itemsDict}
        self.CF.CreateItem(pid).SetPlayerAllItems(itemsDictMap)
        
        # 使用骨粉
        self.CF.CreateBlockInfo(pid).PlayerUseItemToPos(
            (x, y, z), 
            self.serverApi.GetMinecraftEnum().ItemPosType.INVENTORY, 
            35, face
        )
        
        # 恢复原物品
        NewitemsDictMap = {(0, 35): temp}
        self.CF.CreateItem(pid).SetPlayerAllItems(NewitemsDictMap)
    
    def on_projectile_hit(self, args):
        """粪便球命中作物"""
        blockName = args.get("blockName")
        if not blockName:
            return False
        
        pid = args["srcId"]
        dimensionId = args["dimensionId"]
        x, y, z = args["blockPosX"], args["blockPosY"], args["blockPosZ"]
        face = args.get("hitFace", 1)
        
        # 命中原版作物
        if blockName in modConfig.BONE_POWDER_BLOCK_ID:
            itemDict = self.get_player_item(pid)
            self._use_bone_meal_no_consume(pid, x, y, z, dimensionId, face)
            return True
        
        # 命中蛆作物
        if blockName in modConfig.MAGGOTS_CROP_ID:
            stage = blockName[-1]
            self.play_sound("item.bone_meal.use", pid)
            self.play_particle("poopsky:sapling_bone", (x, y, z), pid)
            new_stage = int(stage) + random.randint(1, 4)
            if new_stage > 6:
                new_stage = 7
            self.set_block(
                (x, y, z), 
                {"name": "poopsky:maggots_state" + str(new_stage)}, 
                0, dimensionId, True
            )
            return True
        
        return False
    
    def _use_bone_meal_no_consume(self, pid, x, y, z, dimensionId, face):
        """使用骨粉效果（不消耗物品）"""
        # 保存原物品
        temp = self.CF.CreateItem(pid).GetPlayerItem(
            self.serverApi.GetMinecraftEnum().ItemPosType.INVENTORY, 35, True
        )
        if not temp:
            temp = {'itemName': 'minecraft:bone_meal', 'count': 0}
        
        # 临时设置骨粉
        itemsDict = {'itemName': 'minecraft:bone_meal', 'count': 1}
        itemsDictMap = {(0, 35): itemsDict}
        self.CF.CreateItem(pid).SetPlayerAllItems(itemsDictMap)
        
        # 使用骨粉
        self.CF.CreateBlockInfo(pid).PlayerUseItemToPos(
            (x, y, z), 
            self.serverApi.GetMinecraftEnum().ItemPosType.INVENTORY, 
            35, face
        )
        
        # 恢复原物品
        NewitemsDictMap = {(0, 35): temp}
        self.CF.CreateItem(pid).SetPlayerAllItems(NewitemsDictMap)
