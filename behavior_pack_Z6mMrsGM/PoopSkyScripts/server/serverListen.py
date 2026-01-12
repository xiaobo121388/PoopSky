# -*- coding: utf-8 -*-
"""
服务端主监听类
采用面向对象架构，将不同类型方块的处理逻辑分发到各自的处理器
"""

from .. import modConfig
from baseServer import (
    BaseServer, Listen, CF, LID, serverApi
)

# 导入所有处理器
from handlers import (
    ToiletHandler,
    PoopBlockHandler,
    BambooHandler,
    CompooperHandler,
    CropHandler,
    StoolHandler,
    PoopCakeHandler,
    ItemHandler,
    EffectHandler,
    InventoryHandler,
    AnvilHandler,
    DimensionHandler
)


class ServerListen(BaseServer):
    """服务端主监听类"""

    def __init__(self, namespace, systemName):
        BaseServer.__init__(self, namespace, systemName)
        
        # 初始化持久化数据
        self._init_persistent_data()
        
        # 初始化所有处理器
        self._init_handlers()
        
        # 注册白名单
        serverApi.AddEntityTickEventWhiteList('poopsky:toilet_plug')
        self._listen_for_blocks()
    
    def _init_persistent_data(self):
        """初始化持久化数据"""
        levelExData = CF.CreateExtraData(LID).GetExtraData("PoopSkyData")
        
        if not levelExData:
            print("===== First Time Run =====")
            CF.CreateChunkSource(LID).DoTaskOnChunkAsync(0, (-50, 0, -50), (50, 100, 50), self._place_structure)
            CF.CreateChunkSource(LID).SetAddArea('PoopSkyBlock', 0, (-100, 0, -100), (100, 0, 100))
            CF.CreateGame(LID).SetSpawnDimensionAndPosition(0, (3.5, 63, 1.5))
            
            self.InitFinished = False
            self.PlayerArr = []
            self.SaplingPick = {}
            self.StoolPos = {}
            self.ToiletLink = {}
            
            CF.CreateBlockInfo(LID).SetBlockNew((3, 62, 1), {"name": "poopsky:toilet_default"}, 0, 0, True, False)
        else:
            self.InitFinished = levelExData["init"]
            self.PlayerArr = levelExData["PlayerArr"]
            self.SaplingPick = levelExData["SaplingPick"]
            self.StoolPos = levelExData["StoolPos"]
            self.ToiletLink = levelExData["ToiletLink"]
        
        self.PlayerLinkNum = {}
        # 玩家方块使用冷却 {playerId: {blockPosKey: lastUseTime}}
        self.PlayerBlockUseCooldown = {}
    
    def _init_handlers(self):
        """初始化所有方块处理器"""
        # 创建方块处理器实例
        self.toiletHandler = ToiletHandler(self)
        self.poopBlockHandler = PoopBlockHandler(self)
        self.bambooHandler = BambooHandler(self)
        self.compooperHandler = CompooperHandler(self)
        self.cropHandler = CropHandler(self)
        self.stoolHandler = StoolHandler(self)
        self.poopCakeHandler = PoopCakeHandler(self)
        
        # 创建其他处理器实例
        self.itemHandler = ItemHandler(self)
        self.effectHandler = EffectHandler(self)
        self.inventoryHandler = InventoryHandler(self)
        self.anvilHandler = AnvilHandler(self)
        self.dimensionHandler = DimensionHandler(self)
        
        # 从持久化数据恢复
        self.stoolHandler.set_stool_pos(self.StoolPos)
        self.inventoryHandler.set_sapling_pick(self.SaplingPick)
        
        # 方块处理器列表，按优先级排序
        self.handlers = [
            self.toiletHandler,
            self.poopBlockHandler,
            self.bambooHandler,
            self.compooperHandler,
            self.cropHandler,
            self.stoolHandler,
            self.poopCakeHandler
        ]
    
    def _listen_for_blocks(self):
        """注册方块使用事件白名单"""
        comp = CF.CreateBlockUseEventWhiteList(LID)
        for block in modConfig.BONE_POWDER_BLOCK_ID:
            comp.AddBlockItemListenForUseEvent(block)
        comp.AddBlockItemListenForUseEvent("minecraft:stone")
    
    def _place_structure(self, args=None):
        """放置初始结构"""
        comp = CF.CreateGame(LID)
        CF.CreateBlockInfo(LID).SetBlockNew((3, 62, 1), {"name": "poopsky:toilet_default"}, 0, 0, True, False)
        comp.PlaceStructure(None, (0, 30, 70), "poopsky:end", 0, 0)
        comp.PlaceStructure(None, (0, 30, 35), "poopsky:ball", 0, 0)
        self.InitFinished = True
    
    # ==================== 玩家事件 ====================
    
    @Listen("UiInitFinished")
    def UiInitFinished(self, args):
        """玩家UI初始化完成"""
        pid = args["pid"]
        if pid not in self.PlayerArr:
            self.PlayerArr.append(pid)
            CF.CreatePos(pid).SetFootPos((3.5, 63, 1.5))
    
    @Listen("AddServerPlayerEvent")
    def AddServerPlayerEvent(self, args):
        """玩家加入游戏"""
        pass
    
    # ==================== 方块事件分发 ====================
    
    @Listen("ServerPlayerTryDestroyBlockEvent")
    def ServerPlayerTryDestroyBlockEvent(self, args):
        """玩家尝试破坏方块"""
        fullName = args["fullName"]
        if fullName == "poopsky:toilet_default":
            args["cancel"] = True
    
    @Listen("DestroyBlockEvent")
    def DestroyBlockEvent(self, args):
        """方块被破坏"""
        fullName = args["fullName"]
        for handler in self.handlers:
            if handler.can_handle_block(fullName):
                if handler.on_destroy(args):
                    return
    
    @Listen("BlockRandomTickServerEvent")
    def BlockRandomTickServerEvent(self, args):
        """方块随机tick"""
        fullName = args["fullName"]
        for handler in self.handlers:
            if handler.can_handle_block(fullName):
                if handler.on_random_tick(args):
                    return
    
    @Listen("ServerEntityTryPlaceBlockEvent")
    def ServerEntityTryPlaceBlockEvent(self, args):
        """尝试放置方块"""
        fullName = args["fullName"]
        for handler in self.handlers:
            if handler.can_handle_block(fullName):
                if handler.on_try_place(args):
                    return
    
    @Listen("EntityPlaceBlockAfterServerEvent")
    def EntityPlaceBlockAfterServerEvent(self, args):
        """方块放置后"""
        fullName = args["fullName"]
        for handler in self.handlers:
            if handler.can_handle_block(fullName):
                if handler.on_place_after(args):
                    return
    
    @Listen("ServerBlockUseEvent")
    def ServerBlockUseEvent(self, args):
        """方块被使用"""
        blockName = args["blockName"]
        playerId = args.get("playerId")
        x, y, z = args.get("x", 0), args.get("y", 0), args.get("z", 0)
        
        # 检查冷却时间 (0.1秒 = 2 ticks)
        if playerId:
            import time
            currentTime = time.time()
            blockKey = "{}_{}_{}_{}".format(x, y, z, blockName)
            
            if playerId not in self.PlayerBlockUseCooldown:
                self.PlayerBlockUseCooldown[playerId] = {}
            
            lastUseTime = self.PlayerBlockUseCooldown[playerId].get(blockKey, 0)
            if currentTime - lastUseTime < 0.1:
                return  # 冷却中，忽略此次使用
            
            self.PlayerBlockUseCooldown[playerId][blockKey] = currentTime
        
        # 遍历所有处理器处理
        for handler in self.handlers:
            if handler.on_use(args):
                return
    
    @Listen("BlockNeighborChangedServerEvent")
    def BlockNeighborChangedServerEvent(self, args):
        """方块邻接变化"""
        blockName = args["blockName"]
        for handler in self.handlers:
            if handler.can_handle_block(blockName):
                if handler.on_neighbor_changed(args):
                    return
    
    @Listen("OnStandOnBlockServerEvent")
    def OnStandOnBlockServerEvent(self, args):
        """实体站在方块上"""
        blockName = args["blockName"]
        for handler in self.handlers:
            if handler.can_handle_block(blockName):
                if handler.on_stand_on(args):
                    return
    
    # @Listen("OnEntityFallOnBlockServerEvent")
    # def OnEntityFallOnBlockServerEvent(self, args):
    #     """实体落到方块上 - 厕所传送"""
    #     blockName = args.get("blockName")
    #     if not blockName:
    #         # 获取方块名称
    #         blockPos = (args["blockPosX"], args["blockPosY"], args["blockPosZ"])
    #         dimensionId = args["dimensionId"]
    #         blockDict = CF.CreateBlockInfo(LID).GetBlockNew(blockPos, dimensionId)
    #         if blockDict:
    #             blockName = blockDict["name"]
    #             args["blockName"] = blockName
        
    #     if blockName:
    #         for handler in self.handlers:
    #             if handler.can_handle_block(blockName):
    #                 if hasattr(handler, 'on_fall_on') and handler.on_fall_on(args):
    #                     return
    
    @Listen("BlockRemoveServerEvent")
    def BlockRemoveServerEvent(self, args):
        """方块被移除"""
        fullName = args["fullName"]
        for handler in self.handlers:
            if handler.can_handle_block(fullName):
                if handler.on_remove(args):
                    return
    
    @Listen("BlockStrengthChangedServerEvent")
    def BlockStrengthChangedServerEvent(self, args):
        """红石信号变化"""
        blockName = args["blockName"]
        for handler in self.handlers:
            if handler.can_handle_block(blockName):
                if handler.on_redstone_changed(args):
                    return
    
    # ==================== 实体事件 ====================
    
    @Listen("EntityTickServerEvent")
    def EntityTickServerEvent(self, args):
        """实体tick"""
        self.stoolHandler.on_entity_tick(args)
    
    @Listen("EntityStopRidingEvent")
    def EntityStopRidingEvent(self, args):
        """停止骑乘"""
        self.stoolHandler.on_stop_riding(args)
    
    @Listen("AddEntityServerEvent")
    def AddEntityServerEvent(self, args):
        """实体生成"""
        self.stoolHandler.on_entity_added(args)
    
    @Listen("ProjectileDoHitEffectEvent")
    def ProjectileDoHitEffectEvent(self, args):
        """投掷物命中"""
        eid = args["id"]
        eid_str = CF.CreateEngineType(eid).GetEngineTypeStr()
        
        if args["hitTargetType"] != "BLOCK" or eid_str != "poopsky:poop_ball":
            return
        
        dimensionId = CF.CreateDimension(eid).GetEntityDimensionId()
        x, y, z = args["blockPosX"], args["blockPosY"], args["blockPosZ"]
        pid = args["srcId"]
        blockDict = CF.CreateBlockInfo(LID).GetBlockNew((x, y, z), dimensionId)
        blockName = blockDict["name"]
        
        # 构建处理参数
        hit_args = {
            "blockName": blockName,
            "srcId": pid,
            "dimensionId": dimensionId,
            "blockPosX": x,
            "blockPosY": y,
            "blockPosZ": z,
            "hitFace": args.get("hitFace", 1)
        }
        
        for handler in self.handlers:
            if handler.on_projectile_hit(hit_args):
                return
    
    # ==================== 其他事件 ====================
    
    @Listen("OnPlayerActionServerEvent")
    def OnPlayerActionServerEvent(self, args):
        """玩家动作事件"""
        # 厕所连通器逻辑，暂未实现
        pass
    
    @Listen("DimensionChangeFinishServerEvent")
    def DimensionChangeFinishServerEvent(self, args):
        """维度切换完成"""
        self.dimensionHandler.on_dimension_change(args)
    
    @Listen("ItemUseAfterServerEvent")
    def ItemUseAfterServerEvent(self, args):
        """物品使用后"""
        self.itemHandler.on_item_use_after(args)
    
    @Listen("AddEffectServerEvent")
    def AddEffectServerEvent(self, args):
        """添加效果"""
        self.effectHandler.on_add_effect(args)
    
    @Listen("InventoryItemChangedServerEvent")
    def InventoryItemChangedServerEvent(self, args):
        """背包物品改变"""
        self.inventoryHandler.on_inventory_changed(args)
    
    
    def PlacePoopCakeEvent(self, args):
        """放置粪蛋糕"""
        pid = args["pid"]
        pos = args["pos"]
        blockPos = args["blockPos"]
        face = args["face"]
        dimensionId = CF.CreateDimension(pid).GetEntityDimensionId()
        blockDict = CF.CreateBlockInfo(LID).GetBlockNew((pos[0], pos[1] - 1 , pos[2]), dimensionId)
        blockName = blockDict["name"]
        if blockName == "minecraft:air":
            return
        # 放置粪蛋糕方块
        CF.CreateBlockInfo(LID).SetBlockNew(pos, {"name": "poopsky:poop_cake_0"}, 0, dimensionId)
        
        # 消耗手持物品
        itemComp = CF.CreateItem(pid)
        slot = itemComp.GetSelectSlotId()
        slot_item = itemComp.GetPlayerItem(2, 0)
        count = slot_item.get("count", 1)
        itemComp.SetInvItemNum(slot, count - 1)
    
    @Listen("OnGroundServerEvent")
    def OnGroundServerEvent(self, args):
        """实体落地事件"""
        self.anvilHandler.on_ground(args)
        self.toiletHandler.on_ground(args)
    # ==================== 主循环 ====================
    
    def Update(self):
        """每tick更新"""
        # 更新厕所处理器（蹲厕所拉屎）
        self.toiletHandler.update()
        # 更新粪凳处理器（声音计数器）
        self.stoolHandler.update()
    
    def Destroy(self):
        """持久化数据"""
        # 从处理器获取最新数据
        self.StoolPos = self.stoolHandler.get_stool_pos()
        self.SaplingPick = self.inventoryHandler.get_sapling_pick()
        
        CF.CreateExtraData(LID).SetExtraData("PoopSkyData", {
            "init": self.InitFinished,
            "PlayerArr": self.PlayerArr,
            "SaplingPick": self.SaplingPick,
            "StoolPos": self.StoolPos,
            "ToiletLink": self.ToiletLink
        })
