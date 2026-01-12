# -*- coding: utf-8 -*-
"""
物品处理器
处理物品使用、辣椒、药水等物品相关逻辑
"""

from baseHandler import BaseHandler
from ... import modConfig


class ItemHandler(BaseHandler):
    """物品处理器"""
    
    # 处理的物品ID列表
    ITEM_IDS = [
        "poopsky:dragon_breath_chili",  # 龙息辣椒
        "poopsky:poop",                  # 粪便
        "poopsky:poop_ball",             # 粪便球
        "poopsky:urine_bottle",          # 尿瓶
        "poopsky:poop_height1",          # 粪便片
        "poopsky:poop_bread",            # 粪便面包
        "minecraft:potion",              # 药水
        "minecraft:bucket",              # 桶
        "minecraft:glass_bottle",        # 玻璃瓶
        "minecraft:bamboo",              # 竹子
    ]
    
    def can_handle_item(self, itemName):
        """检查是否能处理该物品"""
        return itemName in self.ITEM_IDS or itemName in modConfig.CAN_COMPOOP_ITEM_ID
    
    def on_item_use_after(self, args):
        """物品使用后事件"""
        pid = args["entityId"]
        itemDict = args["itemDict"]
        itemName = itemDict["newItemName"]
        
        # 吃龙息辣椒着火
        if itemName == "poopsky:dragon_breath_chili":
            self.CF.CreateAttr(pid).SetEntityOnFire(10)
            return True
        
        return False
    
    def on_projectile_hit(self, args):
        """粪便球投掷物命中"""
        eid = args.get("id")
        if not eid:
            return False
        
        eid_str = self.CF.CreateEngineType(eid).GetEngineTypeStr()
        if eid_str != "poopsky:poop_ball":
            return False
        
        if args.get("hitTargetType") != "BLOCK":
            return False
        
        # 交给其他处理器处理具体的方块效果
        return False


class EffectHandler(BaseHandler):
    """效果处理器 - 处理玩家获得效果相关逻辑"""
    
    EFFECT_IDS = [
        "village_hero",           # 村庄英雄
        "poopsky:intestinal_spasm"  # 肠痉挛
    ]
    
    def on_add_effect(self, args):
        """添加效果事件"""
        pid = args["entityId"]
        effectName = args["effectName"]
        
        # 村庄英雄成就
        if effectName == "village_hero":
            self.add_achievement(pid, "poopsky_villager_hero", 1)
            return True
        
        return False


class InventoryHandler(BaseHandler):
    """背包处理器 - 处理背包物品变化相关逻辑"""
    
    def __init__(self, server):
        BaseHandler.__init__(self, server)
        # 玩家已拾取的树苗记录
        self.SaplingPick = {}
    
    def set_sapling_pick(self, data):
        """设置树苗拾取数据（从持久化数据恢复）"""
        self.SaplingPick = data
    
    def get_sapling_pick(self):
        """获取树苗拾取数据（用于持久化）"""
        return self.SaplingPick
    
    def on_inventory_changed(self, args):
        """背包物品改变事件"""
        pid = args["playerId"]
        newItemDict = args["newItemDict"]
        itemName = newItemDict["newItemName"]
        
        if pid not in self.SaplingPick:
            self.SaplingPick[pid] = []
        
        # 首次拾取树苗给予成就
        if itemName in modConfig.MINECRAFT_SAPLING_ID and itemName not in self.SaplingPick[pid]:
            self.SaplingPick[pid].append(itemName)
            self.add_achievement(pid, "poopsky_poop_pot_sapling", 1)
            return True
        
        return False


class AnvilHandler(BaseHandler):
    """铁砧处理器 - 处理铁砧落地相关逻辑"""
    
    def on_ground(self, args):
        """实体落地事件"""
        eid = args["id"]
        x, y, z = self.CF.CreatePos(eid).GetPos()
        dime = self.CF.CreateDimension(eid).GetEntityDimensionId()
        nbt = self.CF.CreateEntityDefinitions(eid).GetEntityNBTTags()
        
        blockName = ""
        if "FallingBlock" in nbt:
            if "name" in nbt["FallingBlock"]:
                blockName = nbt["FallingBlock"]["name"]["__value__"]
        
        if blockName != "minecraft:anvil":
            return False
        
        # 铁砧砸在厕所上生成粪便
        blockDict = self.get_block((x, y - 1, z), dime)
        if blockDict and blockDict["name"] in modConfig.ALL_TOILET_ID:
            itemDict = {'itemName': 'poopsky:poop', 'count': 88}
            self.spawn_item(itemDict, dime, (x, y, z))
        
        # 获取玩家用于实体选择器
        for pid in self.serverApi.GetPlayerList():
            if self.CF.CreateDimension(pid).GetEntityDimensionId() == dime:
                break
        
        # 查找附近的煤炭/木炭
        eid_list = self.CF.CreateEntityComponent(pid).GetEntitiesBySelector(
            "@e[type=item,r=1,x={},y={},z={}]".format(x + 0.5, y, z + 0.5)
        )
        
        # 煤炭变钻石
        for item_id in eid_list:
            itemDict = self.CF.CreateItem(self.LID).GetDroppedItem(item_id)
            if itemDict["newItemName"] in ("minecraft:coal", "minecraft:charcoal"):
                count = itemDict["count"]
                self.destroy_entity(item_id)
                newItemDict = {'itemName': 'minecraft:diamond', 'count': count}
                self.spawn_item(newItemDict, dime, (x, y, z))
        
        return True


class DimensionHandler(BaseHandler):
    """维度处理器 - 处理维度切换相关逻辑"""
    
    def on_dimension_change(self, args):
        """维度切换完成事件"""
        pid = args["playerId"]
        toDimensionId = args["toDimensionId"]
        
        # 进入下界
        if toDimensionId == 1:
            self.add_achievement(pid, "poopsky_neither", 1)
            return True
        
        # 进入末地
        elif toDimensionId == 2:
            self.add_achievement(pid, "poopsky_end", 1)
            return True
        
        return False
