# -*- coding: utf-8 -*-
"""
堆肥桶处理器
处理堆肥桶的各种交互逻辑：
- 添加粪便/物品堆肥
- 添加尿液
- 添加水
- 收集产物
- 红石信号自动放置方块
"""

import random
from baseHandler import BaseHandler
from ... import modConfig


class CompooperHandler(BaseHandler):
    """堆肥桶方块处理器"""
    
    BLOCK_IDS = modConfig.ALL_COMPOOPER_ID
    
    def on_use(self, args):
        """堆肥桶被使用"""
        pid = args["playerId"]
        blockName = args["blockName"]
        itemDict = args["itemDict"]
        dimensionId = args["dimensionId"]
        x, y, z = args["x"], args["y"], args["z"]
        
        # 获取完成的堆肥桶产物
        if blockName == "poopsky:compooper4":
            self.call_client(pid, "OnItemUse", {})
            self.set_block((x, y, z), {"name": "poopsky:compooper0"}, 0, dimensionId, True)
            self.play_sound("block.composter.empty", pid)
            # 随机掉落树苗
            NewItemDict = {
                "newItemName": random.choice(modConfig.MINECRAFT_SAPLING_ID),
                "count": 1, 
                "newAuxValue": 0
            }
            self.spawn_item(NewItemDict, dimensionId, (x, y + 1, z))
            return True
        
        if not itemDict:
            return False
        
        itemName = itemDict["newItemName"]
        
        # 粪便/粪便片/粪便面包/粪便球作为堆肥原料
        if itemName == "poopsky:poop" and blockName in modConfig.COMPOOPERS_ID:
            return self._add_compost(pid, blockName, itemDict, x, y, z, dimensionId)
        
        elif itemName == "poopsky:poop_height1":
            if args["face"] == 1 and blockName in modConfig.COMPOOPERS_ID:
                return self._add_compost(pid, blockName, itemDict, x, y, z, dimensionId)
        
        elif itemName in modConfig.CAN_COMPOOP_ITEM_ID and blockName in modConfig.COMPOOPERS_ID:
            return self._add_compost(pid, blockName, itemDict, x, y, z, dimensionId)
        
        # 尿液瓶添加到堆肥桶
        elif itemName == "poopsky:urine_bottle" and blockName in modConfig.COMPOOPERS_LIQUD_ID:
            index = blockName.find("compooper")
            if index != -1:
                state = int(blockName[index + len("compooper")])
            self.consume_item(pid, itemDict)
            self.call_client(pid, "OnItemUse", {})
            self.give_item(pid, {"newItemName": "minecraft:glass_bottle", "count": 1, "newAuxValue": 0})
            new_stage = state + 1
            self.play_sound("cauldron.fillpotion", pid)
            self.set_block((x, y, z), {"name": "poopsky:compooper" + str(new_stage) + "_liqud"}, 0, dimensionId, True)
            return True
        
        # 空桶从堆肥桶取水
        elif itemName == "minecraft:bucket" and blockName == "poopsky:compooper4_liqud":
            self.consume_item(pid, itemDict)
            self.call_client(pid, "OnItemUse", {})
            self.give_item(pid, {"newItemName": "minecraft:water_bucket", "count": 1, "newAuxValue": 0})
            self.set_block((x, y, z), {"name": "poopsky:compooper0", "aux": 0}, 0, dimensionId, True)
            self.play_sound("cauldron.takepotion", pid)
            return True
        
        return False
    
    def _add_compost(self, pid, blockName, itemDict, x, y, z, dimensionId):
        """添加堆肥原料"""
        state = blockName[-1]
        self.play_particle("poopsky:sapling_bone", (x, y, z), pid)
        self.consume_item(pid, itemDict)
        self.call_client(pid, "OnItemUse", {})
        
        # 20%概率升级
        if random.randint(1, 5) == 1:
            new_stage = int(state) + 1
            self.play_sound("block.composter.fill_success", pid)
            self.set_block((x, y, z), {"name": "poopsky:compooper" + str(new_stage)}, 0, dimensionId, True)
            if new_stage == 3:
                self.add_timer(1, self._change_to_ready, {
                    "pos": (x, y, z), 
                    "dimensionId": dimensionId, 
                    "pid": pid
                })
        else:
            self.play_sound("block.composter.fill", pid)
        return True
    
    def _change_to_ready(self, args):
        """堆肥桶变为就绪状态"""
        pos = args["pos"]
        dimensionId = args["dimensionId"]
        pid = args["pid"]
        self.play_sound("block.composter.ready", pid)
        self.set_block(pos, {"name": "poopsky:compooper4"}, 0, dimensionId, True)
    
    def on_neighbor_changed(self, args):
        """堆肥桶邻接变化 - 尿液变水"""
        blockName = args["blockName"]
        toBlockName = args["toBlockName"]
        dimensionId = args["dimensionId"]
        neighborPosX = args["neighborPosX"]
        neighborPosY = args["neighborPosY"]
        neighborPosZ = args["neighborPosZ"]
        posX, posY = args["posX"], args["posY"]
        
        if blockName == "poopsky:compooper3_liqud":
            if toBlockName in ("minecraft:fire", "minecraft:lava"):
                if posY == neighborPosY + 1 and posX == neighborPosX:
                    self.add_timer(1, self._check_to_water, {
                        "pos": (neighborPosX, neighborPosY, neighborPosZ),
                        "dimensionId": dimensionId
                    })
                    return True
        return False
    
    def _check_to_water(self, args):
        """检查并将尿液变成水"""
        x, y, z = args["pos"]
        dimensionId = args["dimensionId"]
        blockDict = self.get_block((x, y, z), dimensionId)
        if blockDict["name"] == "minecraft:fire":
            blockDict = self.get_block((x, y + 1, z), dimensionId)
            if blockDict["name"] == "poopsky:compooper3_liqud":
                self.set_block((x, y + 1, z), {"name": "poopsky:compooper4_liqud"}, 0, dimensionId, True)
                self.CF.CreateCommand(self.LID).SetCommand(
                    "/playsound random.potion.brewed @a {} {} {}".format(x, y + 1, z)
                )
                self.CF.CreateCommand(self.LID).SetCommand(
                    "/particle minecraft:water_splash_particle {} {} {}".format(x, y + 2, z)
                )
    
    def on_redstone_changed(self, args):
        """红石信号变化 - 自动放置方块"""
        blockName = args["blockName"]
        if blockName not in modConfig.ALL_COMPOOPER_ID:
            return False
        
        newStrength = args["newStrength"]
        oldStrength = args["oldStrength"]
        posX, posY, posZ = args["posX"], args["posY"], args["posZ"]
        dimensionId = args["dimensionId"]
        
        # 红石信号从0变为非0时
        if oldStrength == 0 and newStrength > 0:
            BlockData = self.CF.CreateBlockInfo(self.LID).GetBlockEntityData(
                dimensionId, (posX, posY - 1, posZ)
            )
            if BlockData and 'Items' in BlockData:
                for itemDict in BlockData['Items']:
                    if "name" in itemDict:
                        itemName = itemDict['name']['__value__']
                    elif "Name" in itemDict:
                        itemName = itemDict['Name']['__value__']
                    else:
                        continue
                    
                    itemInfo = self.CF.CreateItem(self.LID).GetItemBasicInfo(itemName)
                    itemType = itemInfo.get("itemType")
                    
                    if itemType == "block":
                        self.set_block((posX, posY + 1, posZ), {"name": itemName}, 0, dimensionId, True)
                        # 减少物品数量
                        index = BlockData["Items"].index(itemDict)
                        count = BlockData["Items"][index]["Count"]['__value__'] - 1
                        if count <= 0:
                            del BlockData["Items"][index]
                        else:
                            BlockData["Items"][index]["Count"]['__value__'] = count
                        self.CF.CreateBlockInfo(self.LID).SetBlockEntityData(
                            dimensionId, (posX, posY - 1, posZ), BlockData
                        )
                        # 成就
                        for pid in self.serverApi.GetPlayerList():
                            self.add_achievement(pid, "poopsky_poop_pot_redstone", 1)
                        return True
        return False
