# -*- coding: utf-8 -*-
"""
粪蛋糕处理器
处理粪蛋糕的使用逻辑，参考 Java 版 PoopCakeBlock
"""

from baseHandler import BaseHandler


class PoopCakeHandler(BaseHandler):
    """粪蛋糕处理器"""
    
    # 所有蛋糕状态的方块ID (0-6，共7个状态)
    BLOCK_IDS = [
        "poopsky:poop_cake_0",
        "poopsky:poop_cake_1",
        "poopsky:poop_cake_2",
        "poopsky:poop_cake_3",
        "poopsky:poop_cake_4",
        "poopsky:poop_cake_5",
        "poopsky:poop_cake_6",
    ]
    
    # 效果配置 (效果名, 持续时间tick, 等级)
    # Java: LUCK 1800tick(90秒) 等级1, CONFUSION 100tick(5秒) 等级0, 
    #       BLINDNESS 20tick(1秒) 等级0, DARKNESS 60tick(3秒) 等级0
    EFFECTS = [
        ("luck", 1800, 1),           # 幸运 90秒 等级II
        ("nausea", 100, 0),          # 反胃 5秒 等级I
        ("blindness", 20, 0),        # 失明 1秒 等级I
        ("darkness", 60, 0),         # 黑暗 3秒 等级I
    ]
    
    def __init__(self, server):
        BaseHandler.__init__(self, server)
    
    def on_use(self, args):
        """
        玩家使用(右键)粪蛋糕
        对应 Java 的 useWithoutItem -> eat
        """
        blockName = args["blockName"]
        
        # 检查是否是粪蛋糕
        if blockName not in self.BLOCK_IDS:
            return False
        
        pid = args["playerId"]
        x, y, z = args["x"], args["y"], args["z"]
        pos = (x, y, z)
        dimensionId = args["dimensionId"]
        
        # 检查玩家是否可以吃东西（饥饿值不满）
        playerComp = self.CF.CreatePlayer(pid)
        currentHunger = playerComp.GetPlayerHunger()
        
        # 如果饥饿值已满(20)，不能吃
        if currentHunger is not None and currentHunger >= 20:
            return True  # 已处理，但不执行吃的逻辑
        
        # 执行吃蛋糕逻辑
        self._eat_cake(pid, pos, blockName, dimensionId)
        
        return True
    
    def _eat_cake(self, pid, pos, blockName, dimensionId):
        """
        执行吃蛋糕逻辑
        对应 Java 的 eat 方法
        """
        x, y, z = pos
        
        # 1. 恢复饥饿值 (Java: 2点食物, 0.1饱和度)
        hungerComp = self.CF.CreateAttr(pid)
        currentHunger = hungerComp.GetAttrValue(self.serverApi.GetMinecraftEnum().AttrType.HUNGER)
        if currentHunger is not None:
            newHunger = min(20, currentHunger + 2)
            hungerComp.SetAttrValue(self.serverApi.GetMinecraftEnum().AttrType.HUNGER, newHunger)
        
        # 2. 播放吃东西音效
        self.CF.CreateCommand(self.LID).SetCommand('/playsound random.burp @s',pid)
        
        # 3. 播放粒子效果 (poop粒子)
        self.play_particle("poopsky:poop_particle", (x + 0.5, y + 0.5, z + 0.5), pid)
        
        # 4. 添加状态效果
        effectComp = self.CF.CreateEffect(pid)
        for effectName, duration, amplifier in self.EFFECTS:
            effectComp.AddEffectToEntity(effectName, duration, amplifier, False)
        
        # 5. 更新蛋糕状态
        currentBite = self._get_bite_from_block(blockName)
        
        if currentBite < 6:
            # 还有剩余，切换到下一个状态
            nextBlockName = "poopsky:poop_cake_{}".format(currentBite + 1)
            self.set_block(pos, {"name": nextBlockName}, 0, dimensionId)
        else:
            # 最后一口，移除方块
            self.set_block(pos, {"name": "minecraft:air"}, 0, dimensionId)
    
    def _get_bite_from_block(self, blockName):
        """
        从方块名获取当前咬的次数
        poopsky:poop_cake_0 -> 0
        poopsky:poop_cake_6 -> 6
        """
        try:
            return int(blockName.split("_")[-1])
        except (ValueError, IndexError):
            return 0
