# -*- coding: utf-8 -*-
"""
厕所方块处理器
处理各类厕所的交互逻辑，包括：
- 拉屎功能
- 岩浆厕所
- 厕所爆炸
- 尿瓶收集
- 厕所连通器（传送功能）
"""

import math
from baseHandler import BaseHandler
from ... import modConfig


class ToiletHandler(BaseHandler):
    """厕所方块处理器"""
    
    BLOCK_IDS = modConfig.ALL_TOILET_ID
    
    def __init__(self, server):
        BaseHandler.__init__(self, server)
        # 玩家蹲厕所计数器
        self.PlayerPoopSummon = {}
        # 玩家上一次的Y坐标（用于检测落地）
        self.PlayerLastY = {}
        # 玩家连通器选择状态 {pid: {"pos1": (x,y,z), "dim1": dimId, "pos2": None, "dim2": None}}
        self.PlayerLinkerState = {}
    
    # ==================== 厕所连通器相关方法 ====================
    
    def get_toilet_link(self):
        """获取厕所连接数据（用于持久化）"""
        return self.server.ToiletLink
    
    def set_toilet_link(self, data):
        """设置厕所连接数据（从持久化数据恢复）"""
        self.server.ToiletLink = data
    
    def use_toilet_linker(self, pid, blockPos, dimensionId):
        """
        使用厕所连通器
        返回: (success, message)
        """
        posKey = "{}_{}_{}".format(blockPos[0], blockPos[1], blockPos[2])
        dimKey = str(dimensionId)
        fullKey = "{}_{}".format(dimKey, posKey)
        
        # 检查是否是厕所方块
        blockDict = self.get_block(blockPos, dimensionId)
        if not blockDict or blockDict["name"] not in modConfig.ALL_TOILET_ID:
            return (False, "not_toilet")
        
        # 获取玩家当前选择状态
        if pid not in self.PlayerLinkerState:
            self.PlayerLinkerState[pid] = {"pos1": None, "dim1": None, "pos2": None, "dim2": None}
        
        state = self.PlayerLinkerState[pid]
        
        # 第一次选择
        if state["pos1"] is None:
            state["pos1"] = blockPos
            state["dim1"] = dimensionId
            return (True, "selected_first")
        
        # 第二次选择
        if state["pos2"] is None:
            # 不能选择同一个厕所
            if state["pos1"] == blockPos and state["dim1"] == dimensionId:
                return (False, "same_toilet")
            
            state["pos2"] = blockPos
            state["dim2"] = dimensionId
            
            # 执行连接
            self._link_toilets(pid)
            return (True, "linked")
        
        return (False, "error")
    
    def clear_linker_state(self, pid):
        """清空玩家的连通器选择状态"""
        if pid in self.PlayerLinkerState:
            self.PlayerLinkerState[pid] = {"pos1": None, "dim1": None, "pos2": None, "dim2": None}
        return (True, "cleared")
    
    def _link_toilets(self, pid):
        """执行厕所连接"""
        state = self.PlayerLinkerState[pid]
        pos1 = state["pos1"]
        dim1 = state["dim1"]
        pos2 = state["pos2"]
        dim2 = state["dim2"]
        
        # 创建双向连接的键
        key1 = "{}_{}_{}_{}".format(dim1, pos1[0], pos1[1], pos1[2])
        key2 = "{}_{}_{}_{}".format(dim2, pos2[0], pos2[1], pos2[2])
        
        # 清除旧连接（如果有的话）
        self._clear_old_link(key1)
        self._clear_old_link(key2)
        
        # 建立双向连接
        self.server.ToiletLink[key1] = {
            "targetPos": pos2,
            "targetDim": dim2
        }
        self.server.ToiletLink[key2] = {
            "targetPos": pos1,
            "targetDim": dim1
        }
        
        # 清空玩家状态
        self.PlayerLinkerState[pid] = {"pos1": None, "dim1": None, "pos2": None, "dim2": None}
    
    def _clear_old_link(self, key):
        """清除旧的连接"""
        if key in self.server.ToiletLink:
            oldLink = self.server.ToiletLink[key]
            # 清除对方的连接
            oldTargetKey = "{}_{}_{}_{}".format(
                oldLink["targetDim"],
                oldLink["targetPos"][0],
                oldLink["targetPos"][1],
                oldLink["targetPos"][2]
            )
            if oldTargetKey in self.server.ToiletLink:
                del self.server.ToiletLink[oldTargetKey]
            del self.server.ToiletLink[key]
    
    def _get_linked_toilet(self, blockPos, dimensionId):
        """获取连接的目标厕所"""
        key = "{}_{}_{}_{}".format(dimensionId, blockPos[0], blockPos[1], blockPos[2])
        if key in self.server.ToiletLink:
            link = self.server.ToiletLink[key]
            return (link["targetPos"], link["targetDim"])
        return (None, None)
    
    def _is_entity_centered(self, blockPos, entityPos):
        """检查实体是否在方块中心区域"""
        bx, by, bz = blockPos
        ex, ey, ez = entityPos
        # 扩大0.2的检测范围
        return (bx - 0.2 <= ex <= bx + 1.2 and
                bz - 0.2 <= ez <= bz + 1.2)
    
    def teleport_entity(self, entityId, targetPos, targetDim, fallDistance):
        """传送实体到目标厕所"""
        tx, ty, tz = targetPos
        
        # 传送到目标位置上方
        self.CF.CreatePos(entityId).SetFootPos((tx + 0.5, ty + 1, tz + 0.5))
        
        # 如果是跨维度传送
        currentDim = self.CF.CreateDimension(entityId).GetEntityDimensionId()
        if currentDim != targetDim:
            self.CF.CreateDimension(entityId).ChangePlayerDimension(targetDim, (tx + 0.5, ty + 3, tz + 0.5))
        
        # 播放泥浆破碎音效
        self.CF.CreateCommand(self.LID).SetCommand('/playsound block.mud.break {} {} {}'.format(tx, ty, tz),entityId)
        
        # 计算弹跳速度 (参考Java: sqrt(2 * 0.08 * fallDistance) * 0.85)
        bounce = math.sqrt(2 * 0.08 * fallDistance) * 0.85
        
        # 延迟一tick给予向上速度
        self.add_timer(0.05, self._apply_bounce, {'entityId': entityId, 'bounce': bounce})
    
    def _apply_bounce(self, args):
        """给实体施加弹跳速度"""
        entityId = args['entityId']
        bounce = args['bounce']
        motionComp = self.CF.CreateActorMotion(entityId)
        currentMotion = motionComp.GetMotion()
        if currentMotion:
            motionComp.SetMotion((currentMotion[0], bounce, currentMotion[2]))
    
    def on_destroy(self, args):
        """厕所被破坏"""
        fullName = args["fullName"]
        x, y, z = args["x"], args["y"], args["z"]
        dimensionId = args["dimensionId"]
        
        # 清除厕所连接
        key = "{}_{}_{}_{}".format(dimensionId, x, y, z)
        if key in self.server.ToiletLink:
            # 清除对方的连接
            link = self.server.ToiletLink[key]
            targetKey = "{}_{}_{}_{}".format(
                link["targetDim"],
                link["targetPos"][0],
                link["targetPos"][1],
                link["targetPos"][2]
            )
            if targetKey in self.server.ToiletLink:
                del self.server.ToiletLink[targetKey]
            del self.server.ToiletLink[key]
        
        if fullName == "poopsky:toilet_default":
            # 默认厕所不掉落物品
            for eid in args["dropEntityIds"]:
                self.destroy_entity(eid)
            return True
        return False
    
    def on_try_destroy(self, args):
        """尝试破坏厕所"""
        fullName = args["fullName"]
        if fullName == "poopsky:toilet_default":
            args["cancel"] = True
            return True
        return False
    
    def on_neighbor_changed(self, args):
        """厕所邻接变化 - 处理火焰爆炸"""
        blockName = args["blockName"]
        toBlockName = args["toBlockName"]
        
        if blockName in modConfig.POOP_TOILET_ID:
            if toBlockName == "minecraft:fire":
                neighborPos = (args["neighborPosX"], args["neighborPosY"], args["neighborPosZ"])
                dimensionId = args["dimensionId"]
                # 创建爆炸实体
                self.server.CreateEngineEntityByTypeStr(
                    'poopsky:poop_boom', neighborPos, (0, 0), dimensionId
                )
                # 延迟生成粪便
                self.add_timer(0.3, self._create_poop_explosion, neighborPos, dimensionId)
                return True
        return False
    
    def _create_poop_explosion(self, pos, dimensionId):
        """厕所爆炸生成粪便"""
        itemDict = {'itemName': 'poopsky:poop', 'count': 88}
        self.spawn_item(itemDict, dimensionId, pos)
    
    def on_stand_on(self, args):
        """玩家站在厕所上"""
        entityId = args["entityId"]
        blockName = args["blockName"]
        dimensionId = args["dimensionId"]
        
        # 检查是否是玩家且在蹲下
        if self.CF.CreateEngineType(entityId).GetEngineTypeStr() != "minecraft:player":
            return False
        
        if not self.CF.CreatePlayer(entityId).isSneaking():
            return False
        
        # 普通厕所 - 蹲厕所拉屎
        if blockName in modConfig.POOP_TOILET_ID:
            if entityId not in self.PlayerPoopSummon:
                self.PlayerPoopSummon[entityId] = 0
            else:
                self.PlayerPoopSummon[entityId] += 1
            return True
        
        # 可变岩浆厕所 - 检查肠痉挛效果
        if blockName in modConfig.TO_LAVA_TOILET_ID:
            effectDictList = self.CF.CreateEffect(entityId).GetAllEffects()
            if effectDictList:
                for effectDict in effectDictList:
                    if effectDict["effectName"] == "poopsky:intestinal_spasm":
                        # 移除效果
                        self.CF.CreateEffect(entityId).RemoveEffectFromEntity("poopsky:intestinal_spasm")
                        self.CF.CreateEffect(entityId).RemoveEffectFromEntity("slowness")
                        # 变成岩浆厕所
                        blockPos = (args["blockX"], args["blockY"], args["blockZ"])
                        blockDict = self.get_block(blockPos, dimensionId)
                        self.set_block(
                            blockPos, 
                            {"name": blockName + "_lava", "aux": blockDict["aux"]}, 
                            0, dimensionId, True
                        )
                        self.play_sound("bucket.empty_lava", entityId, blockPos)
                        return True
        return False
    
    def on_use(self, args):
        """厕所被使用"""
        pid = args["playerId"]
        blockName = args["blockName"]
        itemDict = args["itemDict"]
        dimensionId = args["dimensionId"]
        x, y, z = args["x"], args["y"], args["z"]
        
        if not itemDict:
            return False
        
        itemName = itemDict["newItemName"]
        
        # 空桶从岩浆厕所取岩浆
        if itemName == "minecraft:bucket":
            if blockName in modConfig.LAVA_TOILET_ID:
                self.consume_item(pid, itemDict)
                self.call_client(pid, "OnItemUse", {})
                self.give_item(pid, {"newItemName": "minecraft:lava_bucket", "count": 1, "newAuxValue": 0})
                self.play_sound("bucket.fill_lava", pid)
                # 恢复为普通厕所
                self.set_block((x, y, z), {"name": blockName[:-5], "aux": args["aux"]}, 0, dimensionId, True)
                return True
        
        # 空瓶从厕所收集尿液
        elif itemName == "minecraft:glass_bottle":
            if blockName in modConfig.ALL_TOILET_ID:
                self.consume_item(pid, itemDict)
                self.call_client(pid, "OnItemUse", {})
                self.give_item(pid, {"newItemName": "poopsky:urine_bottle", "count": 1, "newAuxValue": 0})
                return True
        
        # 厕所连通器
        elif itemName == "poopsky:toilet_linker":
            if blockName in modConfig.ALL_TOILET_ID:
                # 检查是否潜行（潜行清空）
                if self.CF.CreatePlayer(pid).isSneaking():
                    success, msg = self.clear_linker_state(pid)
                    self._send_linker_message(pid, msg)
                else:
                    success, msg = self.use_toilet_linker(pid, (x, y, z), dimensionId)
                    self._send_linker_message(pid, msg)
                return True
        
        return False
    
    def on_ground(self, args):
        """实体落地事件 - 检测厕所传送"""
        entityId = args["id"]
        motionComp = self.CF.CreateActorMotion(entityId)
        motion = motionComp.GetMotion()
        
        # 获取实体位置
        pos = self.CF.CreatePos(entityId).GetFootPos()
        if not pos:
            return False
        
        # 计算脚下方块坐标
        blockX = int(pos[0]) if pos[0] >= 0 else int(pos[0]) - 1
        blockY = int(pos[1]) - 1
        blockZ = int(pos[2]) if pos[2] >= 0 else int(pos[2]) - 1
        blockPos = (blockX, blockY, blockZ)
        
        # 获取维度和方块信息
        dimensionId = self.CF.CreateDimension(entityId).GetEntityDimensionId()
        blockDict = self.get_block(blockPos, dimensionId)
        
        if not blockDict:
            return False
        
        blockName = blockDict["name"]
        
        # 检查是否是厕所
        if blockName not in modConfig.ALL_TOILET_ID:
            return False
        
        # 获取重力值
        gravity = self.CF.CreateGravity(entityId).GetGravity()
        if not gravity:
            gravity = 0.08
        
        # 使用重力和速度计算等效落高: h = v² / (2 * g)
        # motion[1] 是向下速度（负值），取绝对值计算
        if not motion:
            return False
        velocityY = abs(motion[1])
        fallDistance = (velocityY * velocityY) / (2 * gravity)
        
        # 检查落高是否足够 (至少1格)
        if fallDistance < 1.0:
            return False
        
        # 检查实体是否在中心区域
        if not self._is_entity_centered(blockPos, pos):
            return False
        
        # 检查是否有连接的目标厕所
        targetPos, targetDim = self._get_linked_toilet(blockPos, dimensionId)
        if targetPos is None:
            return False
        
        # 执行传送
        self.teleport_entity(entityId, targetPos, targetDim, fallDistance)
        return True
    
    def _send_linker_message(self, pid, msg):
        """发送连通器提示消息"""
        messages = {
            "selected_first": "§e已选择第一个厕所",
            "selected_second": "§e已选择第二个厕所",
            "linked": "§a厕所连接成功！",
            "cleared": "§c已清除连通器数据",
            "same_toilet": "§c不能选择同一个厕所",
            "not_toilet": "§c请对准厕所使用",
            "error": "§c发生错误"
        }
        message = messages.get(msg, msg)
        self.CF.CreateMsg(self.LID).NotifyOneMessage(pid, message, "§f")
    
    def on_fall_on(self, args):
        """
        实体落到厕所上 - 传送逻辑
        需要在serverListen.py中监听OnEntityFallOnBlockServerEvent
        """
        entityId = args["entityId"]
        blockPos = (args["blockPosX"], args["blockPosY"], args["blockPosZ"])
        fallDistance = args.get("fallDistance", 0)
        dimensionId = args["dimensionId"]
        blockName = args["blockName"]
        
        # 检查是否是厕所
        if blockName not in modConfig.ALL_TOILET_ID:
            return False
        
        # 检查落高是否足够
        if fallDistance < 1.0:
            return False
        
        # 检查实体是否在中心区域
        entityPos = self.CF.CreatePos(entityId).GetFootPos()
        if not entityPos or not self._is_entity_centered(blockPos, entityPos):
            return False
        
        # 检查是否有连接的目标厕所
        targetPos, targetDim = self._get_linked_toilet(blockPos, dimensionId)
        if targetPos is None:
            return False
        
        # 执行传送
        self.teleport_entity(entityId, targetPos, targetDim, fallDistance)
        return True
    
    def update(self):
        """每tick更新 - 处理蹲厕所拉屎"""
        import random
        to_remove = []
        
        for entityId, summonCount in self.PlayerPoopSummon.items():
            if summonCount >= 30:
                to_remove.append(entityId)
                x, y, z = self.CF.CreatePos(entityId).GetFootPos()
                dime = self.CF.CreateDimension(entityId).GetEntityDimensionId()
                
                # 生成粪便
                itemDict = {'itemName': 'poopsky:poop', 'count': 1}
                
                # 播放音效
                if random.randint(0, 1) == 0:
                    self.CF.CreateCommand(self.LID).SetCommand(
                        "/playsound poop1 @a {} {} {} {} {} {}".format(
                            x, y, z, random.uniform(0.8, 1.2), 
                            random.uniform(0.5, 1.5), random.uniform(0.05, 0.1)
                        )
                    )
                else:
                    self.CF.CreateCommand(self.LID).SetCommand(
                        "/playsound poop2 @a {} {} {} {} {} {}".format(
                            x, y, z, random.uniform(0.8, 1.2),
                            random.uniform(0.5, 1.5), random.uniform(0.05, 0.1)
                        )
                    )
                
                # 粒子效果
                self.play_particle("poopsky:poop_particle", (x, y, z))
                
                # 增加饥饿值
                value = self.CF.CreatePlayer(entityId).GetPlayerCurrentExhaustionValue()
                self.CF.CreatePlayer(entityId).SetPlayerCurrentExhaustionValue(value + 1.0)
                
                # 生成掉落物
                self.spawn_item(itemDict, dime, (x, y, z))
        
        for entityId in to_remove:
            del self.PlayerPoopSummon[entityId]
