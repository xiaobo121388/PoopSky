# -*- coding: utf-8 -*-

import mod.client.extraClientApi as clientApi
from ... import modConfig

ViewBinder = clientApi.GetViewBinderCls()
ViewRequest = clientApi.GetViewViewRequestCls()
ScreenNode = clientApi.GetScreenNodeCls()
CF = clientApi.GetEngineCompFactory()
LID = clientApi.GetLevelId()
CT = clientApi.GetSystem(modConfig.MOD_NAME, modConfig.CLIENT_SYSTEM)


class SkyblockSetting(ScreenNode):

    def __init__(self, namespace, name, param):
        ScreenNode.__init__(self, namespace, name, param)
        

    def Create(self):
        pass



