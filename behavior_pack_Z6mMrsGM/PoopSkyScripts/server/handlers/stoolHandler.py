# -*- coding: utf-8 -*-
"""
粪凳处理器
处理粪便凳子和飞行厕所相关逻辑：
- 粪凳实体生成和销毁
- 飞行厕所坐骑声音
"""

from baseHandler import BaseHandler


class StoolHandler(BaseHandler):
    """粪凳方块处理器"""
    
    BLOCK_IDS = ["poopsky:poop_stool"]
    
    def __init__(self, server):
        BaseHandler.__init__(self, server)
        # 粪凳位置映射 {eid: (x,y,z,dimensionId)}
        self.StoolPos = {}
        # 飞行厕所声音计数器
        self.PlaySound = {}
    
    def set_stool_pos(self, data):
        """设置粪凳位置数据（从持久化数据恢复）"""
        self.StoolPos = data
    
    def get_stool_pos(self):
        """获取粪凳位置数据（用于持久化）"""
        return self.StoolPos
    
    def on_place_after(self, args):
        """粪凳放置后生成实体"""
        fullName = args["fullName"]
        if fullName != "poopsky:poop_stool":
            return False
        
        dimensionId = args["dimensionId"]
        x, y, z = args["x"], args["y"], args["z"]
        
        # 生成座位实体
        eid = self.server.CreateEngineEntityByTypeStr(
            "poopsky:poop_stool_entity", 
            (x + 0.5, y, z + 0.5), 
            (0, 0), 
            dimensionId
        )
        self.StoolPos[eid] = (x, y, z, dimensionId)
        return True
    
    def on_remove(self, args):
        """粪凳被移除时销毁实体"""
        fullName = args["fullName"]
        if fullName != "poopsky:poop_stool":
            return False
        
        dimensionId = args["dimension"]
        x, y, z = args["x"], args["y"], args["z"]
        
        for eid, pos in list(self.StoolPos.items()):
            if pos == (x, y, z, dimensionId):
                self.destroy_entity(eid)
                del self.StoolPos[eid]
                return True
        return False
    
    def on_entity_tick(self, args):
        """飞行厕所实体tick - 播放飞行声音"""
        eid = args["entityId"]
        identifier = args["identifier"]
        
        if identifier != "poopsky:toilet_plug":
            return False
        
        riders = self.CF.CreateRide(eid).GetRiders()
        if not riders:
            return True
        
        rider_id = riders[0]["entityId"]
        CommandComp = self.CF.CreateCommand(self.LID)
        motion = self.CF.CreateActorMotion(eid).GetMotion()
        horizontal_speed = abs(motion[0]) + abs(motion[2])
        
        # 高速飞行
        if horizontal_speed >= 1:
            if rider_id not in self.PlaySound:
                self.PlaySound[rider_id] = 0
                CommandComp.SetCommand("/playsound elytra.loop @s", rider_id)
            else:
                self.PlaySound[rider_id] += 1
        # 中速飞行
        elif 0.2 < horizontal_speed < 1:
            if rider_id in self.PlaySound:
                self.PlaySound[rider_id] += 1
        # 静止
        else:
            CommandComp.SetCommand("/stopsound @s elytra.loop", rider_id)
            if rider_id in self.PlaySound:
                del self.PlaySound[rider_id]
        
        return True
    
    def on_stop_riding(self, args):
        """停止骑乘飞行厕所"""
        pid = args["id"]
        rideId = args["rideId"]
        
        if self.CF.CreateEngineType(rideId).GetEngineTypeStr() != "poopsky:toilet_plug":
            return False
        
        CommandComp = self.CF.CreateCommand(self.LID)
        CommandComp.SetCommand("/stopsound @s elytra.loop", pid)
        self.CF.CreateActorMotion(rideId).SetMotion((0, 0, 0))
        
        if pid in self.PlaySound:
            del self.PlaySound[pid]
        
        return True
    
    def on_entity_added(self, args):
        """座位实体生成时屏蔽AI"""
        eid = args['id']
        engineTypeStr = args['engineTypeStr']
        
        if engineTypeStr != 'poopsky:poop_stool_entity':
            return False
        
        self.CF.CreateControlAi(eid).SetBlockControlAi(False)
        return True
    
    def update(self):
        """每tick更新 - 清理过期的声音计数"""
        to_remove = []
        for pid, Count in self.PlaySound.items():
            if Count >= 10 * 20:  # 10秒
                to_remove.append(pid)
        
        for pid in to_remove:
            del self.PlaySound[pid]
