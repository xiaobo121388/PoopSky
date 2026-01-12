# -*- coding: utf-8 -*-
"""
方块处理器基类
所有方块处理器都继承此类，提供统一的接口和工具方法
"""

import mod.server.extraServerApi as serverApi

CF = serverApi.GetEngineCompFactory()
LID = serverApi.GetLevelId()


class BaseHandler(object):
    """方块处理器基类"""
    
    # 子类需要定义此属性，表示处理的方块ID列表
    BLOCK_IDS = []
    
    def __init__(self, server):
        """
        初始化处理器
        :param server: ServerListen实例，用于访问共享状态和调用通用方法
        """
        self.server = server
        self.CF = CF
        self.LID = LID
        self.serverApi = serverApi
    
    # ==================== 事件处理接口 ====================
    # 子类可以选择性重写这些方法
    
    def on_destroy(self, args):
        """方块被破坏时触发 (DestroyBlockEvent)"""
        pass
    
    def on_random_tick(self, args):
        """随机tick事件 (BlockRandomTickServerEvent)"""
        pass
    
    def on_try_place(self, args):
        """尝试放置方块时触发 (ServerEntityTryPlaceBlockEvent)"""
        pass
    
    def on_place_after(self, args):
        """方块放置后触发 (EntityPlaceBlockAfterServerEvent)"""
        pass
    
    def on_use(self, args):
        """方块被使用时触发 (ServerBlockUseEvent)"""
        pass
    
    def on_neighbor_changed(self, args):
        """邻接方块变化时触发 (BlockNeighborChangedServerEvent)"""
        pass
    
    def on_stand_on(self, args):
        """实体站在方块上时触发 (OnStandOnBlockServerEvent)"""
        pass
    
    def on_remove(self, args):
        """方块被移除时触发 (BlockRemoveServerEvent)"""
        pass
    
    def on_projectile_hit(self, args):
        """投掷物命中方块时触发 (ProjectileDoHitEffectEvent)"""
        pass
    
    def on_redstone_changed(self, args):
        """红石信号变化时触发 (BlockStrengthChangedServerEvent)"""
        pass
    
    # ==================== 工具方法 ====================
    
    def get_block(self, pos, dimensionId):
        """获取方块信息"""
        return CF.CreateBlockInfo(self.LID).GetBlockNew(pos, dimensionId)
    
    def set_block(self, pos, blockDict, aux=0, dimensionId=0, notify=True, client=False):
        """设置方块"""
        return CF.CreateBlockInfo(self.LID).SetBlockNew(pos, blockDict, aux, dimensionId, notify, client)
    
    def play_sound(self, sound, pid, pos=None):
        """播放音效"""
        CommandComp = CF.CreateCommand(self.LID)
        if pos:
            x, y, z = pos
            CommandComp.SetCommand("/playsound {} @a {} {} {}".format(sound, x, y, z), pid)
        else:
            CommandComp.SetCommand("/playsound {} @a".format(sound), pid)
    
    def play_particle(self, particle, pos, pid=None):
        """播放粒子效果"""
        x, y, z = pos
        CommandComp = CF.CreateCommand(self.LID)
        CommandComp.SetCommand("/particle {} {} {} {}".format(particle, x, y, z), pid)
    
    def spawn_item(self, itemDict, dimensionId, pos):
        """生成掉落物"""
        return self.server.CreateEngineItemEntity(itemDict, dimensionId, pos)
    
    def destroy_entity(self, eid):
        """销毁实体"""
        return self.server.DestroyEntity(eid)
    
    def consume_item(self, pid, itemDict):
        """消耗玩家手持物品"""
        slot = CF.CreateItem(pid).GetSelectSlotId()
        CF.CreateItem(pid).SetInvItemNum(slot, itemDict["count"] - 1)
    
    def call_client(self, pid, funcName, funcArgs):
        """调用客户端方法"""
        self.server.CallClient(pid, funcName, funcArgs)
    
    def add_achievement(self, pid, achievementId, count=1):
        """添加成就进度"""
        CF.CreateAchievement(self.LID).AddNodeProgress(pid, achievementId, count)
    
    def get_player_item(self, pid, posType=None, slot=0):
        """获取玩家物品"""
        if posType is None:
            posType = serverApi.GetMinecraftEnum().ItemPosType.CARRIED
        return CF.CreateItem(pid).GetPlayerItem(posType, slot)
    
    def give_item(self, pid, itemDict):
        """给予玩家物品"""
        CF.CreateItem(pid).SpawnItemToPlayerInv(itemDict, pid)
    
    def add_timer(self, delay, callback, args=None):
        """添加定时器"""
        return CF.CreateGame(self.LID).AddTimer(delay, callback, args)
    
    def can_handle_block(self, blockName):
        """检查是否能处理该方块"""
        return blockName in self.BLOCK_IDS
    
    def can_handle_item_use(self, itemName, blockName):
        """检查是否能处理该物品对方块的使用"""
        return False
