# Copilot Instructions - 空中厕所 (PoopSky) 附加包

## 项目概述
这是一个**网易我的世界基岩版 (MC Studio)** 附加包项目，命名空间为 `poopsky`。项目包含行为包 (`behavior_pack_Z6mMrsGM`) 和资源包 (`resource_pack_p69M2JA2`)，使用网易专有的 Python Mod API 实现自定义游戏逻辑。

## 架构核心

### 面向对象的处理器架构
项目采用**处理器模式**，将不同类型方块/物品的逻辑分离到独立的处理器类中：

```
server/
├── baseServer.py          # 服务端基类
├── serverListen.py        # 主服务端（事件分发）
└── handlers/              # 处理器目录
    ├── baseHandler.py     # 处理器基类
    ├── toiletHandler.py   # 厕所处理器
    ├── poopBlockHandler.py # 粪便方块处理器
    ├── bambooHandler.py   # 竹子处理器
    ├── compooperHandler.py # 堆肥桶处理器
    ├── cropHandler.py     # 作物处理器
    ├── stoolHandler.py    # 粪凳处理器
    └── itemHandler.py     # 物品/效果/背包/铁砧/维度处理器
```

### 添加新功能的模式
1. 在 `handlers/` 下创建新处理器，继承 `BaseHandler`
2. 定义 `BLOCK_IDS` 列表（处理的方块ID）
3. 重写需要的事件方法（如 `on_use`、`on_destroy`）
4. 在 `serverListen.py` 中导入并注册处理器

```python
# handlers/myHandler.py
from baseHandler import BaseHandler

class MyHandler(BaseHandler):
    BLOCK_IDS = ["poopsky:my_block"]
    
    def on_use(self, args):
        # 处理方块使用逻辑
        return True  # 返回 True 表示已处理
```

### 客户端-服务端通信模式
```python
# 服务端调用客户端
self.call_client(playerId, "OnItemUse", {"key": "value"})

# 客户端调用服务端
self.CallServer("UiInitFinished", {"pid": PID})
```

### 处理器基类工具方法
```python
# 常用方法（在 BaseHandler 中定义）
self.get_block(pos, dimensionId)        # 获取方块
self.set_block(pos, blockDict, ...)     # 设置方块
self.play_sound(sound, pid, pos)        # 播放音效
self.play_particle(particle, pos)       # 播放粒子
self.spawn_item(itemDict, dimensionId, pos)  # 生成掉落物
self.consume_item(pid, itemDict)        # 消耗手持物品
self.add_achievement(pid, id, count)    # 添加成就
```

## 关键配置集中管理

[modConfig.py](behavior_pack_Z6mMrsGM/PoopSkyScripts/modConfig.py) 是核心配置文件，包含：
- `MOD_NAME = "PoopSky"` - 模组标识符
- `POOP_TOILET_ID` / `ALL_TOILET_ID` - 厕所方块ID列表
- `POOP_BLOCK_ID` / `POOP_HEIGHT_ID` - 粪便方块ID列表
- `BONE_POWDER_BLOCK_ID` - 可被粪便催熟的方块列表

**添加新方块时**，必须同步更新 `modConfig.py` 中的相应列表，并在对应处理器的 `BLOCK_IDS` 中添加。

## 目录结构约定

| 目录 | 用途 |
|------|------|
| `netease_blocks/` | 自定义方块定义 (JSON) |
| `netease_items_beh/` | 物品行为定义 |
| `entities/` | 实体行为定义 |
| `loot_tables/` | 掉落物配置 |
| `customAchievements/` | 自定义成就 (网易特有) |
| `structures/` | 结构文件 |

## 网易特有组件

### 方块定义格式
```json
{
  "format_version": "1.10.0",
  "minecraft:block": {
    "components": {
      "netease:random_tick": { "enable": true, "tick_to_script": true },
      "netease:solid": { "value": false },
      "netease:may_place_on": { "block": ["poopsky:poop_block"] }
    },
    "description": { "identifier": "poopsky:poop_sapling", "category": "poopsky" }
  }
}
```

## 编码规范

1. **文件编码**: 所有 Python 文件必须以 `# -*- coding: utf-8 -*-` 开头
2. **命名空间**: 自定义内容使用 `poopsky:` 前缀
3. **处理器返回值**: 事件处理方法返回 `True` 表示已处理，`False` 表示继续传递
4. **坐标元组**: 使用 `(x, y, z)` 格式
5. **方块状态**: 使用 `{"name": "block_id", "aux": 0}` 字典格式

## 注意事项

- 此项目使用**网易中国版 MC API**，与国际版 Bedrock Script API 不兼容
- `LID = serverApi.GetLevelId()` 在服务端和客户端获取方式不同
- 客户端特有: `PID = clientApi.GetLocalPlayerId()`
