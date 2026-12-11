import os
import app
import dbg
import grp
import item
import background
import chr
import chrmgr
import player
import snd
import chat
import textTail
import snd
import net
import effect
import wndMgr
import fly
import systemSetting
import quest
import guild
import skill
import messenger
import localeInfo
import constInfo
import exchange
import ime

import ui
import uiCommon
import uiPhaseCurtain
import uiMapNameShower
import uiAffectShower
import uiCastBar # CAST_BAR
import uiPlayerGauge
import uiTarget

# PRIVATE_SHOP_PRICE_LIST
import uiPrivateShopBuilder
# END_OF_PRIVATE_SHOP_PRICE_LIST

import mouseModule
import consoleModule
import localeInfo

import playerSettingModule
import interfacemodule as interfaceModule

import musicInfo
import debugInfo
import stringCommander

if app.ENABLE_ITEM_SHOP_SYSTEM:
	import uiItemShop

if app.KYGN_CHEST_INFO:
	import cri

if app.__GEM_SHOP__:
	import gem

# Karakter Gecisi (bkz. uicharswitch.py; exe app.ENABLE_CHAR_SWITCH_LINGER, server ENABLE_CHAR_SWITCH_LINGER).
# Toleransli import: dosya pack'te eksik/hataliysa oyuna giris kilitlenmesin, ozellik kapali calissin.
uicharswitch = None
if getattr(app, "ENABLE_CHAR_SWITCH_LINGER", 0):
	try:
		import uicharswitch
	except Exception:
		uicharswitch = None
		dbg.TraceError("uicharswitch import basarisiz")

from _weakref import proxy

# SCREENSHOT_CWDSAVE
SCREENSHOT_CWDSAVE = True
SCREENSHOT_DIR = None

cameraDistance = 1550.0
cameraPitch = 27.0
cameraRotation = 0.0
cameraHeight = 100.0

testAlignment = 0

