# -*- coding: utf-8 -*-

from .. import modConfig
from baseClient import (
    BaseClient, Listen, CF, LID, PID, clientApi
)


class ClientListen(BaseClient):

    def __init__(self, namespace, systemName):
        BaseClient.__init__(self, namespace, systemName)

    def GetPlacePosition(self, hitPos, blockPos, aabbDict):
        """
        根据点击位置计算新方块放置位置
        hitPos: (x, y, z) 射线与方块碰撞的精确位置（世界坐标）
        blockPos: (x, y, z) 被点击方块的整数坐标
        aabbDict: {'clip': {'min': [x,y,z], 'max': [x,y,z]}} 方块碰撞箱（局部坐标0-1）
        返回: ((x, y, z), face) 新方块放置位置和点击的面
        面编号: 0=下(-Y), 1=上(+Y), 2=北(-Z), 3=南(+Z), 4=西(-X), 5=东(+X)
        """
        hx, hy, hz = hitPos
        bx, by, bz = blockPos
        
        # 解析aabb，转换为世界坐标
        if aabbDict and 'clip' in aabbDict:
            clip = aabbDict['clip']
            minX = bx + clip['min'][0]
            minY = by + clip['min'][1]
            minZ = bz + clip['min'][2]
            maxX = bx + clip['max'][0]
            maxY = by + clip['max'][1]
            maxZ = bz + clip['max'][2]
        else:
            # 如果没有碰撞箱，使用默认的完整方块
            minX, minY, minZ = bx, by, bz
            maxX, maxY, maxZ = bx + 1, by + 1, bz + 1
        
        epsilon = 0.01  # 容差值，用于浮点数比较
        
        # 判断点击的是哪个面（精确匹配）
        # 面编号: 0=下(-Y), 1=上(+Y), 2=北(-Z), 3=南(+Z), 4=西(-X), 5=东(+X)
        if abs(hx - minX) < epsilon:  # 西面 (-X)
            return ((bx - 1, by, bz), 4)
        elif abs(hx - maxX) < epsilon:  # 东面 (+X)
            return ((bx + 1, by, bz), 5)
        elif abs(hy - minY) < epsilon:  # 下面 (-Y)
            return ((bx, by - 1, bz), 0)
        elif abs(hy - maxY) < epsilon:  # 上面 (+Y)
            return ((bx, by + 1, bz), 1)
        elif abs(hz - minZ) < epsilon:  # 北面 (-Z)
            return ((bx, by, bz - 1), 2)
        elif abs(hz - maxZ) < epsilon:  # 南面 (+Z)
            return ((bx, by, bz + 1), 3)
        
        # 如果无法精确判断，计算到各个面的距离，选择最近的面
        # (距离, 偏移, 面编号)
        distances = [
            (abs(hx - minX), (-1, 0, 0), 4),  # 西
            (abs(hx - maxX), (1, 0, 0), 5),   # 东
            (abs(hy - minY), (0, -1, 0), 0),  # 下
            (abs(hy - maxY), (0, 1, 0), 1),   # 上
            (abs(hz - minZ), (0, 0, -1), 2),  # 北
            (abs(hz - maxZ), (0, 0, 1), 3),   # 南
        ]
        
        # 找到最近的面
        minDist, direction, face = min(distances, key=lambda x: x[0])
        dx, dy, dz = direction
        return ((bx + dx, by + dy, bz + dz), face)

    def OnItemUse(self,args=None):
        comp = CF.CreatePlayer(LID)
        comp.Swing()
    @Listen("UiInitFinished")
    def UiInitFinished(self, args):
        self.CallServer("UiInitFinished", {"pid":PID})
    @Listen("RightClickBeforeClientEvent")
    def RightClickBeforeClientEvent(self, args=None):
        """右键释放时触发"""
        itemDict = CF.CreateItem(PID).GetCarriedItem()
        if itemDict and itemDict['newItemName'] == 'poopsky:poop_cake':
            pickData = CF.CreateCamera(LID).PickFacing()
            if not pickData or pickData.get("type",None) != "Block":
                return
            hitPos = (pickData['hitPosX'], pickData['hitPosY'],pickData['hitPosZ'])
            blockPos = (pickData['x'], pickData['y'], pickData['z'])
            aabbDict = CF.CreateBlockInfo(LID).GetBlockClip(blockPos)
            # 计算新方块放置位置和点击的面
            placePos, face = self.GetPlacePosition(hitPos, blockPos, aabbDict)
            oldBlock = CF.CreateBlockInfo(LID).GetBlock(placePos)
            if oldBlock and oldBlock[0] == 'minecraft:air':
                self.CallServer("PlacePoopCakeEvent", {
                    'pid': PID,
                    'pos': placePos,
                    'face': face,
                    'blockPos': blockPos
                })
                CF.CreatePlayer(PID).Swing()
    @Listen("TapBeforeClientEvent")
    def TapBeforeClientEvent(self, args=None):
        """点击屏幕事件"""
        itemDict = CF.CreateItem(PID).GetCarriedItem()
        if itemDict and itemDict['newItemName'] == 'poopsky:poop_cake':
            isSplit = CF.CreatePlayerView(LID).GetToggleOption(clientApi.GetMinecraftEnum().OptionId.SPLIT_CONTROLS)
            if isSplit == 0:
                pickData = CF.CreateCamera(LID).GetChosen()
            else:
                pickData = CF.CreateCamera(LID).PickFacing()
            if not pickData or pickData.get("type",None) != "Block":
                return
            hitPos = (pickData['hitPosX'], pickData['hitPosY'], pickData['hitPosZ'])
            blockPos = (pickData['x'], pickData['y'], pickData['z'])
            aabbDict = CF.CreateBlockInfo(LID).GetBlockClip(blockPos)
            # 计算新方块放置位置和点击的面
            placePos, face = self.GetPlacePosition(hitPos, blockPos, aabbDict)
            oldBlock = CF.CreateBlockInfo(LID).GetBlock(placePos)
            if oldBlock and oldBlock[0] == 'minecraft:air':
                self.CallServer("PlacePoopCakeEvent", {
                    'pid': PID,
                    'pos': placePos,
                    'face': face,
                    'blockPos': blockPos
                })
                CF.CreatePlayer(PID).Swing()
            
    