class GameWindow(ui.ScriptWindow):
	def __init__(self, stream):
		ui.ScriptWindow.__init__(self, "GAME")
		self.SetWindowName("game")
		net.SetPhaseWindow(net.PHASE_WINDOW_GAME, self)
		if app.KYGN_CHEST_INFO:
			cri.SetGameWindow(self)
		player.SetGameWindow(self)

		self.quickSlotPageIndex = 0
		self.lastPKModeSendedTime = 0
		self.pressNumber = None

		self.guildWarQuestionDialog = None
		self.interface = None
		self.targetBoard = None
		self.console = None
		self.mapNameShower = None
		self.affectShower = None
		self.castBar = None # CAST_BAR
		self.playerGauge = None
		if constInfo.TEST_BUILD_WATERMARK_ENABLE:
			self.testBuildMark = None
			self.testBuildMark2 = None

		self.stream=stream
		self.interface = interfaceModule.Interface()
		self.interface.MakeInterface()
		self.interface.ShowDefaultWindows()

		self.curtain = uiPhaseCurtain.PhaseCurtain()
		self.curtain.speed = 0.03
		self.curtain.Hide()

		self.targetBoard = uiTarget.TargetBoard()
		self.targetBoard.SetWhisperEvent(ui.__mem_func__(self.interface.OpenWhisperDialog))
		if app.ENABLE_GIFT_SEND_SYSTEM:
			self.targetBoard.SetGiftSendEvent(ui.__mem_func__(self.interface.OpenGiftSendDialog))
		self.targetBoard.Hide()

		self.console = consoleModule.ConsoleWindow()
		self.console.BindGameClass(self)
		self.console.SetConsoleSize(wndMgr.GetScreenWidth(), 200)
		self.console.Hide()

		self.mapNameShower = uiMapNameShower.MapNameShower()
		self.affectShower = uiAffectShower.AffectShower()
		self.castBar = uiCastBar.CastBar() # CAST_BAR

		if app.ENABLE_EXCHANGE_LOG or app.ENABLE_CHARACTER_CHEST:
			constInfo.SetGameInstance(self)

		self.playerGauge = uiPlayerGauge.PlayerGauge(self)
		self.playerGauge.Hide()

		self.itemDropQuestionDialog = None

		self.__SetQuickSlotMode()

		self.__ServerCommand_Build()
		self.__ProcessPreservedServerCommand()

		self.partyRequestQuestionDialog = None
		self.partyInviteQuestionDialog = None

	def __del__(self):
		player.SetGameWindow(0)
		net.ClearPhaseWindow(net.PHASE_WINDOW_GAME, self)
		if app.KYGN_CHEST_INFO:
			cri.SetGameWindow(0)
		ui.ScriptWindow.__del__(self)

	def Open(self):
		app.SetFrameSkip(1)

		self.SetSize(wndMgr.GetScreenWidth(), wndMgr.GetScreenHeight())

		self.quickSlotPageIndex = 0
		self.PickingCharacterIndex = -1
		self.PickingItemIndex = -1
		self.consoleEnable = False
		self.isShowDebugInfo = False
		self.ShowNameFlag = False

		self.enableXMasBoom = False
		self.startTimeXMasBoom = 0.0
		self.indexXMasBoom = 0

		global cameraDistance, cameraPitch, cameraRotation, cameraHeight

		app.SetCamera(cameraDistance, cameraPitch, cameraRotation, cameraHeight)

		if constInfo.ENABLE_SPECIAL_CAMERA_MODE:
			if chr.IsGameMaster(player.GetMainCharacterIndex()):
				app.EnableSpecialCameraMode()

		constInfo.SET_DEFAULT_CAMERA_MAX_DISTANCE()
		constInfo.SET_DEFAULT_CHRNAME_COLOR()
		constInfo.SET_DEFAULT_FOG_LEVEL()
		constInfo.SET_DEFAULT_CONVERT_EMPIRE_LANGUAGE_ENABLE()
		constInfo.SET_DEFAULT_USE_ITEM_WEAPON_TABLE_ATTACK_BONUS()
		constInfo.SET_DEFAULT_USE_SKILL_EFFECT_ENABLE()

		if app.ENABLE_CHARACTER_CHEST:
			import uicharacterchest
			uicharacterchest.ResetCharacterChestState()
			if self.interface:
				self.interface.CloseAllCharacterChestWindows()

		# TWO_HANDED_WEAPON_ATTACK_SPEED_UP
		constInfo.SET_TWO_HANDED_WEAPON_ATT_SPEED_DECREASE_VALUE()
		# END_OF_TWO_HANDED_WEAPON_ATTACK_SPEED_UP

		if app.ENABLE_NIGHT_MODE_OPTION:
			constInfo.APPLY_NIGHT_MODE()

		import event
		event.SetLeftTimeString(localeInfo.UI_LEFT_TIME)

		textTail.EnablePKTitle(constInfo.PVPMODE_ENABLE)

		if constInfo.PVPMODE_TEST_ENABLE:
			self.testPKMode = ui.TextLine()
			self.testPKMode.SetFontName(localeInfo.UI_DEF_FONT)
			self.testPKMode.SetPosition(0, 15)
			self.testPKMode.SetWindowHorizontalAlignCenter()
			self.testPKMode.SetHorizontalAlignCenter()
			self.testPKMode.SetFeather()
			self.testPKMode.SetOutline()
			self.testPKMode.Show()

			self.testAlignment = ui.TextLine()
			self.testAlignment.SetFontName(localeInfo.UI_DEF_FONT)
			self.testAlignment.SetPosition(0, 35)
			self.testAlignment.SetWindowHorizontalAlignCenter()
			self.testAlignment.SetHorizontalAlignCenter()
			self.testAlignment.SetFeather()
			self.testAlignment.SetOutline()
			self.testAlignment.Show()

		if constInfo.TEST_BUILD_WATERMARK_ENABLE:
			self.testBuildMark = ui.TextLine()
			self.testBuildMark.SetParent(self)
			self.testBuildMark.SetFontName("Tahoma:14b")
			self.testBuildMark.SetPosition(0, 110)
			self.testBuildMark.SetWindowHorizontalAlignCenter()
			# self.testBuildMark.SetWindowVerticalAlignCenter()
			self.testBuildMark.SetHorizontalAlignCenter()
			# self.testBuildMark.SetVerticalAlignCenter()
			self.testBuildMark.SetFeather()
			self.testBuildMark.SetOutline()
			self.testBuildMark.SetPackedFontColor(0xFFFFFFFF)
			self.testBuildMark.SetText(constInfo.TEST_BUILD_WATERMARK_TEXT)
			self.testBuildMark.Show()

			self.testBuildMark2 = ui.TextLine()
			self.testBuildMark2.SetParent(self)
			self.testBuildMark2.SetFontName("Tahoma:14b")
			self.testBuildMark2.SetPosition(0, 135)
			self.testBuildMark2.SetWindowHorizontalAlignCenter()
			# self.testBuildMark.SetWindowVerticalAlignCenter()
			self.testBuildMark2.SetHorizontalAlignCenter()
			# self.testBuildMark.SetVerticalAlignCenter()
			self.testBuildMark2.SetFeather()
			self.testBuildMark2.SetOutline()
			self.testBuildMark2.SetPackedFontColor(0xFFFFFFFF)
			self.testBuildMark2.SetText(constInfo.TEST_BUILD_WATERMARK_TEXT2)
			self.testBuildMark2.Show()

		self.__BuildKeyDict()
		self.__BuildDebugInfo()

		# PRIVATE_SHOP_PRICE_LIST
		uiPrivateShopBuilder.Clear()
		# END_OF_PRIVATE_SHOP_PRICE_LIST

		# UNKNOWN_UPDATE
		exchange.InitTrading()
		# END_OF_UNKNOWN_UPDATE


		## Sound
		snd.SetMusicVolume(systemSetting.GetMusicVolume()*net.GetFieldMusicVolume())
		snd.SetSoundVolume(systemSetting.GetSoundVolume())

		netFieldMusicFileName = net.GetFieldMusicFileName()
		if netFieldMusicFileName:
			snd.FadeInMusic("BGM/" + netFieldMusicFileName)
		elif musicInfo.fieldMusic != "":
			snd.FadeInMusic("BGM/" + musicInfo.fieldMusic)

		self.__SetQuickSlotMode()
		self.__SelectQuickPage(self.quickSlotPageIndex)

		self.SetFocus()
		self.Show()
		app.ShowCursor()

		net.SendEnterGamePacket()

		# Karakter Gecisi: oturum bilgisini kaydet, bekleyen karakterle eslemeyi planla (bkz. uicharswitch.py)
		if uicharswitch:
			uicharswitch.GetState().OnGameStart(self.stream)

		# Kure Avi: client hazir bildirimi (server ENABLE_ORB_EVENT; bkz. uiorbevent.py)
		if getattr(app, "ENABLE_ORB_EVENT", 0):
			net.SendChatPacket("/orb_ready")

		# START_GAME_ERROR_EXIT
		try:
			self.StartGame()
		except:
			import exception
			exception.Abort("GameWindow.Open")
		# END_OF_START_GAME_ERROR_EXIT

		# ex) cubeInformation[20383] = [ {"rewordVNUM": 72723, "rewordCount": 1, "materialInfo": "101,1&102,2", "price": 999 }, ... ]
		self.cubeInformation = {}
		self.currentCubeNPC = 0

	def Close(self):
		self.Hide()
		
		if app.__GEM_SHOP__:
			gem.Clear()

		global cameraDistance, cameraPitch, cameraRotation, cameraHeight
		(cameraDistance, cameraPitch, cameraRotation, cameraHeight) = app.GetCamera()

		if musicInfo.fieldMusic != "":
			snd.FadeOutMusic("BGM/"+ musicInfo.fieldMusic)

		self.onPressKeyDict = None
		self.onClickKeyDict = None

		chat.Close()
		snd.StopAllSound()
		grp.InitScreenEffect()
		chr.Destroy()
		textTail.Clear()
		quest.Clear()
		background.Destroy()
		guild.Destroy()
		messenger.Destroy()
		skill.ClearSkillData()
		wndMgr.Unlock()
		mouseModule.mouseController.DeattachObject()

		if self.guildWarQuestionDialog:
			self.guildWarQuestionDialog.Close()

		self.guildNameBoard = None
		self.partyRequestQuestionDialog = None
		self.partyInviteQuestionDialog = None
		self.guildInviteQuestionDialog = None
		self.guildWarQuestionDialog = None
		self.messengerAddFriendQuestion = None

		# UNKNOWN_UPDATE
		self.itemDropQuestionDialog = None
		# END_OF_UNKNOWN_UPDATE

		# QUEST_CONFIRM
		self.confirmDialog = None
		# END_OF_QUEST_CONFIRM

		self.PrintCoord = None
		self.FrameRate = None
		self.Pitch = None
		self.Splat = None
		self.TextureNum = None
		self.ObjectNum = None
		self.ViewDistance = None
		self.PrintMousePos = None

		self.ClearDictionary()

		self.playerGauge = None

		# CAST_BAR
		if self.castBar:
			self.castBar.Destroy()
			self.castBar = None
		# END_OF_CAST_BAR

		self.mapNameShower = None
		self.affectShower = None

		if self.console:
			self.console.BindGameClass(0)
			self.console.Close()
			self.console=None

		if self.targetBoard:
			self.targetBoard.Destroy()
			self.targetBoard = None

		if self.interface:
			if self.interface.wndMiniMap:
				self.interface.wndMiniMap.PersistAtlasZoom()
			if app.ENABLE_CHARACTER_CHEST:
				self.interface.CloseAllCharacterChestWindows()
			self.interface.HideAllWindows()
			self.interface.Close()
			self.interface=None
		elif app.ENABLE_CHARACTER_CHEST:
			import uicharacterchest
			uicharacterchest.ResetCharacterChestState()

		player.ClearSkillDict()
		player.ResetCameraRotation()

		self.KillFocus()

		if app.ENABLE_EXCHANGE_LOG or app.ENABLE_CHARACTER_CHEST:
			constInfo.SetGameInstance(None)

		app.HideCursor()

		constInfo.SET_ITEM_QUESTION_DIALOG_STATUS(0)

		print("---------------------------------------------------------------------------- CLOSE GAME WINDOW")

	def __BuildKeyDict(self):
		onPressKeyDict = {}


		onPressKeyDict[app.DIK_1]	= lambda : self.__PressNumKey(1)
		onPressKeyDict[app.DIK_2]	= lambda : self.__PressNumKey(2)
		onPressKeyDict[app.DIK_3]	= lambda : self.__PressNumKey(3)
		onPressKeyDict[app.DIK_4]	= lambda : self.__PressNumKey(4)
		onPressKeyDict[app.DIK_5]	= lambda : self.__PressNumKey(5)
		onPressKeyDict[app.DIK_6]	= lambda : self.__PressNumKey(6)
		onPressKeyDict[app.DIK_7]	= lambda : self.__PressNumKey(7)
		onPressKeyDict[app.DIK_8]	= lambda : self.__PressNumKey(8)
		onPressKeyDict[app.DIK_9]	= lambda : self.__PressNumKey(9)
		onPressKeyDict[app.DIK_F1]	= lambda : self.__PressQuickSlot(4)
		onPressKeyDict[app.DIK_F2]	= lambda : self.__PressQuickSlot(5)
		onPressKeyDict[app.DIK_F3]	= lambda : self.__PressQuickSlot(6)
		onPressKeyDict[app.DIK_F4]	= lambda : self.__PressQuickSlot(7)

		if app.WJ_NEW_DROP_DIALOG:
			onPressKeyDict[app.DIK_F5]	= lambda : self.interface.OpenDeleteItem()

		if app.ENABLE_EXCHANGE_LOG:
			onPressKeyDict[app.DIK_F6]	= lambda : self.interface.OpenExchangeLog()

		onPressKeyDict[app.DIK_F7]	= lambda : self.interface.OpenShopSearch()

		if app.ENABLE_GIFT_SEND_SYSTEM:
			onPressKeyDict[app.DIK_F8]	= lambda : self.interface.ToggleGiftSendDialog()

		if app.ENABLE_GM_PLAYER_PANEL or app.ENABLE_BULK_POTION_PANEL:
			onPressKeyDict[app.DIK_TAB]	= lambda : self.interface.ToggleTabPanel()

		onPressKeyDict[app.DIK_LALT]		= lambda : self.ShowName()
		onPressKeyDict[app.DIK_LCONTROL]	= lambda : self.ShowMouseImage()
		onPressKeyDict[app.DIK_SYSRQ]		= lambda : self.SaveScreen()
		onPressKeyDict[app.DIK_SPACE]		= lambda : self.StartAttack()

		onPressKeyDict[app.DIK_UP]			= lambda : self.MoveUp()
		onPressKeyDict[app.DIK_DOWN]		= lambda : self.MoveDown()
		onPressKeyDict[app.DIK_LEFT]		= lambda : self.MoveLeft()
		onPressKeyDict[app.DIK_RIGHT]		= lambda : self.MoveRight()
		onPressKeyDict[app.DIK_W]			= lambda : self.MoveUp()
		onPressKeyDict[app.DIK_S]			= lambda : self.MoveDown()
		onPressKeyDict[app.DIK_A]			= lambda : self.MoveLeft()
		onPressKeyDict[app.DIK_D]			= lambda : self.MoveRight()

		onPressKeyDict[app.DIK_E]			= lambda: app.RotateCamera(app.CAMERA_TO_POSITIVE)
		onPressKeyDict[app.DIK_R]			= lambda: app.ZoomCamera(app.CAMERA_TO_NEGATIVE)
		#onPressKeyDict[app.DIK_F]			= lambda: app.ZoomCamera(app.CAMERA_TO_POSITIVE)
		onPressKeyDict[app.DIK_T]			= lambda: app.PitchCamera(app.CAMERA_TO_NEGATIVE)
		onPressKeyDict[app.DIK_G]			= self.__PressGKey
		onPressKeyDict[app.DIK_Q]			= self.__PressQKey

		onPressKeyDict[app.DIK_NUMPAD9]		= lambda: app.MovieResetCamera()
		onPressKeyDict[app.DIK_NUMPAD4]		= lambda: app.MovieRotateCamera(app.CAMERA_TO_NEGATIVE)
		onPressKeyDict[app.DIK_NUMPAD6]		= lambda: app.MovieRotateCamera(app.CAMERA_TO_POSITIVE)
		onPressKeyDict[app.DIK_PGUP]		= lambda: app.MovieZoomCamera(app.CAMERA_TO_NEGATIVE)
		onPressKeyDict[app.DIK_PGDN]		= lambda: app.MovieZoomCamera(app.CAMERA_TO_POSITIVE)
		onPressKeyDict[app.DIK_NUMPAD8]		= lambda: app.MoviePitchCamera(app.CAMERA_TO_NEGATIVE)
		onPressKeyDict[app.DIK_NUMPAD2]		= lambda: app.MoviePitchCamera(app.CAMERA_TO_POSITIVE)
		onPressKeyDict[app.DIK_GRAVE]		= lambda : self.PickUpItem()
		onPressKeyDict[app.DIK_Z]			= lambda : self.PickUpItem()
		onPressKeyDict[app.DIK_C]			= lambda state = "STATUS": self.interface.ToggleCharacterWindow(state)
		onPressKeyDict[app.DIK_V]			= lambda state = "SKILL": self.interface.ToggleCharacterWindow(state)
		#onPressKeyDict[app.DIK_B]			= lambda state = "EMOTICON": self.interface.ToggleCharacterWindow(state)
		onPressKeyDict[app.DIK_N]			= lambda state = "QUEST": self.interface.ToggleCharacterWindow(state)
		onPressKeyDict[app.DIK_I]			= lambda : self.interface.ToggleInventoryWindow()
		onPressKeyDict[app.DIK_O]			= lambda : self.interface.ToggleDragonSoulWindowWithNoInfo()
		onPressKeyDict[app.DIK_M]			= lambda : self.interface.PressMKey()
		#onPressKeyDict[app.DIK_H]			= lambda : self.interface.OpenHelpWindow()
		onPressKeyDict[app.DIK_ADD]			= lambda : self.interface.MiniMapScaleUp()
		onPressKeyDict[app.DIK_SUBTRACT]	= lambda : self.interface.MiniMapScaleDown()
		onPressKeyDict[app.DIK_L]			= lambda : self.interface.ToggleChatLogWindow()
		onPressKeyDict[app.DIK_COMMA]		= lambda : self.ShowConsole()		# "`" key
		onPressKeyDict[app.DIK_LSHIFT]		= lambda : self.__SetQuickPageMode()

		onPressKeyDict[app.DIK_J]			= lambda : self.__PressJKey()
		onPressKeyDict[app.DIK_H]			= lambda : self.__PressHKey()
		onPressKeyDict[app.DIK_B]			= lambda : self.__PressBKey()
		onPressKeyDict[app.DIK_F]			= lambda : self.__PressFKey()

		# CUBE_TEST
		#onPressKeyDict[app.DIK_K]			= lambda : self.interface.OpenCubeWindow()
		# CUBE_TEST_END

		self.onPressKeyDict = onPressKeyDict

		onClickKeyDict = {}
		onClickKeyDict[app.DIK_UP] = lambda : self.StopUp()
		onClickKeyDict[app.DIK_DOWN] = lambda : self.StopDown()
		onClickKeyDict[app.DIK_LEFT] = lambda : self.StopLeft()
		onClickKeyDict[app.DIK_RIGHT] = lambda : self.StopRight()
		onClickKeyDict[app.DIK_SPACE] = lambda : self.EndAttack()

		onClickKeyDict[app.DIK_W] = lambda : self.StopUp()
		onClickKeyDict[app.DIK_S] = lambda : self.StopDown()
		onClickKeyDict[app.DIK_A] = lambda : self.StopLeft()
		onClickKeyDict[app.DIK_D] = lambda : self.StopRight()
		onClickKeyDict[app.DIK_Q] = lambda: app.RotateCamera(app.CAMERA_STOP)
		onClickKeyDict[app.DIK_E] = lambda: app.RotateCamera(app.CAMERA_STOP)
		onClickKeyDict[app.DIK_R] = lambda: app.ZoomCamera(app.CAMERA_STOP)
		onClickKeyDict[app.DIK_F] = lambda: app.ZoomCamera(app.CAMERA_STOP)
		onClickKeyDict[app.DIK_T] = lambda: app.PitchCamera(app.CAMERA_STOP)
		onClickKeyDict[app.DIK_G] = lambda: self.__ReleaseGKey()
		onClickKeyDict[app.DIK_NUMPAD4] = lambda: app.MovieRotateCamera(app.CAMERA_STOP)
		onClickKeyDict[app.DIK_NUMPAD6] = lambda: app.MovieRotateCamera(app.CAMERA_STOP)
		onClickKeyDict[app.DIK_PGUP] = lambda: app.MovieZoomCamera(app.CAMERA_STOP)
		onClickKeyDict[app.DIK_PGDN] = lambda: app.MovieZoomCamera(app.CAMERA_STOP)
		onClickKeyDict[app.DIK_NUMPAD8] = lambda: app.MoviePitchCamera(app.CAMERA_STOP)
		onClickKeyDict[app.DIK_NUMPAD2] = lambda: app.MoviePitchCamera(app.CAMERA_STOP)
		onClickKeyDict[app.DIK_LALT] = lambda: self.HideName()
		onClickKeyDict[app.DIK_LCONTROL] = lambda: self.HideMouseImage()
		onClickKeyDict[app.DIK_LSHIFT] = lambda: self.__SetQuickSlotMode()

		#if constInfo.PVPMODE_ACCELKEY_ENABLE:
		#	onClickKeyDict[app.DIK_B] = lambda: self.ChangePKMode()

		self.onClickKeyDict=onClickKeyDict

	def __PressNumKey(self,num):
		if app.IsPressed(app.DIK_LCONTROL) or app.IsPressed(app.DIK_RCONTROL):

			if num >= 1 and num <= 9:
				if(chrmgr.IsPossibleEmoticon(-1)):
					chrmgr.SetEmoticon(-1,int(num)-1)
					net.SendEmoticon(int(num)-1)
		else:
			if num >= 1 and num <= 4:
				self.pressNumber(num-1)

	def __ClickBKey(self):
		if app.IsPressed(app.DIK_LCONTROL) or app.IsPressed(app.DIK_RCONTROL):
			return
		else:
			if constInfo.PVPMODE_ACCELKEY_ENABLE:
				self.ChangePKMode()


	def	__PressJKey(self):
		if app.IsPressed(app.DIK_LCONTROL) or app.IsPressed(app.DIK_RCONTROL):
			if player.IsMountingHorse():
				net.SendChatPacket("/unmount")
			else:
				#net.SendChatPacket("/user_horse_ride")
				if not uiPrivateShopBuilder.IsBuildingPrivateShop():
					for i in xrange(player.INVENTORY_PAGE_SIZE*player.INVENTORY_PAGE_COUNT):
						if player.GetItemIndex(i) in (71114, 71116, 71118, 71120):
							net.SendItemUsePacket(i)
							break
	def	__PressHKey(self):
		if app.IsPressed(app.DIK_LCONTROL) or app.IsPressed(app.DIK_RCONTROL):
			net.SendChatPacket("/user_horse_ride")
		else:
			if app.ENABLE_WIKI:
				self.interface.OpenWikiWindow()
			else:
				self.interface.OpenHelpWindow()

	def	__PressBKey(self):
		if app.IsPressed(app.DIK_LCONTROL) or app.IsPressed(app.DIK_RCONTROL):
			net.SendChatPacket("/user_horse_back")
		else:
			state = "EMOTICON"
			self.interface.ToggleCharacterWindow(state)

	def	__PressFKey(self):
		if app.IsPressed(app.DIK_LCONTROL) or app.IsPressed(app.DIK_RCONTROL):
			net.SendChatPacket("/user_horse_feed")
		else:
			app.ZoomCamera(app.CAMERA_TO_POSITIVE)

	def __PressGKey(self):
		if app.IsPressed(app.DIK_LCONTROL) or app.IsPressed(app.DIK_RCONTROL):
			net.SendChatPacket("/ride")
		else:
			if self.ShowNameFlag:
				self.interface.ToggleGuildWindow()
			else:
				app.PitchCamera(app.CAMERA_TO_POSITIVE)

	def	__ReleaseGKey(self):
		app.PitchCamera(app.CAMERA_STOP)

	def __PressQKey(self):
		if app.IsPressed(app.DIK_LCONTROL) or app.IsPressed(app.DIK_RCONTROL):
			if 0==interfaceModule.IsQBHide:
				interfaceModule.IsQBHide = 1
				self.interface.HideAllQuestButton()
			else:
				interfaceModule.IsQBHide = 0
				self.interface.ShowAllQuestButton()
		else:
			app.RotateCamera(app.CAMERA_TO_NEGATIVE)

	def __SetQuickSlotMode(self):
		self.pressNumber=ui.__mem_func__(self.__PressQuickSlot)

	def __SetQuickPageMode(self):
		self.pressNumber=ui.__mem_func__(self.__SelectQuickPage)

	def __PressQuickSlot(self, localSlotIndex):
		if localeInfo.IsARABIC():
			if 0 <= localSlotIndex and localSlotIndex < 4:
				player.RequestUseLocalQuickSlot(3-localSlotIndex)
			else:
				player.RequestUseLocalQuickSlot(11-localSlotIndex)
		else:
			player.RequestUseLocalQuickSlot(localSlotIndex)

	def __SelectQuickPage(self, pageIndex):
		self.quickSlotPageIndex = pageIndex
		player.SetQuickPage(pageIndex)

	def ToggleDebugInfo(self):
		self.isShowDebugInfo = not self.isShowDebugInfo

		if self.isShowDebugInfo:
			self.PrintCoord.Show()
			self.FrameRate.Show()
			self.Pitch.Show()
			self.Splat.Show()
			self.TextureNum.Show()
			self.ObjectNum.Show()
			self.ViewDistance.Show()
			self.PrintMousePos.Show()
		else:
			self.PrintCoord.Hide()
			self.FrameRate.Hide()
			self.Pitch.Hide()
			self.Splat.Hide()
			self.TextureNum.Hide()
			self.ObjectNum.Hide()
			self.ViewDistance.Hide()
			self.PrintMousePos.Hide()

	def __BuildDebugInfo(self):
		## Character Position Coordinate
		self.PrintCoord = ui.TextLine()
		self.PrintCoord.SetFontName(localeInfo.UI_DEF_FONT)
		self.PrintCoord.SetPosition(wndMgr.GetScreenWidth() - 270, 0)

		## Frame Rate
		self.FrameRate = ui.TextLine()
		self.FrameRate.SetFontName(localeInfo.UI_DEF_FONT)
		self.FrameRate.SetPosition(wndMgr.GetScreenWidth() - 270, 20)

		## Camera Pitch
		self.Pitch = ui.TextLine()
		self.Pitch.SetFontName(localeInfo.UI_DEF_FONT)
		self.Pitch.SetPosition(wndMgr.GetScreenWidth() - 270, 40)

		## Splat
		self.Splat = ui.TextLine()
		self.Splat.SetFontName(localeInfo.UI_DEF_FONT)
		self.Splat.SetPosition(wndMgr.GetScreenWidth() - 270, 60)

		##
		self.PrintMousePos = ui.TextLine()
		self.PrintMousePos.SetFontName(localeInfo.UI_DEF_FONT)
		self.PrintMousePos.SetPosition(wndMgr.GetScreenWidth() - 270, 80)

		# TextureNum
		self.TextureNum = ui.TextLine()
		self.TextureNum.SetFontName(localeInfo.UI_DEF_FONT)
		self.TextureNum.SetPosition(wndMgr.GetScreenWidth() - 270, 100)

		self.ObjectNum = ui.TextLine()
		self.ObjectNum.SetFontName(localeInfo.UI_DEF_FONT)
		self.ObjectNum.SetPosition(wndMgr.GetScreenWidth() - 270, 120)

		self.ViewDistance = ui.TextLine()
		self.ViewDistance.SetFontName(localeInfo.UI_DEF_FONT)
		self.ViewDistance.SetPosition(0, 0)

	def __NotifyError(self, msg):
		chat.AppendChat(chat.CHAT_TYPE_INFO, msg)

	def ChangePKMode(self):

		if not app.IsPressed(app.DIK_LCONTROL):
			return

		if player.GetStatus(player.LEVEL)<constInfo.PVPMODE_PROTECTED_LEVEL:
			self.__NotifyError(localeInfo.OPTION_PVPMODE_PROTECT % (constInfo.PVPMODE_PROTECTED_LEVEL))
			return

		curTime = app.GetTime()
		if curTime - self.lastPKModeSendedTime < constInfo.PVPMODE_ACCELKEY_DELAY:
			return

		self.lastPKModeSendedTime = curTime

		curPKMode = player.GetPKMode()
		nextPKMode = curPKMode + 1
		if nextPKMode == player.PK_MODE_PROTECT:
			if 0 == player.GetGuildID():
				chat.AppendChat(chat.CHAT_TYPE_INFO, localeInfo.OPTION_PVPMODE_CANNOT_SET_GUILD_MODE)
				nextPKMode = 0
			else:
				nextPKMode = player.PK_MODE_GUILD

		elif nextPKMode == player.PK_MODE_MAX_NUM:
			nextPKMode = 0

		net.SendChatPacket("/PKMode " + str(nextPKMode))
		print("/PKMode " + str(nextPKMode))

	def OnChangePKMode(self):

		self.interface.OnChangePKMode()

		try:
			self.__NotifyError(localeInfo.OPTION_PVPMODE_MESSAGE_DICT[player.GetPKMode()])
		except KeyError:
			print("UNKNOWN PVPMode[%d]" % (player.GetPKMode()))

		if constInfo.PVPMODE_TEST_ENABLE:
			curPKMode = player.GetPKMode()
			alignment, grade = chr.testGetPKData()
			self.pkModeNameDict = { 0 : "PEACE", 1 : "REVENGE", 2 : "FREE", 3 : "PROTECT", }
			self.testPKMode.SetText("Current PK Mode : " + self.pkModeNameDict.get(curPKMode, "UNKNOWN"))
			self.testAlignment.SetText("Current Alignment : " + str(alignment) + " (" + localeInfo.TITLE_NAME_LIST[grade] + ")")

	###############################################################################################
	###############################################################################################
	## Game Callback Functions

	# Start
	def StartGame(self):
		if getattr(app, "ENABLE_PLAYER_STATISTICS", 0):
			constInfo.RANKING_CACHE = {}
		self.RefreshInventory()
		self.RefreshEquipment()
		self.RefreshCharacter()
		self.RefreshSkill()

	# Refresh
	def CheckGameButton(self):
		if self.interface:
			self.interface.CheckGameButton()

	def RefreshAlignment(self):
		self.interface.RefreshAlignment()

	def RefreshStatus(self):
		self.CheckGameButton()

		if self.interface:
			self.interface.RefreshStatus()

		if self.playerGauge:
			self.playerGauge.RefreshGauge()

	def RefreshStamina(self):
		self.interface.RefreshStamina()

	def RefreshSkill(self):
		self.CheckGameButton()
		if self.interface:
			self.interface.RefreshSkill()

	def RefreshQuest(self):
		self.interface.RefreshQuest()

	def RefreshMessenger(self):
		self.interface.RefreshMessenger()

	def RefreshGuildInfoPage(self):
		self.interface.RefreshGuildInfoPage()

	def RefreshGuildBoardPage(self):
		self.interface.RefreshGuildBoardPage()

	def RefreshGuildMemberPage(self):
		self.interface.RefreshGuildMemberPage()

	def RefreshGuildMemberPageGradeComboBox(self):
		self.interface.RefreshGuildMemberPageGradeComboBox()

	def RefreshGuildSkillPage(self):
		self.interface.RefreshGuildSkillPage()

	def RefreshGuildGradePage(self):
		self.interface.RefreshGuildGradePage()

	def OnBlockMode(self, mode):
		self.interface.OnBlockMode(mode)

	def OpenQuestWindow(self, skin, idx):
		self.interface.OpenQuestWindow(skin, idx)

	def AskGuildName(self):

		guildNameBoard = uiCommon.InputDialog()
		guildNameBoard.SetTitle(localeInfo.GUILD_NAME)
		guildNameBoard.SetAcceptEvent(ui.__mem_func__(self.ConfirmGuildName))
		guildNameBoard.SetCancelEvent(ui.__mem_func__(self.CancelGuildName))
		guildNameBoard.Open()

		self.guildNameBoard = guildNameBoard

	def ConfirmGuildName(self):
		guildName = self.guildNameBoard.GetText()
		if not guildName:
			return

		if net.IsInsultIn(guildName):
			self.PopupMessage(localeInfo.GUILD_CREATE_ERROR_INSULT_NAME)
			return

		net.SendAnswerMakeGuildPacket(guildName)
		self.guildNameBoard.Close()
		self.guildNameBoard = None
		return True

	def CancelGuildName(self):
		self.guildNameBoard.Close()
		self.guildNameBoard = None
		return True

	## Refine
	def PopupMessage(self, msg):
		self.stream.popupWindow.Close()
		self.stream.popupWindow.Open(msg, 0, localeInfo.UI_OK)

	def OpenRefineDialog(self, targetItemPos, nextGradeItemVnum, cost, prob, type=0):
		self.interface.OpenRefineDialog(targetItemPos, nextGradeItemVnum, cost, prob, type)

	def AppendMaterialToRefineDialog(self, vnum, count):
		self.interface.AppendMaterialToRefineDialog(vnum, count)

	def RunUseSkillEvent(self, slotIndex, coolTime):
		self.interface.OnUseSkill(slotIndex, coolTime)

	def ClearAffects(self):
		self.affectShower.ClearAffects()

	def SetAffect(self, affect):
		self.affectShower.SetAffect(affect)

	def ResetAffect(self, affect):
		self.affectShower.ResetAffect(affect)

	# UNKNOWN_UPDATE
	def BINARY_NEW_AddAffect(self, type, pointIdx, value, duration):
		self.affectShower.BINARY_NEW_AddAffect(type, pointIdx, value, duration)
		if chr.NEW_AFFECT_DRAGON_SOUL_DECK1 == type or chr.NEW_AFFECT_DRAGON_SOUL_DECK2 == type:
			self.interface.DragonSoulActivate(type - chr.NEW_AFFECT_DRAGON_SOUL_DECK1)
		elif chr.NEW_AFFECT_DRAGON_SOUL_QUALIFIED == type:
			self.BINARY_DragonSoulGiveQuilification()

	def BINARY_NEW_RemoveAffect(self, type, pointIdx):
		self.affectShower.BINARY_NEW_RemoveAffect(type, pointIdx)
		if chr.NEW_AFFECT_DRAGON_SOUL_DECK1 == type or chr.NEW_AFFECT_DRAGON_SOUL_DECK2 == type:
			self.interface.DragonSoulDeactivate()
	# END_OF_UNKNOWN_UPDATE

	def BINARY_NEW_CurrentChannel(self, channelID):
		# Karakter Gecisi: diger hesaba giris bulunulan kanaldan yapilir
		if uicharswitch:
			uicharswitch.GetState().OnChannel(channelID)
		if self.interface and self.interface.wndMiniMap:
			self.interface.wndMiniMap.UpdateCurrentChannel(channelID)
		if self.interface.wndMoveChannel:
			self.interface.wndMoveChannel.ingameChannel = int(channelID)

	def ActivateSkillSlot(self, slotIndex):
		if self.interface:
			self.interface.OnActivateSkill(slotIndex)

	def DeactivateSkillSlot(self, slotIndex):
		if self.interface:
			self.interface.OnDeactivateSkill(slotIndex)

	def RefreshEquipment(self):
		if self.interface:
			self.interface.RefreshInventory()

	def RefreshInventory(self):
		if self.interface:
			self.interface.RefreshInventory()

	def RefreshCharacter(self):
		if self.interface:
			self.interface.RefreshCharacter()

	def OnGameOver(self):
		self.CloseTargetBoard()
		self.OpenRestartDialog()

	def OpenRestartDialog(self):
		self.interface.OpenRestartDialog()

	def ChangeCurrentSkill(self, skillSlotNumber):
		self.interface.OnChangeCurrentSkill(skillSlotNumber)

	## TargetBoard
	def SetPCTargetBoard(self, vid, name):
		self.targetBoard.Open(vid, name)

		if app.IsPressed(app.DIK_LCONTROL):

			if not player.IsSameEmpire(vid):
				return

			if player.IsMainCharacterIndex(vid):
				return
			elif chr.INSTANCE_TYPE_BUILDING == chr.GetInstanceType(vid):
				return

			self.interface.OpenWhisperDialog(name)


	def RefreshTargetBoardByVID(self, vid):
		self.targetBoard.RefreshByVID(vid)

	def RefreshTargetBoardByName(self, name):
		self.targetBoard.RefreshByName(name)

	def __RefreshTargetBoard(self):
		self.targetBoard.Refresh()

	def SetHPTargetBoard(self, vid, hpPercentage):
		if vid != self.targetBoard.GetTargetVID():
			self.targetBoard.ResetTargetBoard()
			self.targetBoard.SetEnemyVID(vid)

		self.targetBoard.SetHP(hpPercentage)
		self.targetBoard.Show()

	def CloseTargetBoardIfDifferent(self, vid):
		if vid != self.targetBoard.GetTargetVID():
			self.targetBoard.Close()

	def CloseTargetBoard(self):
		self.targetBoard.Close()

	## View Equipment
	def OpenEquipmentDialog(self, vid):
		self.interface.OpenEquipmentDialog(vid)

	def SetEquipmentDialogItem(self, vid, slotIndex, vnum, count):
		self.interface.SetEquipmentDialogItem(vid, slotIndex, vnum, count)

	def SetEquipmentDialogSocket(self, vid, slotIndex, socketIndex, value):
		self.interface.SetEquipmentDialogSocket(vid, slotIndex, socketIndex, value)

	def SetEquipmentDialogAttr(self, vid, slotIndex, attrIndex, type, value):
		self.interface.SetEquipmentDialogAttr(vid, slotIndex, attrIndex, type, value)

	# SHOW_LOCAL_MAP_NAME
	def ShowMapName(self, mapName, x, y):

		if self.mapNameShower:
			self.mapNameShower.ShowMapName(mapName, x, y)

		if self.interface:
			self.interface.SetMapName(mapName)
	# END_OF_SHOW_LOCAL_MAP_NAME

	def BINARY_OpenAtlasWindow(self):
		self.interface.BINARY_OpenAtlasWindow()

	## Chat
	if app.__BL_MULTI_LANGUAGE_PREMIUM__:
		def OnRecvWhisper(self, mode, name, line, empire, country):
			if mode == chat.WHISPER_TYPE_GM:
				self.interface.RegisterGameMasterName(name)
			chat.AppendWhisper(mode, name, line, empire, country)
			self.interface.RecvWhisper(name)
	else:
		def OnRecvWhisper(self, mode, name, line):
			if mode == chat.WHISPER_TYPE_GM:
				self.interface.RegisterGameMasterName(name)
			chat.AppendWhisper(mode, name, line)
			self.interface.RecvWhisper(name)

	def OnRecvWhisperSystemMessage(self, mode, name, line):
		if self.interface and self.interface.ShouldSuppressGmCallWhisperSystemMessage(mode, name, line):
			return
		chat.AppendWhisper(chat.WHISPER_TYPE_SYSTEM, name, line)
		self.interface.RecvWhisper(name)

	def OnRecvWhisperError(self, mode, name, line):
		if self.interface and self.interface.ShouldSuppressGmCallWhisperFeedback(mode, name):
			return
		if localeInfo.WHISPER_ERROR.has_key(mode):
			chat.AppendWhisper(chat.WHISPER_TYPE_SYSTEM, name, localeInfo.WHISPER_ERROR[mode](name))
		else:
			chat.AppendWhisper(chat.WHISPER_TYPE_SYSTEM, name, "Whisper Unknown Error(mode=%d, name=%s)" % (mode, name))
		self.interface.RecvWhisper(name)

	def RecvWhisper(self, name):
		self.interface.RecvWhisper(name)

	def OnPickMoney(self, money):
		chat.AppendChat(chat.CHAT_TYPE_INFO, localeInfo.GAME_PICK_MONEY % localeInfo.MoneyFormat(money)) # @fixme020

	if app.ENABLE_CHEQUE_SYSTEM:
		def OnPickCheque(self, cheque):
			chat.AppendChat(chat.CHAT_TYPE_INFO, localeInfo.GAME_PICK_CHEQUE % (cheque))

	def OnShopError(self, type):
		try:
			self.PopupMessage(localeInfo.SHOP_ERROR_DICT[type])
		except KeyError:
			self.PopupMessage(localeInfo.SHOP_ERROR_UNKNOWN % (type))

	def OnSafeBoxError(self):
		self.PopupMessage(localeInfo.SAFEBOX_ERROR)

	def OnFishingSuccess(self, isFish, fishName):
		chat.AppendChatWithDelay(chat.CHAT_TYPE_INFO, localeInfo.FISHING_SUCCESS(isFish, fishName), 2000)

	# ADD_FISHING_MESSAGE
	def OnFishingNotifyUnknown(self):
		chat.AppendChat(chat.CHAT_TYPE_INFO, localeInfo.FISHING_UNKNOWN)

	def OnFishingWrongPlace(self):
		chat.AppendChat(chat.CHAT_TYPE_INFO, localeInfo.FISHING_WRONG_PLACE)
	# END_OF_ADD_FISHING_MESSAGE

	def OnFishingNotify(self, isFish, fishName):
		chat.AppendChat(chat.CHAT_TYPE_INFO, localeInfo.FISHING_NOTIFY(isFish, fishName))

	def OnFishingFailure(self):
		chat.AppendChatWithDelay(chat.CHAT_TYPE_INFO, localeInfo.FISHING_FAILURE, 2000)

	def OnCannotPickItem(self):
		chat.AppendChat(chat.CHAT_TYPE_INFO, localeInfo.GAME_CANNOT_PICK_ITEM)

	# MINING
	def OnCannotMining(self):
		chat.AppendChat(chat.CHAT_TYPE_INFO, localeInfo.GAME_CANNOT_MINING)
	# END_OF_MINING

	def OnCannotUseSkill(self, vid, type):
		if localeInfo.USE_SKILL_ERROR_TAIL_DICT.has_key(type):
			if constInfo.ENABLE_CENTER_SKILL_ERROR_NOTIFY and self.interface:
				self.interface.ShowCenterNotify(localeInfo.USE_SKILL_ERROR_TAIL_DICT[type])
			else:
				textTail.RegisterInfoTail(vid, localeInfo.USE_SKILL_ERROR_TAIL_DICT[type])

		if localeInfo.USE_SKILL_ERROR_CHAT_DICT.has_key(type):
			chat.AppendChat(chat.CHAT_TYPE_INFO, localeInfo.USE_SKILL_ERROR_CHAT_DICT[type])

	def	OnCannotShotError(self, vid, type):
		msg = localeInfo.SHOT_ERROR_TAIL_DICT.get(type, localeInfo.SHOT_ERROR_UNKNOWN % (type))
		if constInfo.ENABLE_CENTER_SKILL_ERROR_NOTIFY and self.interface:
			self.interface.ShowCenterNotify(msg)
		else:
			textTail.RegisterInfoTail(vid, msg)

	## PointReset
	def StartPointReset(self):
		self.interface.OpenPointResetDialog()

	## Shop
	if app.ENABLE_OFFLINE_SHOP:
		def StartShop(self, vid, isMyShop = 0):
			self.interface.OpenShopDialog(vid, isMyShop)
	else:
		def StartShop(self, vid):
			self.interface.OpenShopDialog(vid)

	def EndShop(self):
		self.interface.CloseShopDialog()

	def RefreshShop(self):
		self.interface.RefreshShopDialog()

	if app.ENABLE_OFFLINE_SHOP:
		# GIFT command
		def Gift_Show(self):
			self.interface.ShowGift()

		def gift_clear(self):
			constInfo.gift_items={}
			self.interface.ClearGift()

		def gift_item(self, id, vnum, count, pos, szSockets, szAttrs):
			sockets=[]
			for key in szSockets.split("|"):
				sockets.append(int(key))

			attrs=[]
			for key in szAttrs.split("|"):
				a=key.split(",")
				attrs.append([int(a[0]),int(a[1])])

			constInfo.gift_items[int(pos)] = { "id" : int(id), "vnum" : int(vnum), "count" : int(count), "pos" : int(pos), "sockets" : sockets, "attrs" : attrs }

		def gift_load(self):
			self.interface.wndGiftBox.Refresh()

		def gift_show(self, pages):
			self.interface.wndGiftBox.pageNum=int(pages)
			self.interface.OpenGift()

		def offline_shop_edit_start(self):
			self.interface.OfflineShopEditStart()

		def offline_shop_edit_start_remote(self):
			self.interface.OfflineShopEditStartRemote()

		def offline_shop_too_far(self):
			self.interface.OfflineShopTooFar()

		def offline_shop_warp_countdown(self, sec):
			# "Pazarima Isinlan": server geri sayimi basladi -> popup ac
			try:
				sec = int(sec)
			except ValueError:
				sec = 5
			self.interface.OfflineShopWarpCountdown(sec)

		def offline_shop_warp_cancel(self):
			self.interface.OfflineShopWarpCancel()

	def SetShopSellingPrice(self, Price):
		pass

	## Exchange
	def StartExchange(self):
		self.interface.StartExchange()

	def EndExchange(self):
		self.interface.EndExchange()

	def RefreshExchange(self):
		self.interface.RefreshExchange()

	## Party
	def RecvPartyInviteQuestion(self, leaderVID, leaderName):
		partyInviteQuestionDialog = uiCommon.QuestionDialog()
		partyInviteQuestionDialog.SetText(leaderName + localeInfo.PARTY_DO_YOU_JOIN)
		partyInviteQuestionDialog.SetAcceptEvent(lambda arg=True: self.AnswerPartyInvite(arg))
		partyInviteQuestionDialog.SetCancelEvent(lambda arg=False: self.AnswerPartyInvite(arg))
		partyInviteQuestionDialog.Open()
		partyInviteQuestionDialog.partyLeaderVID = leaderVID
		self.partyInviteQuestionDialog = partyInviteQuestionDialog

	def AnswerPartyInvite(self, answer):

		if not self.partyInviteQuestionDialog:
			return

		partyLeaderVID = self.partyInviteQuestionDialog.partyLeaderVID

		distance = player.GetCharacterDistance(partyLeaderVID)
		if distance < 0.0 or distance > 5000:
			answer = False

		net.SendPartyInviteAnswerPacket(partyLeaderVID, answer)

		self.partyInviteQuestionDialog.Close()
		self.partyInviteQuestionDialog = None

	def AddPartyMember(self, pid, name):
		self.interface.AddPartyMember(pid, name)

	def UpdatePartyMemberInfo(self, pid):
		self.interface.UpdatePartyMemberInfo(pid)

	def RemovePartyMember(self, pid):
		self.interface.RemovePartyMember(pid)
		self.__RefreshTargetBoard()

	def LinkPartyMember(self, pid, vid):
		self.interface.LinkPartyMember(pid, vid)

	def UnlinkPartyMember(self, pid):
		self.interface.UnlinkPartyMember(pid)

	def UnlinkAllPartyMember(self):
		self.interface.UnlinkAllPartyMember()

	def ExitParty(self):
		self.interface.ExitParty()
		self.RefreshTargetBoardByVID(self.targetBoard.GetTargetVID())

	def ChangePartyParameter(self, distributionMode):
		self.interface.ChangePartyParameter(distributionMode)

	## Messenger
	def OnMessengerAddFriendQuestion(self, name):
		messengerAddFriendQuestion = uiCommon.QuestionDialog2()
		messengerAddFriendQuestion.SetText1(localeInfo.MESSENGER_DO_YOU_ACCEPT_ADD_FRIEND_1 % (name))
		messengerAddFriendQuestion.SetText2(localeInfo.MESSENGER_DO_YOU_ACCEPT_ADD_FRIEND_2)
		messengerAddFriendQuestion.SetAcceptEvent(ui.__mem_func__(self.OnAcceptAddFriend))
		messengerAddFriendQuestion.SetCancelEvent(ui.__mem_func__(self.OnDenyAddFriend))
		messengerAddFriendQuestion.Open()
		messengerAddFriendQuestion.name = name
		self.messengerAddFriendQuestion = messengerAddFriendQuestion

	def OnAcceptAddFriend(self):
		name = self.messengerAddFriendQuestion.name
		net.SendChatPacket("/messenger_auth y " + name)
		self.OnCloseAddFriendQuestionDialog()
		return True

	def OnDenyAddFriend(self):
		name = self.messengerAddFriendQuestion.name
		net.SendChatPacket("/messenger_auth n " + name)
		self.OnCloseAddFriendQuestionDialog()
		return True

	def OnCloseAddFriendQuestionDialog(self):
		self.messengerAddFriendQuestion.Close()
		self.messengerAddFriendQuestion = None
		return True

	## SafeBox
	def OpenSafeboxWindow(self, size):
		self.interface.OpenSafeboxWindow(size)

	def RefreshSafebox(self):
		self.interface.RefreshSafebox()

	def RefreshSafeboxMoney(self):
		self.interface.RefreshSafeboxMoney()

	## Safe Trade - C++ RecvSafeTradePacket callbacks
	def OpenSafeTradeWindow(self, tradeID):
		self.interface.OpenSafeTradeWindow(tradeID)

	def RefreshSafeTrade(self):
		self.interface.RefreshSafeTrade()

	def SafeTradeStatus(self, status):
		self.interface.SafeTradeStatus(status)

	def CloseSafeTradeWindow(self):
		self.interface.CloseSafeTradeWindow()

	# IKASHOP global arama callback'leri (PythonNetworkStreamIkaShopSearch.cpp cagirir)
	def OnIkaShopSearchResult(self, count):
		self.interface.OnIkaShopSearchResult(count)

	def OnIkaShopResultDelete(self, itemDBID):
		self.interface.OnIkaShopResultDelete(itemDBID)

	def OnIkaShopPopup(self, localeKey):
		self.interface.OnIkaShopPopup(localeKey)

	def OpenSafeTradeListWindow(self, outgoing):
		self.interface.OpenSafeTradeListWindow(outgoing)

	def SafeTradeText(self, code):
		self.interface.SafeTradeText(code)

	# ITEM_MALL
	def OpenMallWindow(self, size):
		self.interface.OpenMallWindow(size)

	def RefreshMall(self):
		self.interface.RefreshMall()
	# END_OF_ITEM_MALL

	## Guild
	def RecvGuildInviteQuestion(self, guildID, guildName):
		guildInviteQuestionDialog = uiCommon.QuestionDialog()
		guildInviteQuestionDialog.SetText(guildName + localeInfo.GUILD_DO_YOU_JOIN)
		guildInviteQuestionDialog.SetAcceptEvent(lambda arg=True: self.AnswerGuildInvite(arg))
		guildInviteQuestionDialog.SetCancelEvent(lambda arg=False: self.AnswerGuildInvite(arg))
		guildInviteQuestionDialog.Open()
		guildInviteQuestionDialog.guildID = guildID
		self.guildInviteQuestionDialog = guildInviteQuestionDialog

	def AnswerGuildInvite(self, answer):

		if not self.guildInviteQuestionDialog:
			return

		guildLeaderVID = self.guildInviteQuestionDialog.guildID
		net.SendGuildInviteAnswerPacket(guildLeaderVID, answer)

		self.guildInviteQuestionDialog.Close()
		self.guildInviteQuestionDialog = None


	def DeleteGuild(self):
		self.interface.DeleteGuild()

	## Clock
	def ShowClock(self, second):
		self.interface.ShowClock(second)

	def HideClock(self):
		self.interface.HideClock()

	## Emotion
	def BINARY_ActEmotion(self, emotionIndex):
		if self.interface.wndCharacter:
			self.interface.wndCharacter.ActEmotion(emotionIndex)

	###############################################################################################
	###############################################################################################
	## Keyboard Functions

	def CheckFocus(self):
		if False == self.IsFocus():
			if True == self.interface.IsOpenChat():
				self.interface.ToggleChat()

			self.SetFocus()

	def SaveScreen(self):
		print("save screen")

		# SCREENSHOT_CWDSAVE
		if SCREENSHOT_CWDSAVE:
			if not os.path.exists(os.getcwd()+os.sep+"screenshot"):
				os.mkdir(os.getcwd()+os.sep+"screenshot")

			(succeeded, name) = grp.SaveScreenShotToPath(os.getcwd()+os.sep+"screenshot"+os.sep)
		elif SCREENSHOT_DIR:
			(succeeded, name) = grp.SaveScreenShot(SCREENSHOT_DIR)
		else:
			(succeeded, name) = grp.SaveScreenShot()
		# END_OF_SCREENSHOT_CWDSAVE

		if succeeded:
			chat.AppendChat(chat.CHAT_TYPE_INFO, "%s %s %s" % (name, localeInfo.SCREENSHOT_SAVE1, localeInfo.SCREENSHOT_SAVE2))
		else:
			chat.AppendChat(chat.CHAT_TYPE_INFO, localeInfo.SCREENSHOT_SAVE_FAILURE)

	def ShowConsole(self):
		if debugInfo.IsDebugMode() or True == self.consoleEnable:
			player.EndKeyWalkingImmediately()
			self.console.OpenWindow()

	def ShowName(self):
		self.ShowNameFlag = True
		self.playerGauge.EnableShowAlways()
		player.SetQuickPage(self.quickSlotPageIndex+1)

	# ADD_ALWAYS_SHOW_NAME
	def __IsShowName(self):

		if systemSetting.IsAlwaysShowName():
			return True

		if self.ShowNameFlag:
			return True

		return False
	# END_OF_ADD_ALWAYS_SHOW_NAME

	def HideName(self):
		self.ShowNameFlag = False
		self.playerGauge.DisableShowAlways()
		player.SetQuickPage(self.quickSlotPageIndex)

	def ShowMouseImage(self):
		self.interface.ShowMouseImage()

	def HideMouseImage(self):
		self.interface.HideMouseImage()

	def StartAttack(self):
		player.SetAttackKeyState(True)

	def EndAttack(self):
		player.SetAttackKeyState(False)

	def MoveUp(self):
		player.SetSingleDIKKeyState(app.DIK_UP, True)

	def MoveDown(self):
		player.SetSingleDIKKeyState(app.DIK_DOWN, True)

	def MoveLeft(self):
		player.SetSingleDIKKeyState(app.DIK_LEFT, True)

	def MoveRight(self):
		player.SetSingleDIKKeyState(app.DIK_RIGHT, True)

	def StopUp(self):
		player.SetSingleDIKKeyState(app.DIK_UP, False)

	def StopDown(self):
		player.SetSingleDIKKeyState(app.DIK_DOWN, False)

	def StopLeft(self):
		player.SetSingleDIKKeyState(app.DIK_LEFT, False)

	def StopRight(self):
		player.SetSingleDIKKeyState(app.DIK_RIGHT, False)

	def PickUpItem(self):
		if app.ENABLE_OFFLINE_SHOP and constInfo.OFFLINE_SHOP_EDITING:
			chat.AppendChat(chat.CHAT_TYPE_INFO, "Pazar duzenlerken yerden esya alamazsiniz.")
			return
		player.PickCloseItem()

	###############################################################################################
	###############################################################################################
	## Event Handler

	def OnKeyDown(self, key):
		if self.interface and self.interface.wndWeb and self.interface.wndWeb.IsShow():
			return

		if key == app.DIK_ESC:
			self.RequestDropItem(False)
			constInfo.SET_ITEM_QUESTION_DIALOG_STATUS(0)

		if self.onPressKeyDict:
			try:
				self.onPressKeyDict[key]()
			except KeyError:
				pass
			except:
				raise

		return True

	def OnKeyUp(self, key):
		if self.onClickKeyDict:
			try:
				self.onClickKeyDict[key]()
			except KeyError:
				pass
			except:
				raise

		return True

	def OnMouseLeftButtonDown(self):
		if self.interface.BUILD_OnMouseLeftButtonDown():
			return

		if mouseModule.mouseController.isAttached():
			self.CheckFocus()
		else:
			hyperlink = ui.GetHyperlink()
			if app.__BL_MULTI_LANGUAGE_PREMIUM__:
				country = chat.GetCountry()
				empire = chat.GetEmpire()
				if hyperlink or country or empire:
					return
				else:
					self.CheckFocus()
					player.SetMouseState(player.MBT_LEFT, player.MBS_PRESS);
			else:
				if hyperlink:
					return
				else:
					self.CheckFocus()
					player.SetMouseState(player.MBT_LEFT, player.MBS_PRESS);

		return True

	def OnMouseLeftButtonUp(self):
		if self.interface.BUILD_OnMouseLeftButtonUp():
			return

		if mouseModule.mouseController.isAttached():

			attachedType = mouseModule.mouseController.GetAttachedType()
			attachedItemIndex = mouseModule.mouseController.GetAttachedItemIndex()
			attachedItemSlotPos = mouseModule.mouseController.GetAttachedSlotNumber()
			attachedItemCount = mouseModule.mouseController.GetAttachedItemCount()
			attachedChequeCount = mouseModule.mouseController.GetAttachedChequeCount() if app.ENABLE_CHEQUE_SYSTEM else 0

			## QuickSlot
			if player.SLOT_TYPE_QUICK_SLOT == attachedType:
				player.RequestDeleteGlobalQuickSlot(attachedItemSlotPos)

			## Inventory
			elif player.SLOT_TYPE_INVENTORY == attachedType:
				if player.ITEM_MONEY == attachedItemIndex:
					self.__PutMoney(attachedType, attachedItemCount, self.PickingCharacterIndex, attachedChequeCount)
				else:
					self.__PutItem(attachedType, attachedItemIndex, attachedItemSlotPos, attachedItemCount, self.PickingCharacterIndex)

			## DragonSoul
			elif player.SLOT_TYPE_DRAGON_SOUL_INVENTORY == attachedType:
				self.__PutItem(attachedType, attachedItemIndex, attachedItemSlotPos, attachedItemCount, self.PickingCharacterIndex)

			mouseModule.mouseController.DeattachObject()

		else:
			hyperlink = ui.GetHyperlink()
			if app.__BL_MULTI_LANGUAGE_PREMIUM__:
				country = chat.GetCountry()
				empire = chat.GetEmpire()
				if hyperlink:
					if app.IsPressed(app.DIK_LALT):
						link = chat.GetLinkFromHyperlink(hyperlink)
						ime.PasteString(link)
					else:
						self.interface.MakeHyperlinkTooltip(hyperlink)
					return
				elif country:
					self.interface.MakeCountryTooltip(country)
				elif empire:
					self.interface.MakeEmpireTooltip(empire)
				else:
					player.SetMouseState(player.MBT_LEFT, player.MBS_CLICK)
			else:
				if hyperlink:
					if app.IsPressed(app.DIK_LALT):
						link = chat.GetLinkFromHyperlink(hyperlink)
						ime.PasteString(link)
					else:
						self.interface.MakeHyperlinkTooltip(hyperlink)
					return
				else:
					player.SetMouseState(player.MBT_LEFT, player.MBS_CLICK)

		#player.EndMouseWalking()
		return True

	def __PutItem(self, attachedType, attachedItemIndex, attachedItemSlotPos, attachedItemCount, dstChrID):
		if app.ENABLE_OFFLINE_SHOP and constInfo.OFFLINE_SHOP_EDITING:
			chat.AppendChat(chat.CHAT_TYPE_INFO, "Pazar duzenlerken esya verme/atma yapamazsiniz.")
			return
		if player.SLOT_TYPE_INVENTORY == attachedType or player.SLOT_TYPE_DRAGON_SOUL_INVENTORY == attachedType:
			attachedInvenType = player.SlotTypeToInvenType(attachedType)
			if True == chr.HasInstance(self.PickingCharacterIndex) and player.GetMainCharacterIndex() != dstChrID:
				if player.IsEquipmentSlot(attachedItemSlotPos) and player.SLOT_TYPE_DRAGON_SOUL_INVENTORY != attachedType:
					self.stream.popupWindow.Close()
					self.stream.popupWindow.Open(localeInfo.EXCHANGE_FAILURE_EQUIP_ITEM, 0, localeInfo.UI_OK)
				else:
					if chr.IsNPC(dstChrID):
						if app.ENABLE_REFINE_RENEWAL:
							constInfo.AUTO_REFINE_TYPE = 2
							constInfo.AUTO_REFINE_DATA["NPC"][0] = dstChrID
							constInfo.AUTO_REFINE_DATA["NPC"][1] = attachedInvenType
							constInfo.AUTO_REFINE_DATA["NPC"][2] = attachedItemSlotPos
							constInfo.AUTO_REFINE_DATA["NPC"][3] = attachedItemCount
						net.SendGiveItemPacket(dstChrID, attachedInvenType, attachedItemSlotPos, attachedItemCount)
					else:
						net.SendExchangeStartPacket(dstChrID)
						# Ilk item'i oyuncuya surukleyerek ticaret baslatildiginda kaynak slotu kaydet
						if constInfo.ENABLE_EXCHANGE_ITEM_HIGHLIGHT and player.SLOT_TYPE_INVENTORY == attachedType and not exchange.isTrading():
							constInfo.EXCHANGE_RECORD_ADD_SLOT(0, attachedItemSlotPos)
						net.SendExchangeItemAddPacket(attachedInvenType, attachedItemSlotPos, 0)
			else:
				self.__DropItem(attachedType, attachedItemIndex, attachedItemSlotPos, attachedItemCount)

	def __PutMoney(self, attachedType, attachedMoney, dstChrID, attachedChequeCount=0):
		if True == chr.HasInstance(dstChrID) and player.GetMainCharacterIndex() != dstChrID:
			net.SendExchangeStartPacket(dstChrID)
			net.SendExchangeElkAddPacket(attachedMoney)
			if app.ENABLE_CHEQUE_SYSTEM and attachedChequeCount:
				net.SendExchangeChequeAddPacket(attachedChequeCount)
		else:
			if app.ENABLE_CHEQUE_SYSTEM and attachedChequeCount > 0 and not attachedMoney:
				self.__DropCheque(attachedType, attachedChequeCount)
				return
			self.__DropMoney(attachedType, attachedMoney)

	def __DropMoney(self, attachedType, attachedMoney):
		if uiPrivateShopBuilder.IsBuildingPrivateShop():
			chat.AppendChat(chat.CHAT_TYPE_INFO, localeInfo.DROP_ITEM_FAILURE_PRIVATE_SHOP)
			return
		# END_OF_PRIVATESHOP_DISABLE_ITEM_DROP

		if attachedMoney>=1000:
			self.stream.popupWindow.Close()
			self.stream.popupWindow.Open(localeInfo.DROP_MONEY_FAILURE_1000_OVER, 0, localeInfo.UI_OK)
			return

		itemDropQuestionDialog = uiCommon.QuestionDialog()
		itemDropQuestionDialog.SetText(localeInfo.DO_YOU_DROP_MONEY % (attachedMoney))
		itemDropQuestionDialog.SetAcceptEvent(lambda arg=True: self.RequestDropItem(arg))
		itemDropQuestionDialog.SetCancelEvent(lambda arg=False: self.RequestDropItem(arg))
		itemDropQuestionDialog.Open()
		itemDropQuestionDialog.dropType = attachedType
		itemDropQuestionDialog.dropCount = attachedMoney
		itemDropQuestionDialog.dropNumber = player.ITEM_MONEY
		self.itemDropQuestionDialog = itemDropQuestionDialog

	if app.ENABLE_CHEQUE_SYSTEM:
		def __DropCheque(self, attachedType, attachedMoney):
			# PRIVATESHOP_DISABLE_ITEM_DROP
			if uiPrivateShopBuilder.IsBuildingPrivateShop():
				chat.AppendChat(chat.CHAT_TYPE_INFO, localeInfo.DROP_ITEM_FAILURE_PRIVATE_SHOP)
				return
			# END_OF_PRIVATESHOP_DISABLE_ITEM_DROP

			if attachedMoney>=1000:
				self.stream.popupWindow.Close()
				self.stream.popupWindow.Open(localeInfo.DROP_CHEQUE_FAILURE_1000_OVER, 0, localeInfo.UI_OK)
				return

			itemDropQuestionDialog = uiCommon.QuestionDialog()
			itemDropQuestionDialog.SetText(localeInfo.DO_YOU_DROP_CHEQUE % (attachedMoney))
			itemDropQuestionDialog.SetAcceptEvent(lambda arg=True: self.RequestDropItem(arg))
			itemDropQuestionDialog.SetCancelEvent(lambda arg=False: self.RequestDropItem(arg))
			itemDropQuestionDialog.Open()
			itemDropQuestionDialog.dropType = attachedType
			itemDropQuestionDialog.dropCount = attachedMoney
			itemDropQuestionDialog.dropNumber = player.ITEM_CHEQUE
			self.itemDropQuestionDialog = itemDropQuestionDialog


	def __DropItem(self, attachedType, attachedItemIndex, attachedItemSlotPos, attachedItemCount):
		if uiPrivateShopBuilder.IsBuildingPrivateShop():
			chat.AppendChat(chat.CHAT_TYPE_INFO, localeInfo.DROP_ITEM_FAILURE_PRIVATE_SHOP)
			return
		# END_OF_PRIVATESHOP_DISABLE_ITEM_DROP

		if player.SLOT_TYPE_INVENTORY == attachedType and player.IsEquipmentSlot(attachedItemSlotPos):
			self.stream.popupWindow.Close()
			self.stream.popupWindow.Open(localeInfo.DROP_ITEM_FAILURE_EQUIP_ITEM, 0, localeInfo.UI_OK)

		else:
			if player.SLOT_TYPE_INVENTORY == attachedType:
				dropItemIndex = player.GetItemIndex(attachedItemSlotPos)

				item.SelectItem(dropItemIndex)
				dropItemName = item.GetItemName()

				## Question Text
				questionText = localeInfo.HOW_MANY_ITEM_DO_YOU_DROP(dropItemName, attachedItemCount)

				## Dialog
				itemDropQuestionDialog = uiCommon.QuestionDialog()
				itemDropQuestionDialog.SetText(questionText)
				itemDropQuestionDialog.SetAcceptEvent(lambda arg=True: self.RequestDropItem(arg))
				itemDropQuestionDialog.SetCancelEvent(lambda arg=False: self.RequestDropItem(arg))
				itemDropQuestionDialog.Open()
				itemDropQuestionDialog.dropType = attachedType
				itemDropQuestionDialog.dropNumber = attachedItemSlotPos
				itemDropQuestionDialog.dropCount = attachedItemCount
				self.itemDropQuestionDialog = itemDropQuestionDialog

				constInfo.SET_ITEM_QUESTION_DIALOG_STATUS(1)
			elif player.SLOT_TYPE_DRAGON_SOUL_INVENTORY == attachedType:
				dropItemIndex = player.GetItemIndex(player.DRAGON_SOUL_INVENTORY, attachedItemSlotPos)

				item.SelectItem(dropItemIndex)
				dropItemName = item.GetItemName()

				## Question Text
				questionText = localeInfo.HOW_MANY_ITEM_DO_YOU_DROP(dropItemName, attachedItemCount)

				## Dialog
				itemDropQuestionDialog = uiCommon.QuestionDialog()
				itemDropQuestionDialog.SetText(questionText)
				itemDropQuestionDialog.SetAcceptEvent(lambda arg=True: self.RequestDropItem(arg))
				itemDropQuestionDialog.SetCancelEvent(lambda arg=False: self.RequestDropItem(arg))
				itemDropQuestionDialog.Open()
				itemDropQuestionDialog.dropType = attachedType
				itemDropQuestionDialog.dropNumber = attachedItemSlotPos
				itemDropQuestionDialog.dropCount = attachedItemCount
				self.itemDropQuestionDialog = itemDropQuestionDialog

				constInfo.SET_ITEM_QUESTION_DIALOG_STATUS(1)

	def RequestDropItem(self, answer):
		if not self.itemDropQuestionDialog:
			return

		if answer:
			dropType = self.itemDropQuestionDialog.dropType
			dropCount = self.itemDropQuestionDialog.dropCount
			dropNumber = self.itemDropQuestionDialog.dropNumber

			if player.SLOT_TYPE_INVENTORY == dropType:
				if app.ENABLE_CHEQUE_SYSTEM:
					if dropNumber == player.ITEM_MONEY:
						net.SendGoldDropPacketNew(dropCount)
						snd.PlaySound("sound/ui/money.wav")
					elif not app.DISABLE_CHEQUE_DROP and dropNumber == player.ITEM_CHEQUE:
						net.SendGoldChequePacketNew(dropCount)
						snd.PlaySound("sound/ui/money.wav")
					else:
						# PRIVATESHOP_DISABLE_ITEM_DROP
						self.__SendDropItemPacket(dropNumber, dropCount)
						# END_OF_PRIVATESHOP_DISABLE_ITEM_DROP
				else:
					if dropNumber == player.ITEM_MONEY:
						net.SendGoldDropPacketNew(dropCount)
						snd.PlaySound("sound/ui/money.wav")
					else:
						# PRIVATESHOP_DISABLE_ITEM_DROP
						self.__SendDropItemPacket(dropNumber, dropCount)
						# END_OF_PRIVATESHOP_DISABLE_ITEM_DROP
			elif player.SLOT_TYPE_DRAGON_SOUL_INVENTORY == dropType:
					# PRIVATESHOP_DISABLE_ITEM_DROP
					self.__SendDropItemPacket(dropNumber, dropCount, player.DRAGON_SOUL_INVENTORY)
					# END_OF_PRIVATESHOP_DISABLE_ITEM_DROP

		self.itemDropQuestionDialog.Close()
		self.itemDropQuestionDialog = None

		constInfo.SET_ITEM_QUESTION_DIALOG_STATUS(0)

	# PRIVATESHOP_DISABLE_ITEM_DROP
	def __SendDropItemPacket(self, itemVNum, itemCount, itemInvenType = player.INVENTORY):
		if uiPrivateShopBuilder.IsBuildingPrivateShop():
			chat.AppendChat(chat.CHAT_TYPE_INFO, localeInfo.DROP_ITEM_FAILURE_PRIVATE_SHOP)
			return

		net.SendItemDropPacketNew(itemInvenType, itemVNum, itemCount)
	# END_OF_PRIVATESHOP_DISABLE_ITEM_DROP

	def OnMouseRightButtonDown(self):

		self.CheckFocus()

		if True == mouseModule.mouseController.isAttached():
			mouseModule.mouseController.DeattachObject()

		else:
			player.SetMouseState(player.MBT_RIGHT, player.MBS_PRESS)

		return True

	def OnMouseRightButtonUp(self):
		if True == mouseModule.mouseController.isAttached():
			return True

		if app.ENABLE_CHARACTER_CHEST and self.interface:
			hyperlink = ui.GetHyperlink()
			if hyperlink and self.interface.TryCharacterChestPreviewHyperlink(hyperlink):
				return True
			if self.interface.TryCharacterChestPreviewFromTooltip():
				return True

		player.SetMouseState(player.MBT_RIGHT, player.MBS_CLICK)
		return True

	def OnMouseMiddleButtonDown(self):
		player.SetMouseMiddleButtonState(player.MBS_PRESS)

	def OnMouseMiddleButtonUp(self):
		player.SetMouseMiddleButtonState(player.MBS_CLICK)

	def OnUpdate(self):
		app.UpdateGame()

		if app.ENABLE_SEND_TARGET_INFO and self.targetBoard:
			self.targetBoard.CloseIfTargetLost()

		if self.mapNameShower.IsShow():
			self.mapNameShower.Update()

		if self.isShowDebugInfo:
			self.UpdateDebugInfo()

		if self.enableXMasBoom:
			self.__XMasBoom_Update()

		self.interface.BUILD_OnUpdate()
		if self.interface:
			self.interface.UpdateCenterNotify()

		if app.AUTO_CHAT_ENABLE:
			import uiChat
			uiChat.UpdateAutoChat()

		# Karakter Gecisi: zamanlayicilar + ertelenmis faz degisikligi (paket isleme disinda)
		if uicharswitch:
			uicharswitch.GetState().Tick()

	def UpdateDebugInfo(self):
		#
		(x, y, z) = player.GetMainCharacterPosition()
		nUpdateTime = app.GetUpdateTime()
		nUpdateFPS = app.GetUpdateFPS()
		nRenderFPS = app.GetRenderFPS()
		nFaceCount = app.GetFaceCount()
		fFaceSpeed = app.GetFaceSpeed()
		nST=background.GetRenderShadowTime()
		(fAveRT, nCurRT) =  app.GetRenderTime()
		(iNum, fFogStart, fFogEnd, fFarCilp) = background.GetDistanceSetInfo()
		(iPatch, iSplat, fSplatRatio, sTextureNum) = background.GetRenderedSplatNum()
		if iPatch == 0:
			iPatch = 1

		#(dwRenderedThing, dwRenderedCRC) = background.GetRenderedGraphicThingInstanceNum()

		self.PrintCoord.SetText("Coordinate: %.2f %.2f %.2f ATM: %d" % (x, y, z, app.GetAvailableTextureMemory()/(1024*1024)))
		xMouse, yMouse = wndMgr.GetMousePosition()
		self.PrintMousePos.SetText("MousePosition: %d %d" % (xMouse, yMouse))

		self.FrameRate.SetText("UFPS: %3d UT: %3d FS %.2f" % (nUpdateFPS, nUpdateTime, fFaceSpeed))

		if fAveRT>1.0:
			self.Pitch.SetText("RFPS: %3d RT:%.2f(%3d) FC: %d(%.2f) " % (nRenderFPS, fAveRT, nCurRT, nFaceCount, nFaceCount/fAveRT))

		self.Splat.SetText("PATCH: %d SPLAT: %d BAD(%.2f)" % (iPatch, iSplat, fSplatRatio))
		#self.Pitch.SetText("Pitch: %.2f" % (app.GetCameraPitch())
		#self.TextureNum.SetText("TN : %s" % (sTextureNum))
		#self.ObjectNum.SetText("GTI : %d, CRC : %d" % (dwRenderedThing, dwRenderedCRC))
		self.ViewDistance.SetText("Num : %d, FS : %f, FE : %f, FC : %f" % (iNum, fFogStart, fFogEnd, fFarCilp))

	def OnRender(self):
		app.RenderGame()

		if self.console.Console.collision:
			background.RenderCollision()
			chr.RenderCollision()

		(x, y) = app.GetCursorPosition()

		########################
		# Picking
		########################
		textTail.UpdateAllTextTail()

		if True == wndMgr.IsPickedWindow(self.hWnd):

			self.PickingCharacterIndex = chr.Pick()

			if -1 != self.PickingCharacterIndex:
				textTail.ShowCharacterTextTail(self.PickingCharacterIndex)
			if 0 != self.targetBoard.GetTargetVID():
				textTail.ShowCharacterTextTail(self.targetBoard.GetTargetVID())

			# ADD_ALWAYS_SHOW_NAME
			if not self.__IsShowName():
				self.PickingItemIndex = item.Pick()
				if -1 != self.PickingItemIndex:
					textTail.ShowItemTextTail(self.PickingItemIndex)
			# END_OF_ADD_ALWAYS_SHOW_NAME

		## Show all name in the range

		# ADD_ALWAYS_SHOW_NAME
		if self.__IsShowName():
			textTail.ShowAllTextTail()
			self.PickingItemIndex = textTail.Pick(x, y)
		# END_OF_ADD_ALWAYS_SHOW_NAME

		textTail.UpdateShowingTextTail()
		textTail.ArrangeTextTail()
		if -1 != self.PickingItemIndex:
			textTail.SelectItemName(self.PickingItemIndex)

		grp.PopState()
		grp.SetInterfaceRenderState()

		textTail.Render()
		textTail.HideAllTextTail()

	def OnPressEscapeKey(self):
		if app.TARGET == app.GetCursor():
			app.SetCursor(app.NORMAL)

		elif True == mouseModule.mouseController.isAttached():
			mouseModule.mouseController.DeattachObject()

		else:
			self.interface.OpenSystemDialog()

		return True

	def OnIMEReturn(self):
		if app.IsPressed(app.DIK_LSHIFT):
			self.interface.OpenWhisperDialogWithoutTarget()
		else:
			self.interface.ToggleChat()
		return True

	def OnPressExitKey(self):
		self.interface.ToggleSystemDialog()
		return True

	## BINARY CALLBACK
	######################################################################################

	# EXCHANGE
	if app.ENABLE_INVENTORY_SLOT_MARKING:
		def BINARY_AddItemToExchange(self, inven_type, inven_pos, display_pos):
			if inven_type == player.INVENTORY:
				self.interface.CantTradableItemExchange(display_pos, inven_pos)
	# END_OF_EXCHANGE

	# WEDDING
	def BINARY_LoverInfo(self, name, lovePoint):
		if self.interface.wndMessenger:
			self.interface.wndMessenger.OnAddLover(name, lovePoint)
		if self.affectShower:
			self.affectShower.SetLoverInfo(name, lovePoint)

	def BINARY_UpdateLovePoint(self, lovePoint):
		if self.interface.wndMessenger:
			self.interface.wndMessenger.OnUpdateLovePoint(lovePoint)
		if self.affectShower:
			self.affectShower.OnUpdateLovePoint(lovePoint)
	# END_OF_WEDDING

	# QUEST_CONFIRM
	def BINARY_OnQuestConfirm(self, msg, timeout, pid):
		confirmDialog = uiCommon.QuestionDialogWithTimeLimit()
		confirmDialog.Open(msg, timeout)
		confirmDialog.SetAcceptEvent(lambda answer=True, pid=pid: net.SendQuestConfirmPacket(answer, pid) or self.confirmDialog.Hide())
		confirmDialog.SetCancelEvent(lambda answer=False, pid=pid: net.SendQuestConfirmPacket(answer, pid) or self.confirmDialog.Hide())
		self.confirmDialog = confirmDialog
	# END_OF_QUEST_CONFIRM

	# GIFT command
	def Gift_Show(self):
		self.interface.ShowGift()

	# CUBE
	def BINARY_Cube_Open(self, npcVNUM):
		self.currentCubeNPC = npcVNUM

		self.interface.OpenCubeWindow()


		if npcVNUM not in self.cubeInformation:
			net.SendChatPacket("/cube r_info")
		else:
			cubeInfoList = self.cubeInformation[npcVNUM]

			i = 0
			for cubeInfo in cubeInfoList:
				self.interface.wndCube.AddCubeResultItem(cubeInfo["vnum"], cubeInfo["count"])

				j = 0
				for materialList in cubeInfo["materialList"]:
					for materialInfo in materialList:
						itemVnum, itemCount = materialInfo
						self.interface.wndCube.AddMaterialInfo(i, j, itemVnum, itemCount)
					j = j + 1

				i = i + 1

			self.interface.wndCube.Refresh()

	def BINARY_Cube_Close(self):
		self.interface.CloseCubeWindow()

	def BINARY_Cube_UpdateInfo(self, gold, itemVnum, count):
		self.interface.UpdateCubeInfo(gold, itemVnum, count)

	def BINARY_Cube_Succeed(self, itemVnum, count):
		self.interface.SucceedCubeWork(itemVnum, count)
		pass

	def BINARY_Cube_Failed(self):
		self.interface.FailedCubeWork()
		pass

	def BINARY_CharacterChest(self, op, result, itemCell, targetPid, packedName, entryList):
		import dbg
		import uicharacterchest
		try:
			uicharacterchest.SetCharacterChestBusy(False)
			if result != 0:
				if self.interface:
					self.interface.CloseAllCharacterChestWindows()
				else:
					uicharacterchest.ResetCharacterChestState()
				self.__CharacterChestShowError(result)
				return
			if op == uicharacterchest.CHARACTER_CHEST_OP_LIST:
				self.interface.OpenCharacterChestPack(entryList, itemCell)
			elif op == uicharacterchest.CHARACTER_CHEST_OP_PACK:
				self.interface.CloseCharacterChestPack()
				self.interface.CloseCharacterChestPreview()
				self.__CharacterChestShowInfo("CHARACTER_CHEST_PACK_OK", "Karakter basariyla paketlendi.")
			elif op == uicharacterchest.CHARACTER_CHEST_OP_UNPACK:
				self.interface.CloseCharacterChestUnpack()
				self.interface.CloseCharacterChestPreview()
				self.__CharacterChestShowInfo("CHARACTER_CHEST_UNPACK_OK", "Karakter hesabina aktarildi.")
			elif op == uicharacterchest.CHARACTER_CHEST_OP_PREVIEW:
				pass
			else:
				dbg.TraceError("BINARY_CharacterChest: unknown op=%d" % op)
		except Exception, e:
			dbg.TraceError("BINARY_CharacterChest error: %s" % e)
			import uicharacterchest
			uicharacterchest.ResetCharacterChestState()

	def __CharacterChestShowInfo(self, localeKey, defaultText):
		import chat
		import uicharacterchest
		chat.AppendChat(chat.CHAT_TYPE_INFO, uicharacterchest.GetChestLocale(localeKey, defaultText))

	def BINARY_CharacterChestPreview(self, itemCell, targetPid, packedName, playerData, skillList, itemList, biologistList=None):
		import uicharacterchest
		import dbg
		try:
			self.interface.OpenCharacterChestPreview(int(itemCell), int(targetPid), packedName, playerData, skillList, itemList, biologistList)
		except Exception, e:
			import sys
			import uicharacterchest
			tb = sys.exc_info()[2]
			dbg.TraceError("BINARY_CharacterChestPreview error: %s (%s line %d)" % (
				e, tb.tb_frame.f_code.co_name, tb.tb_lineno))
			if self.interface:
				self.interface.CloseCharacterChestPreview()
			uicharacterchest.ResetCharacterChestState()

	def __CharacterChestShowError(self, result):
		import chat
		import uicharacterchest
		errMap = {
			1 : ("CHARACTER_CHEST_WRONG_PASSWORD", "Karakter silme sifresi hatali."),
			6 : ("CHARACTER_CHEST_NO_SLOT", "Hesabinda bos karakter slotu yok."),
			7 : ("CHARACTER_CHEST_INVALID", "Gecersiz karakter sandigi."),
			11 : ("CHARACTER_CHEST_ALREADY_USED", "Bu sandik zaten kullanilmis."),
		}
		localeKey, defaultText = errMap.get(result, ("CHARACTER_CHEST_FAILED", "Islem basarisiz."))
		chat.AppendChat(chat.CHAT_TYPE_INFO, uicharacterchest.GetChestLocale(localeKey, defaultText))

	# ---- Hediye Gonderme Sistemi (ENABLE_GIFT_SEND_SYSTEM) ----
	def BINARY_GiftList(self, giftList):
		import dbg
		try:
			if self.interface:
				self.interface.GiftSetList(giftList)
		except Exception, e:
			dbg.TraceError("BINARY_GiftList error: %s" % e)

	def BINARY_GiftEp(self, ep):
		import dbg
		try:
			if self.interface:
				self.interface.GiftSetEP(ep)
		except Exception, e:
			dbg.TraceError("BINARY_GiftEp error: %s" % e)

	def BINARY_GiftPoint(self, point):
		import dbg
		try:
			if self.interface:
				self.interface.GiftSetPoint(point)
		except Exception, e:
			dbg.TraceError("BINARY_GiftPoint error: %s" % e)

	def BINARY_GiftFindResult(self, result, name):
		import dbg
		try:
			if self.interface:
				self.interface.GiftFindResult(int(result), name)
		except Exception, e:
			dbg.TraceError("BINARY_GiftFindResult error: %s" % e)

	def BINARY_GiftSendResult(self, result, newEP, giftIndex, count):
		import dbg
		try:
			if self.interface:
				self.interface.GiftSendResult(int(result), int(newEP), int(giftIndex), int(count))
		except Exception, e:
			dbg.TraceError("BINARY_GiftSendResult error: %s" % e)

	def BINARY_GiftRank(self, boardType, rankList, myRank, myPoint):
		import dbg
		try:
			if self.interface:
				self.interface.GiftRankData(int(boardType), rankList, int(myRank), int(myPoint))
		except Exception, e:
			dbg.TraceError("BINARY_GiftRank error: %s" % e)

	def BINARY_GiftNotify(self, anonymous, senderName, giftName, message, point, totalPoint):
		# Pencere acik olmasa bile bildirim chat'te gosterilir.
		import chat
		import dbg
		try:
			import uigiftsend
			if anonymous:
				chat.AppendChat(chat.CHAT_TYPE_INFO, uigiftsend.GL("NOTIFY_ANON") % (giftName, uigiftsend.FormatEP(point)))
			else:
				chat.AppendChat(chat.CHAT_TYPE_INFO, uigiftsend.GL("NOTIFY_RECV") % (senderName, giftName, uigiftsend.FormatEP(point)))
			if message:
				chat.AppendChat(chat.CHAT_TYPE_INFO, uigiftsend.GL("NOTIFY_MSG") % message)
		except Exception, e:
			dbg.TraceError("BINARY_GiftNotify error: %s" % e)

	def BINARY_Cube_ResultList(self, npcVNUM, listText):
		#print listText

		if npcVNUM == 0:
			npcVNUM = self.currentCubeNPC

		self.cubeInformation[npcVNUM] = []

		try:
			for eachInfoText in listText.split("/"):
				eachInfo = eachInfoText.split(",")
				itemVnum	= int(eachInfo[0])
				itemCount	= int(eachInfo[1])

				self.cubeInformation[npcVNUM].append({"vnum": itemVnum, "count": itemCount})
				self.interface.wndCube.AddCubeResultItem(itemVnum, itemCount)

			resultCount = len(self.cubeInformation[npcVNUM])
			requestCount = 7
			modCount = resultCount % requestCount
			splitCount = resultCount / requestCount
			for i in xrange(splitCount):
				#print("/cube r_info %d %d" % (i * requestCount, requestCount))
				net.SendChatPacket("/cube r_info %d %d" % (i * requestCount, requestCount))

			if 0 < modCount:
				#print("/cube r_info %d %d" % (splitCount * requestCount, modCount))
				net.SendChatPacket("/cube r_info %d %d" % (splitCount * requestCount, modCount))

		except RuntimeError as msg:
			dbg.TraceError(msg)
			return 0

		pass

	def BINARY_Cube_MaterialInfo(self, startIndex, listCount, listText):
		# Material Text Format : 125,1|126,2|127,2|123,5&555,5&555,4/120000
		try:
			#print listText

			if 3 > len(listText):
				dbg.TraceError("Wrong Cube Material Infomation")
				return 0



			eachResultList = listText.split("@")

			cubeInfo = self.cubeInformation[self.currentCubeNPC]

			itemIndex = 0
			for eachResultText in eachResultList:
				cubeInfo[startIndex + itemIndex]["materialList"] = [[], [], [], [], []]
				materialList = cubeInfo[startIndex + itemIndex]["materialList"]

				gold = 0
				splitResult = eachResultText.split("/")
				if 1 < len(splitResult):
					gold = int(splitResult[1])

				#print "splitResult : ", splitResult
				eachMaterialList = splitResult[0].split("&")

				i = 0
				for eachMaterialText in eachMaterialList:
					complicatedList = eachMaterialText.split("|")

					if 0 < len(complicatedList):
						for complicatedText in complicatedList:
							(itemVnum, itemCount) = complicatedText.split(",")
							itemVnum = int(itemVnum)
							itemCount = int(itemCount)
							self.interface.wndCube.AddMaterialInfo(itemIndex + startIndex, i, itemVnum, itemCount)

							materialList[i].append((itemVnum, itemCount))

					else:
						itemVnum, itemCount = eachMaterialText.split(",")
						itemVnum = int(itemVnum)
						itemCount = int(itemCount)
						self.interface.wndCube.AddMaterialInfo(itemIndex + startIndex, i, itemVnum, itemCount)

						materialList[i].append((itemVnum, itemCount))

					i = i + 1



				itemIndex = itemIndex + 1

			self.interface.wndCube.Refresh()


		except RuntimeError as msg:
			dbg.TraceError(msg)
			return 0

		pass

	# END_OF_CUBE

	def BINARY_Highlight_Item(self, inven_type, inven_pos):
		# @fixme003 (+if self.interface:)
		if self.interface:
			self.interface.Highligt_Item(inven_type, inven_pos)

	def BINARY_DragonSoulGiveQuilification(self):
		self.interface.DragonSoulGiveQuilification()

	def BINARY_DragonSoulRefineWindow_Open(self):
		self.interface.OpenDragonSoulRefineWindow()

	def BINARY_DragonSoulRefineWindow_RefineFail(self, reason, inven_type, inven_pos):
		self.interface.FailDragonSoulRefine(reason, inven_type, inven_pos)

	def BINARY_DragonSoulRefineWindow_RefineSucceed(self, inven_type, inven_pos):
		self.interface.SucceedDragonSoulRefine(inven_type, inven_pos)

	# END of DRAGON SOUL REFINE WINDOW

	def BINARY_SetBigMessage(self, message):
		self.interface.bigBoard.SetTip(message)

	def BINARY_SetTipMessage(self, message):
		self.interface.tipBoard.SetTip(message)

	def BINARY_AppendNotifyMessage(self, type):
		if not type in localeInfo.NOTIFY_MESSAGE:
			return
		chat.AppendChat(chat.CHAT_TYPE_INFO, localeInfo.NOTIFY_MESSAGE[type])

	def BINARY_Guild_EnterGuildArea(self, areaID):
		self.interface.BULID_EnterGuildArea(areaID)

	def BINARY_Guild_ExitGuildArea(self, areaID):
		self.interface.BULID_ExitGuildArea(areaID)

	def BINARY_GuildWar_OnSendDeclare(self, guildID):
		pass

	def BINARY_GuildWar_OnRecvDeclare(self, guildID, warType):
		mainCharacterName = player.GetMainCharacterName()
		masterName = guild.GetGuildMasterName()
		if mainCharacterName == masterName:
			self.__GuildWar_OpenAskDialog(guildID, warType)

	def BINARY_GuildWar_OnRecvPoint(self, gainGuildID, opponentGuildID, point):
		self.interface.OnRecvGuildWarPoint(gainGuildID, opponentGuildID, point)

	def BINARY_GuildWar_OnStart(self, guildSelf, guildOpp):
		self.interface.OnStartGuildWar(guildSelf, guildOpp)

	def BINARY_GuildWar_OnEnd(self, guildSelf, guildOpp):
		self.interface.OnEndGuildWar(guildSelf, guildOpp)

	def BINARY_BettingGuildWar_SetObserverMode(self, isEnable):
		self.interface.BINARY_SetObserverMode(isEnable)

	def BINARY_BettingGuildWar_UpdateObserverCount(self, observerCount):
		self.interface.wndMiniMap.UpdateObserverCount(observerCount)

	def __GuildWar_UpdateMemberCount(self, guildID1, memberCount1, guildID2, memberCount2, observerCount):
		guildID1 = int(guildID1)
		guildID2 = int(guildID2)
		memberCount1 = int(memberCount1)
		memberCount2 = int(memberCount2)
		observerCount = int(observerCount)

		self.interface.UpdateMemberCount(guildID1, memberCount1, guildID2, memberCount2)
		self.interface.wndMiniMap.UpdateObserverCount(observerCount)

	def __GuildWar_OpenAskDialog(self, guildID, warType):

		guildName = guild.GetGuildName(guildID)

		# REMOVED_GUILD_BUG_FIX
		if "Noname" == guildName:
			return
		# END_OF_REMOVED_GUILD_BUG_FIX

		import uiGuild
		questionDialog = uiGuild.AcceptGuildWarDialog()
		questionDialog.SAFE_SetAcceptEvent(self.__GuildWar_OnAccept)
		questionDialog.SAFE_SetCancelEvent(self.__GuildWar_OnDecline)
		questionDialog.Open(guildName, warType)

		self.guildWarQuestionDialog = questionDialog

	def __GuildWar_CloseAskDialog(self):
		self.guildWarQuestionDialog.Close()
		self.guildWarQuestionDialog = None

	def __GuildWar_OnAccept(self):

		guildName = self.guildWarQuestionDialog.GetGuildName()

		net.SendChatPacket("/war " + guildName)
		self.__GuildWar_CloseAskDialog()

		return 1

	def __GuildWar_OnDecline(self):

		guildName = self.guildWarQuestionDialog.GetGuildName()

		net.SendChatPacket("/nowar " + guildName)
		self.__GuildWar_CloseAskDialog()

		return 1
		
	if app.ENABLE_CUBE_RENEWAL:
		def BINARY_CUBE_RENEWAL_OPEN(self):
			if self.interface:
				self.interface.BINARY_CUBE_RENEWAL_OPEN()

	if app.ENABLE_BOT_CONTROL:
		def ShowBotControlWnd(self, botData):
			if self.interface:
				self.interface.ShowBotControlWnd(int(botData.split('|')[0]), int(botData.split('|')[1]))

	if getattr(app, "ENABLE_LUCKY_DRAW", 0):
		# Sansli Cekilis callback'leri (PythonNetworkStreamPhaseGame.cpp RecvLuckyDrawInfoPacket cagirir)
		def LD_ClearCachedData(self):
			if self.interface:
				self.interface.LD_ClearCachedData()

		def LD_SetLuckyDrawInfo(self, endTime, joinCount, maxJoinCount, myJoinCount, maxTicketCount, neededYang):
			if self.interface:
				self.interface.LD_SetLuckyDrawInfo(endTime, joinCount, maxJoinCount, myJoinCount, maxTicketCount, neededYang)

		def LD_SetRequirement(self, reqIndex, itemVnum, itemCount):
			if self.interface:
				self.interface.LD_SetRequirement(reqIndex, itemVnum, itemCount)

		def LD_SetWinnerName(self, winnerIndex, name, ticketCount):
			if self.interface:
				self.interface.LD_SetWinnerName(winnerIndex, name, ticketCount)

		def LD_SetRewards(self, winnerIndex, rewardVnum):
			if self.interface:
				self.interface.LD_SetRewards(winnerIndex, rewardVnum)

		def LD_SetJoiner(self, joinerIndex, name, ticketCount):
			if self.interface:
				self.interface.LD_SetJoiner(joinerIndex, name, ticketCount)

		def LD_RefreshUI(self):
			if self.interface:
				self.interface.LD_RefreshUI()

	## BINARY CALLBACK
	######################################################################################

	def __ServerCommand_Build(self):
		serverCommandList={
			"ConsoleEnable"			: self.__Console_Enable,
			"DayMode"				: self.__DayMode_Update,
			"PRESERVE_DayMode"		: self.__PRESERVE_DayMode_Update,
			"CloseRestartWindow"	: self.__RestartDialog_Close,
			"OpenPrivateShop"		: self.__PrivateShop_Open,
			"PartyHealReady"		: self.PartyHealReady,
			"ShowMeSafeboxPassword"	: self.AskSafeboxPassword,
			"CloseSafebox"			: self.CommandCloseSafebox,

			# ITEM_MALL
			"CloseMall"				: self.CommandCloseMall,
			"ShowMeMallPassword"	: self.AskMallPassword,
			"item_mall"				: self.__ItemMall_Open,
			# END_OF_ITEM_MALL

			"RefineSuceeded"		: self.RefineSuceededMessage,
			"RefineFailed"			: self.RefineFailedMessage,
			"xmas_snow"				: self.__XMasSnow_Enable,
			"xmas_boom"				: self.__XMasBoom_Enable,
			"xmas_song"				: self.__XMasSong_Enable,
			"xmas_tree"				: self.__XMasTree_Enable,
			"newyear_boom"			: self.__XMasBoom_Enable,
			"PartyRequest"			: self.__PartyRequestQuestion,
			"PartyRequestDenied"	: self.__PartyRequestDenied,
			"horse_state"			: self.__Horse_UpdateState,
			"frost_state"			: self.__Frost_UpdateState, # FROST_SYSTEM
			"cast_bar"				: self.__CastBar_Update, # CAST_BAR
			"hide_horse_state"		: self.__Horse_HideState,
			"WarUC"					: self.__GuildWar_UpdateMemberCount,
			"test_server"			: self.__EnableTestServerFlag,
			"mall"			: self.__InGameShop_Show,

			# WEDDING
			"lover_login"			: self.__LoginLover,
			"lover_logout"			: self.__LogoutLover,
			"lover_near"			: self.__LoverNear,
			"lover_far"				: self.__LoverFar,
			"lover_divorce"			: self.__LoverDivorce,
			"PlayMusic"				: self.__PlayMusic,
			# END_OF_WEDDING

			"ItemShopDataClear"		:self.BINARY_ITEM_SHOP_DATA_CLEAR,


			# PRIVATE_SHOP_PRICE_LIST
			"MyShopPriceList"		: self.__PrivateShop_PriceList,
			"skill_select"			: self.LearnSkillGroup,
			# END_OF_PRIVATE_SHOP_PRICE_LIST

			# Pazar Arama (ShopSearch): NPC/quest 'shop_search' komutu ile acilir
			"shop_search"			: self.__OpenShopSearch,

			# Sansli Cekilis: NPC/quest 'lucky_draw_open' komutu ile pencere acilir
			# (server /lucky_draw 1 cevabi pencereyi doldurup gosterir)
			"lucky_draw_open"		: self.__OpenLuckyDraw,

			# Sansli Cekilis giris tanitimi: server entergame'de gonderir,
			# client ayni oturumda yalnizca 1 kez gosterir
			"lucky_draw_promo"		: self.__ShowLuckyDrawPromo,

			# Sansli Cekilis minimap gostergesi: server aktif/pasif durumunu yollar
			# (entergame'de ve etkinlik baslayip/bitince tum online oyunculara)
			"lucky_draw_state"		: self.__SetLuckyDrawState,
		}

		if app.ENABLE_OFFLINE_SHOP:
			serverCommandList.update({
				"gift_clear"	: self.gift_clear,
				"gift_item"		: self.gift_item,
				"gift_info"		: self.gift_show,
				"gift_load"		: self.gift_load,
				"offline_shop_edit_start"	: self.offline_shop_edit_start,
				"offline_shop_edit_start_remote"	: self.offline_shop_edit_start_remote,
				"offline_shop_too_far"		: self.offline_shop_too_far,
				"offline_shop_warp_countdown"	: self.offline_shop_warp_countdown,
				"offline_shop_warp_cancel"	: self.offline_shop_warp_cancel,
			})

		if app.AUTO_CHAT_ENABLE:
			serverCommandList.update({"UpdateAutoChat" : self.interface.UpdateAutoChat})

		if app.ENABLE_CUBE_RENEWAL:
			# YENI: beceri kitabi grid'ini sadece 20001 NPC'sinde acmak icin server->client komutu
			serverCommandList.update({"cube_skill_grid" : self.__CubeSkillGrid_Set})

		# GM Balik Bilgisi: /fish_info sonuc satirlari (bkz. uifishinfo.py; server ENABLE_GM_FISH_INFO)
		serverCommandList.update({
			"fish_info_begin"	: self.__FishInfo_Begin,
			"fish_info"			: self.__FishInfo_Row,
			"fish_info_end"		: self.__FishInfo_End,
		})

		# WS turnuva hazirlik kilidi: "WSMoveLock <saniye|0>" (client tarafi hareket kilidi)
		if getattr(app, "ENABLE_WS_TOURNAMENT", 0):
			serverCommandList.update({"WSMoveLock" : self.__WSMoveLock})

		# Kaos Savasi (FFA): skor tablosu + isinma sayaci komutlari
		# (server ENABLE_FFA_EVENT gonderir; eski server hic gondermez - skew-safe)
		serverCommandList.update({
			"ffa_rank"		: self.__FFARank,
			"ffa_warmup"	: self.__FFAWarmup,
			"ffa_start"		: self.__FFAStart,
		})

		# Boss Hasar Siralamasi (bkz. uibossrank.py; server ENABLE_BOSS_DAMAGE_RANKING)
		serverCommandList.update({
			"boss_rank"		: self.__BossRank,
			"boss_rank_end"	: self.__BossRankEnd,
		})

		# Kure Avi (bkz. uiorbevent.py; server ENABLE_ORB_EVENT gonderir, eski server hic gondermez)
		if getattr(app, "ENABLE_ORB_EVENT", 0):
			serverCommandList.update({
				"orb_start"	: self.__OrbStart,
				"orb_put"		: self.__OrbPut,
				"orb_take"		: self.__OrbTake,
				"orb_clear"	: self.__OrbClear,
				"orb_del"		: self.__OrbDel,
				"orb_top"		: self.__OrbTop,
				"orb_me"		: self.__OrbMe,
				"orb_end"		: self.__OrbEnd,
				"orb_result"	: self.__OrbResult,
			})

		if getattr(app, "ENABLE_PLAYER_STATISTICS", 0):
			serverCommandList.update({
				"RankingProcess"	: self.__RankingProcess,
				"RankingData"		: self.__RankingData,
			})

		# Karakter Gecisi (bkz. uicharswitch.py; server ENABLE_CHAR_SWITCH_LINGER gonderir, eski server hic gondermez)
		if uicharswitch:
			serverCommandList.update({
				"charswitch_ok"		: self.__CharSwitch_Ok,
				"charswitch_relog"	: self.__CharSwitch_Relog,
				"charswitch_fail"	: self.__CharSwitch_Fail,
				"charswitch_state"	: self.__CharSwitch_State,
				"charswitch_done"	: self.__CharSwitch_Done,
			})

		self.serverCommander=stringCommander.Analyzer()
		for serverCommandItem in serverCommandList.items():
			self.serverCommander.SAFE_RegisterCallBack(
				serverCommandItem[0], serverCommandItem[1]
			)

	def BINARY_ServerCommand_Run(self, line):
		try:
			#print " BINARY_ServerCommand_Run", line
			return self.serverCommander.Run(line)
		except RuntimeError as msg:
			dbg.TraceError(msg)
			return 0

	def __ProcessPreservedServerCommand(self):
		try:
			command = net.GetPreservedServerCommand()
			while command:
				print(" __ProcessPreservedServerCommand", command)
				self.serverCommander.Run(command)
				command = net.GetPreservedServerCommand()
		except RuntimeError as msg:
			dbg.TraceError(msg)
			return 0

	def PartyHealReady(self):
		self.interface.PartyHealReady()

	# Karakter Gecisi: sunucu cevaplari (protokol: uicharswitch.py basi)
	def __CharSwitch_Ok(self, empire = "0"):
		if uicharswitch:
			uicharswitch.GetState().OnOk(empire)

	def __CharSwitch_Relog(self, token1 = "0", token2 = "0"):
		if uicharswitch:
			uicharswitch.GetState().OnRelog(token1, token2)

	def __CharSwitch_Fail(self):
		if uicharswitch:
			uicharswitch.GetState().OnFail()

	def __CharSwitch_State(self, linked = "0", name = "-", ttl = "0", token1 = "0", token2 = "0"):
		if uicharswitch:
			uicharswitch.GetState().OnStateMsg(linked, name, ttl, token1, token2)

	def __CharSwitch_Done(self, swapped = "0"):
		if uicharswitch:
			uicharswitch.GetState().OnDone(swapped)

	def AskSafeboxPassword(self):
		self.interface.AskSafeboxPassword()

	# ITEM_MALL
	def AskMallPassword(self):
		self.interface.AskMallPassword()

	def __ItemMall_Open(self):
		self.interface.OpenItemMall();

	def CommandCloseMall(self):
		self.interface.CommandCloseMall()
	# END_OF_ITEM_MALL

	def RefineSuceededMessage(self):
		snd.PlaySound("sound/ui/make_soket.wav")
		self.PopupMessage(localeInfo.REFINE_SUCCESS)
		if app.ENABLE_REFINE_RENEWAL:
			self.interface.CheckRefineDialog(False)

	def RefineFailedMessage(self):
		snd.PlaySound("sound/ui/jaeryun_fail.wav")
		self.PopupMessage(localeInfo.REFINE_FAILURE)
		if app.ENABLE_REFINE_RENEWAL:
			self.interface.CheckRefineDialog(True)

	def CommandCloseSafebox(self):
		self.interface.CommandCloseSafebox()

	# PRIVATE_SHOP_PRICE_LIST
	def __PrivateShop_PriceList(self, itemVNum, itemPrice):
		uiPrivateShopBuilder.SetPrivateShopItemPrice(itemVNum, itemPrice)
	# END_OF_PRIVATE_SHOP_PRICE_LIST

	def LearnSkillGroup(self, data):
		import uiLearnSkill
		pJob = int(data.split("#")[1])
		# Pencere zaten acikken (ayni karede ikinci skill_select / pencere acikken seviye atlama) yeniden kurma:
		# eski SkillBoard GC ile yok oluyor, constInfo.skillBoard 1 kaliyordu -> secim penceresi oturum boyunca bir daha acilmiyordu.
		# Karar canli nesneye gore verilir (constInfo.skillBoard faz degisiminde 1 kalabiliyor; BuildWindow onu yeniden 1 yapar).
		sel = getattr(self, "skillSelect", None)
		if sel and sel.Board and sel.Board.IsShow():
			return
		self.skillSelect = uiLearnSkill.SkillBoard()
		self.skillSelect.BuildWindow(pJob)

	def __Horse_HideState(self):
		self.affectShower.SetHorseState(0, 0, 0)

	def __Horse_UpdateState(self, level, health, battery):
		self.affectShower.SetHorseState(int(level), int(health), int(battery))

	# FROST_SYSTEM
	def __Frost_UpdateState(self, stacks, maxStacks="5", damagePct="0"):
		if self.affectShower:
			self.affectShower.SetFrostState(int(stacks), int(maxStacks), int(damagePct))
	# END_OF_FROST_SYSTEM

	# CAST_BAR
	def __CastBar_Update(self, seconds, key="CAST"):
		if not self.castBar:
			return

		try:
			seconds = float(seconds)
		except ValueError:
			seconds = 0.0

		if seconds <= 0.0:
			self.castBar.Stop()
		else:
			self.castBar.Start(seconds, key)
	# END_OF_CAST_BAR

	def __IsXMasMap(self):
		mapDict = ( "metin2_map_n_flame_01",
					"metin2_map_n_desert_01",
					"metin2_map_spiderdungeon",
					"metin2_map_deviltower1", )

		if background.GetCurrentMapName() in mapDict:
			return False

		return True

	def __XMasSnow_Enable(self, mode):

		self.__XMasSong_Enable(mode)

		if "1"==mode:

			if not self.__IsXMasMap():
				return

			print("XMAS_SNOW ON")
			background.EnableSnow(1)

		else:
			print("XMAS_SNOW OFF")
			background.EnableSnow(0)

	def __XMasBoom_Enable(self, mode):
		if "1"==mode:

			if not self.__IsXMasMap():
				return

			print("XMAS_BOOM ON")
			self.__DayMode_Update("dark")
			self.enableXMasBoom = True
			self.startTimeXMasBoom = app.GetTime()
		else:
			print("XMAS_BOOM OFF")
			self.__DayMode_Update("light")
			self.enableXMasBoom = False

	def __XMasTree_Enable(self, grade):

		print("XMAS_TREE ", grade)
		background.SetXMasTree(int(grade))

	def __XMasSong_Enable(self, mode):
		if "1"==mode:
			print("XMAS_SONG ON")

			XMAS_BGM = "xmas.mp3"

			if app.IsExistFile("BGM/" + XMAS_BGM)==1:
				if musicInfo.fieldMusic != "":
					snd.FadeOutMusic("BGM/" + musicInfo.fieldMusic)

				musicInfo.fieldMusic=XMAS_BGM
				snd.FadeInMusic("BGM/" + musicInfo.fieldMusic)

		else:
			print("XMAS_SONG OFF")

			if musicInfo.fieldMusic != "":
				snd.FadeOutMusic("BGM/" + musicInfo.fieldMusic)

			musicInfo.fieldMusic=musicInfo.METIN2THEMA
			snd.FadeInMusic("BGM/" + musicInfo.fieldMusic)

	def __RestartDialog_Close(self):
		self.interface.CloseRestartDialog()

	def __Console_Enable(self):
		constInfo.CONSOLE_ENABLE = True
		self.consoleEnable = True
		if constInfo.ENABLE_SPECIAL_CAMERA_MODE:
			app.EnableSpecialCameraMode()
		ui.EnablePaste(True)

	## PrivateShop
	def __PrivateShop_Open(self):
		self.interface.OpenPrivateShopInputNameDialog()

	# Pazar Arama (ShopSearch) penceresini ac (NPC/quest 'shop_search' komutu)
	def __OpenShopSearch(self):
		self.interface.OpenShopSearch()

	# Sansli Cekilis: sunucudan guncel veriyi iste; cevap paketi pencereyi acar
	def __OpenLuckyDraw(self):
		if getattr(app, "ENABLE_LUCKY_DRAW", 0):
			net.SendChatPacket("/lucky_draw 1")

	# Sansli Cekilis giris tanitimi: client process'i basina yalnizca 1 kez.
	# Kanal/karakter degisimi ayni process'te kaldigi icin tekrar cikmaz;
	# oyun tamamen kapatilip acilinca modul bayragi sifirlanir ve tekrar cikar.
	def __ShowLuckyDrawPromo(self):
		if not getattr(app, "ENABLE_LUCKY_DRAW", 0):
			return
		import uiluckydraw
		if uiluckydraw.WasPromoShown():
			return
		if self.interface:
			# bayrak yalnizca gorsel GERCEKTEN gosterildiyse isaretlenir;
			# gorsel eksikse hak yanmaz, gorsel eklenince sonraki giriste cikar
			if self.interface.ShowLuckyDrawPromo():
				uiluckydraw.MarkPromoShown()

	# Sansli Cekilis minimap gostergesi (1 = goster, 0 = gizle)
	def __SetLuckyDrawState(self, state="0"):
		if not getattr(app, "ENABLE_LUCKY_DRAW", 0):
			return
		if self.interface:
			try:
				isActive = int(state)
			except ValueError:
				isActive = 0
			self.interface.SetLuckyDrawIndicator(isActive)

	if app.ENABLE_CUBE_RENEWAL:
		# YENI: server 'cube_skill_grid <0|1>' gonderir; beceri kitabi grid'ini ac/kapat
		def __CubeSkillGrid_Set(self, flag):
			if self.interface:
				self.interface.SetCubeSkillGridEnable(int(flag))

	# GM Balik Bilgisi server->client veri satirlari (uifishinfo.py penceresine yonlendirilir)
	def __FishInfo_Begin(self, name, total):
		import uifishinfo
		uifishinfo.BeginData(name, total)

	def __FishInfo_Row(self, rows):
		import uifishinfo
		uifishinfo.AppendData(rows)

	def __FishInfo_End(self):
		import uifishinfo
		uifishinfo.EndData()

	def BINARY_PrivateShop_Appear(self, vid, text):
		self.interface.AppearPrivateShop(vid, text)

	def BINARY_PrivateShop_Disappear(self, vid):
		self.interface.DisappearPrivateShop(vid)

	## DayMode
	def __PRESERVE_DayMode_Update(self, mode):
		if "light"==mode:
			background.SetEnvironmentData(0)
		elif "dark"==mode:

			if not self.__IsXMasMap():
				return

			background.RegisterEnvironmentData(1, constInfo.ENVIRONMENT_NIGHT)
			background.SetEnvironmentData(1)

	def __DayMode_Update(self, mode):
		if "light"==mode:
			self.curtain.SAFE_FadeOut(self.__DayMode_OnCompleteChangeToLight)
		elif "dark"==mode:

			if not self.__IsXMasMap():
				return

			self.curtain.SAFE_FadeOut(self.__DayMode_OnCompleteChangeToDark)

	def __DayMode_OnCompleteChangeToLight(self):
		background.SetEnvironmentData(0)
		self.curtain.FadeIn()

	def __DayMode_OnCompleteChangeToDark(self):
		background.RegisterEnvironmentData(1, constInfo.ENVIRONMENT_NIGHT)
		background.SetEnvironmentData(1)
		self.curtain.FadeIn()

	## XMasBoom
	def __XMasBoom_Update(self):

		self.BOOM_DATA_LIST = ( (2, 5), (5, 2), (7, 3), (10, 3), (20, 5) )
		if self.indexXMasBoom >= len(self.BOOM_DATA_LIST):
			return

		boomTime = self.BOOM_DATA_LIST[self.indexXMasBoom][0]
		boomCount = self.BOOM_DATA_LIST[self.indexXMasBoom][1]

		if app.GetTime() - self.startTimeXMasBoom > boomTime:

			self.indexXMasBoom += 1

			for i in xrange(boomCount):
				self.__XMasBoom_Boom()

	def __XMasBoom_Boom(self):
		x, y, z = player.GetMainCharacterPosition()
		randX = app.GetRandom(-150, 150)
		randY = app.GetRandom(-150, 150)

		snd.PlaySound3D(x+randX, -y+randY, z, "sound/common/etc/salute.mp3")

	def __PartyRequestQuestion(self, vid):
		vid = int(vid)
		partyRequestQuestionDialog = uiCommon.QuestionDialog()
		partyRequestQuestionDialog.SetText(chr.GetNameByVID(vid) + localeInfo.PARTY_DO_YOU_ACCEPT)
		partyRequestQuestionDialog.SetAcceptText(localeInfo.UI_ACCEPT)
		partyRequestQuestionDialog.SetCancelText(localeInfo.UI_DENY)
		partyRequestQuestionDialog.SetAcceptEvent(lambda arg=True: self.__AnswerPartyRequest(arg))
		partyRequestQuestionDialog.SetCancelEvent(lambda arg=False: self.__AnswerPartyRequest(arg))
		partyRequestQuestionDialog.Open()
		partyRequestQuestionDialog.vid = vid
		self.partyRequestQuestionDialog = partyRequestQuestionDialog

	def __AnswerPartyRequest(self, answer):
		if not self.partyRequestQuestionDialog:
			return

		vid = self.partyRequestQuestionDialog.vid

		if answer:
			net.SendChatPacket("/party_request_accept " + str(vid))
		else:
			net.SendChatPacket("/party_request_deny " + str(vid))

		self.partyRequestQuestionDialog.Close()
		self.partyRequestQuestionDialog = None

	def __PartyRequestDenied(self):
		self.PopupMessage(localeInfo.PARTY_REQUEST_DENIED)

	def __EnableTestServerFlag(self):
		app.EnableTestServerFlag()

	def __InGameShop_Show(self, url):
		if constInfo.IN_GAME_SHOP_ENABLE:
			self.interface.OpenWebWindow(url)

	# WEDDING
	def __LoginLover(self):
		if self.interface.wndMessenger:
			self.interface.wndMessenger.OnLoginLover()

	def __LogoutLover(self):
		if self.interface.wndMessenger:
			self.interface.wndMessenger.OnLogoutLover()
		if self.affectShower:
			self.affectShower.HideLoverState()

	def __LoverNear(self):
		if self.affectShower:
			self.affectShower.ShowLoverState()

	def __LoverFar(self):
		if self.affectShower:
			self.affectShower.HideLoverState()

	def __LoverDivorce(self):
		if self.interface.wndMessenger:
			self.interface.wndMessenger.ClearLoverInfo()
		if self.affectShower:
			self.affectShower.ClearLoverState()

	def __PlayMusic(self, flag, filename):
		flag = int(flag)
		if flag:
			snd.FadeOutAllMusic()
			musicInfo.SaveLastPlayFieldMusic()
			snd.FadeInMusic("BGM/" + filename)
		else:
			snd.FadeOutAllMusic()
			musicInfo.LoadLastPlayFieldMusic()
			snd.FadeInMusic("BGM/" + musicInfo.fieldMusic)
	# END_OF_WEDDING

	if app.ENABLE_ACCE_COSTUME_SYSTEM:
		def ActAcce(self, iAct, bWindow):
			if self.interface:
				self.interface.ActAcce(iAct, bWindow)

		def AlertAcce(self, bWindow):
			snd.PlaySound("sound/ui/make_soket.wav")
			if bWindow:
				self.PopupMessage(localeInfo.ACCE_DEL_SERVEITEM)
			else:
				self.PopupMessage(localeInfo.ACCE_DEL_ABSORDITEM)

	if app.__BL_MULTI_LANGUAGE__:
		def LanguageChange(self):
			if self.interface:
				self.interface.LanguageChange()
	if app.__BL_MULTI_LANGUAGE_ULTIMATE__:
		def LanguageChangeAnonymous(self):
			if self.interface:
				self.interface.LanguageChangeAnonymous()

	if app.ENABLE_GM_PLAYER_PANEL:
		def GmPlayerPanelSetList(self, playerList, total=0, ch1=0, ch2=0, ch3=0, ch4=0):
			if self.interface:
				self.interface.GmPlayerPanelSetList(playerList, total, ch1, ch2, ch3, ch4)

	if getattr(app, "ENABLE_WS_TOURNAMENT", 0):
		def __WSMoveLock(self, seconds="0"):
			try:
				player.SetWSMoveLock(int(seconds))
			except (ValueError, AttributeError):
				pass

	# Kaos Savasi (FFA) skor/sayac kopruleri (bkz. uiffaboard.py; interface delege eder)
	def __FFARank(self, payload="0"):
		if self.interface:
			self.interface.FFA_SetRank(payload)

	def __FFAWarmup(self, seconds="0"):
		if self.interface:
			self.interface.FFA_Warmup(seconds)

	def __FFAStart(self):
		if self.interface:
			self.interface.FFA_FightStart()

	# Boss Hasar Siralamasi koprusu (uibossrank; interface delege eder)
	def __BossRank(self, payload="0"):
		if self.interface:
			self.interface.BOSSRANK_SetRank(payload)

	def __BossRankEnd(self, vid="0"):
		if self.interface:
			self.interface.BOSSRANK_End(vid)

	# Kure Avi (orb event) kopruleri (bkz. uiorbevent.py; interface delege eder).
	# stringCommander satiri BOSLUKTAN boler ve ENABLE_CMDCHAT_VARIADIC_ARGS ile her
	# parcayi AYRI arguman olarak verir: imzalar wire alan sayisiyla birebir, fazla
	# parca *rest'e duser, eksik parca varsayilana. Bozuk satir handler'i oldurmesin
	# diye her kopru try/except + dbg.TraceError.
	if getattr(app, "ENABLE_ORB_EVENT", 0):
		def __OrbStart(self, eid="0", remain="0", minscore="0", *rest):
			try:
				if self.interface:
					self.interface.ORB_Start(int(eid), int(remain), int(minscore))
			except Exception as e:
				dbg.TraceError("game.__OrbStart(%s %s): %s" % (eid, remain, e))

		def __OrbPut(self, payload="", *rest):
			try:
				if self.interface:
					self.interface.ORB_Put(payload)
			except Exception as e:
				dbg.TraceError("game.__OrbPut(%s): %s" % (payload, e))

		def __OrbTake(self, slot="0", gain="0", total="0", nx="0", ny="0", ntype="0", *rest):
			try:
				if self.interface:
					self.interface.ORB_Take(int(slot), int(gain), int(total), int(nx), int(ny), int(ntype))
			except Exception as e:
				dbg.TraceError("game.__OrbTake(%s %s %s %s %s %s): %s" % (slot, gain, total, nx, ny, ntype, e))

		def __OrbClear(self, *rest):
			try:
				if self.interface:
					self.interface.ORB_Clear()
			except Exception as e:
				dbg.TraceError("game.__OrbClear: %s" % e)

		def __OrbDel(self, slot="0", *rest):
			# sari kure omru doldu: sessizce silinir (ses/puan yok)
			try:
				if self.interface:
					self.interface.ORB_Del(int(slot))
			except Exception as e:
				dbg.TraceError("game.__OrbDel(%s): %s" % (slot, e))

		def __OrbTop(self, payload="0", *rest):
			try:
				if self.interface:
					self.interface.ORB_Top(payload)
			except Exception as e:
				dbg.TraceError("game.__OrbTop(%s): %s" % (payload, e))

		def __OrbMe(self, rank="0", score="0", participants="0", *rest):
			try:
				if self.interface:
					self.interface.ORB_Me(int(rank), int(score), int(participants))
			except Exception as e:
				dbg.TraceError("game.__OrbMe(%s %s %s): %s" % (rank, score, participants, e))

		def __OrbEnd(self, eid="0", *rest):
			try:
				if self.interface:
					self.interface.ORB_End(int(eid))
			except Exception as e:
				dbg.TraceError("game.__OrbEnd(%s): %s" % (eid, e))

		def __OrbResult(self, rank="0", count="0", *rest):
			try:
				if self.interface:
					self.interface.ORB_Result(int(rank), int(count))
			except Exception as e:
				dbg.TraceError("game.__OrbResult(%s %s): %s" % (rank, count, e))

	# Oyun ici siralama koprusu (uigeneralranking; interface delege eder)
	def __RankingProcess(self, processID):
		if not self.interface:
			return
		rankWnd = self.interface.GetRankingWindow()
		if not rankWnd:
			return
		if processID == "start":
			rankWnd.StartLoading()
		elif processID == "end":
			rankWnd.StopLoading()
		elif processID == "null":
			rankWnd.ListIsEmpty()

	def __RankingData(self, serverData):
		if not self.interface:
			return
		rankWnd = self.interface.GetRankingWindow()
		if not rankWnd:
			return
		try:
			rankingInfo = serverData.split("|")
			rankWnd.AppendRank(int(str(rankingInfo[1])), str(rankingInfo[4]), long(str(rankingInfo[3])), str(rankingInfo[5]), int(str(rankingInfo[2])))
			rankWnd.SetLastRefreshTime(str(rankingInfo[5]))
		except:
			dbg.TraceError("__RankingData: bozuk veri: %s" % str(serverData))


	if app.ENABLE_EXCHANGE_LOG:
		def ExchangeLogClear(self, playerCode):
			self.interface.ExchangeLogClear(playerCode)
		def ExchangeLogRefresh(self, isLogItemRefresh):
			self.interface.ExchangeLogRefresh(isLogItemRefresh)
		def ExchangeLogAppend(self, logID, ownerName, ownerGold, ownerIP, targetName, targetGold, targetIP, date):
			self.interface.ExchangeLogAppend(logID, ownerName, ownerGold, ownerIP, targetName, targetGold, targetIP, date)
		def ExchangeLogItemAppend(self, logID, itemPos, itemVnum, itemCount, metinSlot, attrType, attrValue, isOwnerItem):
			self.interface.ExchangeLogItemAppend(logID, itemPos, itemVnum, itemCount, metinSlot, attrType, attrValue, isOwnerItem)

	if app.KYGN_CHEST_INFO:
		def ClearChestRewardData(self):
			if self.interface:
				self.interface.ClearChestRewardData()
		def SetChestRewardData(self, vnum, count):
			if self.interface:
				self.interface.SetChestRewardData(vnum, count)
		def ShowChestRewardData(self):
			if self.interface:
				self.interface.ShowChestRewardData()

	if app.ENABLE_SEND_TARGET_INFO:
		def BINARY_AddTargetMonsterDropInfo(self, raceNum, itemVnum, itemCount):
			if itemCount <= 0:
				return

			if not raceNum in constInfo.MONSTER_INFO_DATA:
				constInfo.MONSTER_INFO_DATA.update({raceNum : {}})
				constInfo.MONSTER_INFO_DATA[raceNum].update({"items" : []})
			curList = constInfo.MONSTER_INFO_DATA[raceNum]["items"]

			isUpgradeable = False
			isMetin = False
			if itemVnum == 0:
				itemVnum = 28030

			item.SelectItem(itemVnum)
			if item.GetItemType() == item.ITEM_TYPE_WEAPON or item.GetItemType() == item.ITEM_TYPE_ARMOR:
				isUpgradeable = True
			elif item.GetItemType() == item.ITEM_TYPE_METIN:
				isMetin = True

			for curItem in curList:
				if isUpgradeable:
					if curItem.has_key("vnum_list") and curItem["vnum_list"][0] / 10 * 10 == itemVnum / 10 * 10:
						if not (itemVnum in curItem["vnum_list"]):
							curItem["vnum_list"].append(itemVnum)
						return
				elif isMetin:
					if curItem.has_key("vnum_list"):
						baseVnum = curItem["vnum_list"][0]
					if curItem.has_key("vnum_list") and (baseVnum - baseVnum%1000) == (itemVnum - itemVnum%1000):
						if not (itemVnum in curItem["vnum_list"]):
							curItem["vnum_list"].append(itemVnum)
						return

			if isUpgradeable or isMetin:
				curList.append({"vnum_list":[itemVnum], "count":itemCount})
			else:
				curList.append({"vnum":itemVnum, "count":itemCount})

		def BINARY_RefreshTargetMonsterDropInfo(self, raceNum):
			self.targetBoard.RefreshMonsterInfoBoard()

	if app.ENABLE_ITEM_SHOP_SYSTEM:
		def BINARY_ITEM_SHOP_DATA_CLEAR(self):
			self.interface.RefreshItemShop()

		def BINARY_ITEM_SHOP_DATA(self, id, category, sub_category, vnum, count, coinsold, coins, socketzero, mark , socket0, socket1, socket2, socket3, socket4, socket5, type0, value0, type1, value1, type2, value2, type3, value3, type4, value4, type5, value5, type6, value6):
			if not constInfo.ITEM_DATA.has_key(category):
				constInfo.ITEM_DATA[category] = {}

			if not constInfo.ITEM_DATA[category].has_key(sub_category):
				constInfo.ITEM_DATA[category][sub_category] = []
				
			metinSlot = [socket0, socket1, socket2, socket3, socket4, socket5]
			attrslot = [(type0, value0), (type1, value1), (type2, value2), (type3, value3), (type4, value4), (type5, value5), (type6, value6)]
			
			item.SelectItem(vnum)
			constInfo.ITEM_DATA[category][sub_category].append((None, id, vnum,coins, coinsold, count, socketzero, mark, metinSlot, attrslot))
			constInfo.ITEM_SEARCH_DATA.append((self.toLower(item.GetItemName()), id, vnum,coins, coinsold, count, socketzero, mark, metinSlot, attrslot))

		def toLower(self,string):
			alphabetList = {
				'İ' : 'i',
				'O' : 'o',
				'Ü' : 'u',
				'Ç' : 'c',
				'Ş' : 's',
			}

			for (key, item) in alphabetList.iteritems():
				string = string.replace(key, item)

			return string.lower()

	if app.__GEM_SHOP__:
		def BINARY_RefreshGemConvert(self, force_show):
			self.interface.RefreshGemConvert(force_show)
		def BINARY_RefreshGem(self, force_show):
			self.interface.RefreshGem(force_show)
