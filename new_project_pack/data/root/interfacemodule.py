##
## Interface
##
import constInfo
import systemSetting
import wndMgr
import chat
import app
import chr
import player
import net
import uiTaskBar
if app.ENABLE_OFFLINE_SHOP:
	import uigift

import uiInventory
import uiDragonSoul
import uiChat
import uiMessenger
import guild

import ui
import uiHelp
import uiWhisper
import uiPointReset
import uiShop
# Pazar Arama (ShopSearch) ayri modul (kucuk harf dosya adi - Metin2 konvansiyonu).
# Client paketinde bulunamazsa login'i bozmasin diye guvenli import.
try:
	import offlineshopsearch
except ImportError:
	offlineshopsearch = None
# IKASHOP global arama penceresi (define acikken F7'nin actigi pencere).
# Eski binary'de modul yoksa login'i bozmasin diye guvenli import.
try:
	import uiikashopsearch
except ImportError:
	uiikashopsearch = None
import uiExchange
import uiSystem
import uiRestart
import uiToolTip
import uiMiniMap
import uiParty
import uiSafebox
import uisafetrade
import uisafetradelist
import uiGuild
import uiQuest
import uiPrivateShopBuilder
import uiCommon
import uiRefine
import uiEquipmentDialog
import uiGameButton
import uiTip
import uiCube
import miniMap
# ACCESSORY_REFINE_ADD_METIN_STONE
import uiSelectItem
# END_OF_ACCESSORY_REFINE_ADD_METIN_STONE
import uiScriptLocale

import event
import localeInfo

if app.ENABLE_CHARACTER_CHEST:
	import uicharacterchest

if app.ENABLE_GIFT_SEND_SYSTEM:
	import uigiftsend
	import uigiftrank

if app.ENABLE_CONQUEROR_UI:
	import uicharacternew as uiCharacter
else:
	import uiCharacter

if app.ENABLE_ATTRIBUTE_LIST:
	import uiAttributeList

if app.ENABLE_ACCE_COSTUME_SYSTEM:
	import uiacce

if app.ENABLE_MOVE_CHANNEL:
	import uiMoveChannel

if app.ENABLE_WON_EXCHANGE_WINDOW:
	import uiWonExchange

if app.__BL_OFFICIAL_LOOT_FILTER__:
	import uilootingsystem

if app.ENABLE_EXCHANGE_LOG:
	import uiExchangeLog

if app.KYGN_CHEST_INFO:
	import uikygnchestinfo

if app.ENABLE_ITEM_SHOP_SYSTEM:
	import uiItemShop

if app.ENABLE_WIKI:
	import uiWiki
if app.ENABLE_CUBE_RENEWAL:
	import uicuberenewal

if app.__GEM_SHOP__:
	import uiGem
	
if app.WJ_NEW_DROP_DIALOG:
	import uiDeleteItem
if app.ENABLE_BOT_CONTROL:
	import uibotcontrol
if app.ENABLE_BULK_POTION_PANEL:
	import uiBulkPotion
if app.ENABLE_GM_PLAYER_PANEL:
	import uigmpanel
if getattr(app, "ENABLE_WS_TOURNAMENT", 0):
	import uiwswatch
if getattr(app, "ENABLE_LUCKY_DRAW", 0):
	import uiluckydraw
if getattr(app, "ENABLE_PLAYER_STATISTICS", 0):
	import uigeneralranking
# Death Valley (FFA) skor penceresi + isinma sayaci; toleransli import:
# dosya pack'te eksikse client oyuna giremez hale gelmesin, penceresiz calissin
try:
	import uiffaboard
except ImportError:
	uiffaboard = None
import uibossrank
# Kure Avi (orb event) penceresi + kure alani; toleransli import (uiffaboard kalibi):
# dosya pack'te eksikse client oyuna giremez hale gelmesin, penceresiz calissin
try:
	import uiorbevent
except Exception:
	# ImportError disi hata (modul-duzeyi NameError/AttributeError vb.) da tum
	# interfacemodule import'unu dusurup oyuna girisi kilitlemesin; tek satir log
	uiorbevent = None
	import dbg
	dbg.TraceError("uiorbevent import basarisiz")
# Karakter Gecisi butonu (bkz. uicharswitch.py; exe app.ENABLE_CHAR_SWITCH_LINGER). Toleransli import:
# dosya pack'te eksik/hataliysa oyuna giris kilitlenmesin, butonsuz calissin
uicharswitch = None
if getattr(app, "ENABLE_CHAR_SWITCH_LINGER", 0):
	try:
		import uicharswitch
	except Exception:
		uicharswitch = None
		import dbg
		dbg.TraceError("uicharswitch import basarisiz")
IsQBHide = 0




class Interface(object):
	CHARACTER_STATUS_TAB = 1
	CHARACTER_SKILL_TAB = 2

	def __init__(self):
		systemSetting.SetInterfaceHandler(self)
		if app.__GEM_SHOP__:
			self.wndGemShop = None
			self.wndGemConvertShop = None
		if app.ENABLE_WIKI:
			self.wndWiki = None
		self.windowOpenPosition = 0
		if app.ENABLE_INVENTORY_SLOT_MARKING:
			self.onTopWindow = player.ON_TOP_WND_NONE
		self.dlgWhisperWithoutTarget = None
		self.inputDialog = None
		self.tipBoard = None
		self.bigBoard = None
		self.centerNotifyBoard = None

		if app.ENABLE_EXCHANGE_LOG:
			self.wndExchangeLog = None

		# Safe Trade
		self.safeTradeWindow = None
		self.safeTradeListWindow = None

		# ITEM_MALL
		self.mallPageDlg = None
		# END_OF_ITEM_MALL

		self.wndWeb = None
		self.wndTaskBar = None
		self.wndCharacter = None
		self.wndAttributeList = None
		self.wndInventory = None
		if app.ENABLE_OFFLINE_SHOP:
			self.wndGiftBox = None
		self.wndExpandedTaskBar = None
		self.wndDragonSoul = None
		self.wndDragonSoulRefine = None
		self.wndChat = None
		self.wndMessenger = None
		self.wndMiniMap = None
		self.wndGeneralRanking = None
		self.wndGuild = None
		self.wndGuildBuilding = None
		if app.WJ_NEW_DROP_DIALOG:
			self.deleteitem = None
		if app.ENABLE_BULK_POTION_PANEL:
			self.wndBulkPotion = None
		if app.ENABLE_GM_PLAYER_PANEL:
			self.wndGmPlayerPanel = None
		self.listGMName = {}
		self.dlgGmCall = None
		self._gmCallSuppressUntil = 0
		self._gmCallSuppressNames = None
		self.wndQuestWindow = {}
		self.wndQuestWindowNewKey = 0
		self.privateShopAdvertisementBoardDict = {}
		self.guildScoreBoardDict = {}
		self.equipmentDialogDict = {}
		if app.ENABLE_MOVE_CHANNEL:
			self.wndMoveChannel = None
		self.wndCharSwitch = None	# Karakter Gecisi butonu (ENABLE_CHAR_SWITCH_LINGER; uicharswitch.py)
		if app.ENABLE_WON_EXCHANGE_WINDOW:
			self.wndWonExchange = None
		if app.__BL_OFFICIAL_LOOT_FILTER__:
			self.wndLootFilter = None
		if app.ENABLE_CUBE_RENEWAL:
			self.wndCubeRenewal = None
		if app.ENABLE_CHARACTER_CHEST:
			self.wndCharacterChestPack = None
			self.wndCharacterChestUnpack = None
			self.wndCharacterChestPreview = None
		if app.ENABLE_GIFT_SEND_SYSTEM:
			self.wndGiftSend = None
			self.wndGiftRank = None
		event.SetInterfaceWindow(self)
		if app.__BL_MULTI_LANGUAGE_PREMIUM__:
			self.EMPIRE_NAME = {
				net.EMPIRE_A : localeInfo.EMPIRE_A, 
				net.EMPIRE_B : localeInfo.EMPIRE_B, 
				net.EMPIRE_C : localeInfo.EMPIRE_C 
			}

		if app.KYGN_CHEST_INFO:
			self.wndKygnChestInfo = None
	def __del__(self):
		systemSetting.DestroyInterfaceHandler()
		event.SetInterfaceWindow(None)

	################################
	## Make Windows & Dialogs
	def __MakeUICurtain(self):
		wndUICurtain = ui.Bar("TOP_MOST")
		wndUICurtain.SetSize(wndMgr.GetScreenWidth(), wndMgr.GetScreenHeight())
		wndUICurtain.SetColor(0x77000000)
		wndUICurtain.Hide()
		self.wndUICurtain = wndUICurtain

	def __MakeMessengerWindow(self):
		self.wndMessenger = uiMessenger.MessengerWindow()

		from _weakref import proxy
		self.wndMessenger.SetWhisperButtonEvent(lambda n,i=proxy(self):i.OpenWhisperDialog(n))
		self.wndMessenger.SetGuildButtonEvent(ui.__mem_func__(self.ToggleGuildWindow))

	def __MakeGuildWindow(self):
		self.wndGuild = uiGuild.GuildWindow()

	def __MakeChatWindow(self):

		wndChat = uiChat.ChatWindow()

		wndChat.SetSize(wndChat.CHAT_WINDOW_WIDTH, 0)
		wndChat.SetPosition(wndMgr.GetScreenWidth()/2 - wndChat.CHAT_WINDOW_WIDTH/2, wndMgr.GetScreenHeight() - wndChat.EDIT_LINE_HEIGHT - 37)
		wndChat.SetHeight(200)
		wndChat.Refresh()
		wndChat.Show()

		self.wndChat = wndChat

		if app.AUTO_CHAT_ENABLE:
			from _weakref import proxy
			uiChat.wndAutoChatWindow.SetChatInstance(proxy(self.wndChat.chatInputSet.chatLine))

		self.wndChat.BindInterface(self)
		self.wndChat.SetSendWhisperEvent(ui.__mem_func__(self.OpenWhisperDialogWithoutTarget))
		self.wndChat.SetOpenChatLogEvent(ui.__mem_func__(self.ToggleChatLogWindow))

	def __MakeTaskBar(self):
		wndTaskBar = uiTaskBar.TaskBar()
		wndTaskBar.LoadWindow()
		self.wndTaskBar = wndTaskBar
		self.wndTaskBar.SetToggleButtonEvent(uiTaskBar.TaskBar.BUTTON_CHARACTER, ui.__mem_func__(self.ToggleCharacterWindowStatusPage))
		self.wndTaskBar.SetToggleButtonEvent(uiTaskBar.TaskBar.BUTTON_INVENTORY, ui.__mem_func__(self.ToggleInventoryWindow))
		self.wndTaskBar.SetToggleButtonEvent(uiTaskBar.TaskBar.BUTTON_MESSENGER, ui.__mem_func__(self.ToggleMessenger))
		self.wndTaskBar.SetToggleButtonEvent(uiTaskBar.TaskBar.BUTTON_SYSTEM, ui.__mem_func__(self.ToggleSystemDialog))
		if uiTaskBar.TaskBar.IS_EXPANDED:
			self.wndTaskBar.SetToggleButtonEvent(uiTaskBar.TaskBar.BUTTON_EXPAND, ui.__mem_func__(self.ToggleExpandedButton))
			self.wndExpandedTaskBar = uiTaskBar.ExpandedTaskBar()
			self.wndExpandedTaskBar.LoadWindow()
			self.wndExpandedTaskBar.SetToggleButtonEvent(uiTaskBar.ExpandedTaskBar.BUTTON_DRAGON_SOUL, ui.__mem_func__(self.ToggleDragonSoulWindow))

		else:
			self.wndTaskBar.SetToggleButtonEvent(uiTaskBar.TaskBar.BUTTON_CHAT, ui.__mem_func__(self.ToggleChat))

		if app.ENABLE_ITEM_SHOP_SYSTEM:
			self.wndTaskBar.BindInterface(self)

		self.wndEnergyBar = None
		if app.ENABLE_ENERGY_SYSTEM:
			wndEnergyBar = uiTaskBar.EnergyBar()
			wndEnergyBar.LoadWindow()
			self.wndEnergyBar = wndEnergyBar

	def __MakeParty(self):
		wndParty = uiParty.PartyWindow()
		wndParty.Hide()
		self.wndParty = wndParty

	def __MakeGameButtonWindow(self):
		wndGameButton = uiGameButton.GameButtonWindow()
		wndGameButton.SetTop()
		wndGameButton.Show()
		wndGameButton.SetButtonEvent("STATUS", ui.__mem_func__(self.__OnClickStatusPlusButton))
		wndGameButton.SetButtonEvent("SKILL", ui.__mem_func__(self.__OnClickSkillPlusButton))
		wndGameButton.SetButtonEvent("QUEST", ui.__mem_func__(self.__OnClickQuestButton))
		wndGameButton.SetButtonEvent("HELP", ui.__mem_func__(self.__OnClickHelpButton))
		wndGameButton.SetButtonEvent("BUILD", ui.__mem_func__(self.__OnClickBuildButton))

		self.wndGameButton = wndGameButton

	def __IsChatOpen(self):
		return True

	def __MakeWindows(self):
		wndCharacter = uiCharacter.CharacterWindow()
		wndInventory = uiInventory.InventoryWindow()
		wndInventory.BindInterfaceClass(self)
		if app.ENABLE_DRAGON_SOUL_SYSTEM:
			wndDragonSoul = uiDragonSoul.DragonSoulWindow()
			wndDragonSoulRefine = uiDragonSoul.DragonSoulRefineWindow()
		else:
			wndDragonSoul = None
			wndDragonSoulRefine = None

		wndMiniMap = uiMiniMap.MiniMap()
		wndSafebox = uiSafebox.SafeboxWindow()
		if app.ENABLE_INVENTORY_SLOT_MARKING:
			wndSafebox.BindInterface(self)

		# ITEM_MALL
		wndMall = uiSafebox.MallWindow()
		self.wndMall = wndMall
		# END_OF_ITEM_MALL

		wndChatLog = uiChat.ChatLogWindow()
		wndChatLog.BindInterface(self)

		self.wndCharacter = wndCharacter
		if app.ENABLE_ATTRIBUTE_LIST:
			self.wndAttributeList = uiAttributeList.AttributeListWindow()
			self.wndAttributeList.Hide()
		self.wndInventory = wndInventory
		self.wndDragonSoul = wndDragonSoul
		self.wndDragonSoulRefine = wndDragonSoulRefine
		self.wndMiniMap = wndMiniMap
		self.wndSafebox = wndSafebox
		self.wndChatLog = wndChatLog

		if app.ENABLE_DRAGON_SOUL_SYSTEM:
			self.wndDragonSoul.SetDragonSoulRefineWindow(self.wndDragonSoulRefine)
			self.wndDragonSoulRefine.SetInventoryWindows(self.wndInventory, self.wndDragonSoul)
			self.wndInventory.SetDragonSoulRefineWindow(self.wndDragonSoulRefine)

		if app.ENABLE_MOVE_CHANNEL:
			self.wndMoveChannel = uiMoveChannel.MoveChannelWindow()

		if app.ENABLE_WON_EXCHANGE_WINDOW:
			self.wndWonExchange = uiWonExchange.WonExchangeWindow()
			self.wndWonExchange.BindInterface(self)

		if app.__BL_OFFICIAL_LOOT_FILTER__:
			self.wndLootFilter = uilootingsystem.LootingSystem()

		if app.KYGN_CHEST_INFO:
			self.wndKygnChestInfo = uikygnchestinfo.KygnChestInfo()
			self.wndInventory.SetChestRewardWindow(self.wndKygnChestInfo)

		if app.ENABLE_BOT_CONTROL:
			self.wndBotControl = uibotcontrol.BotControlBoard()

		if getattr(app, "ENABLE_LUCKY_DRAW", 0):
			self.wndLuckyDraw = uiluckydraw.LuckyDrawWindow()
			self.wndLuckyDrawPromo = None		# tembel: ilk promo komutunda kurulur
			self.wndLuckyDrawIndicator = None	# tembel: ilk durum komutunda kurulur
		if getattr(app, "ENABLE_PLAYER_STATISTICS", 0):
			self.wndGeneralRanking = uigeneralranking.GeneralRankingWindow()
			# Minimap uzerindeki siralama butonu interface'e bu referansla ulasir
			self.wndMiniMap.interfaceClass = self

		# Karakter Gecisi butonu (ENABLE_CHAR_SWITCH_LINGER); kurulamazsa oyun butonsuz devam eder
		if uicharswitch:
			try:
				self.wndCharSwitch = uicharswitch.CharSwitchWindow()
			except Exception:
				self.wndCharSwitch = None
				import dbg
				dbg.TraceError("uicharswitch.CharSwitchWindow kurulamadi")

	def __MakeDialogs(self):
		self.dlgExchange = uiExchange.ExchangeDialog()
		self.dlgExchange.LoadDialog()
		self.dlgExchange.SetCenterPosition()
		self.dlgExchange.Hide()
		if app.ENABLE_INVENTORY_SLOT_MARKING:
			self.dlgExchange.BindInterface(self)
			self.dlgExchange.SetInven(self.wndInventory)
			self.wndInventory.BindWindow(self.dlgExchange)

		self.dlgPointReset = uiPointReset.PointResetDialog()
		self.dlgPointReset.LoadDialog()
		self.dlgPointReset.Hide()

		self.dlgShop = uiShop.ShopDialog()
		self.dlgShop.LoadDialog()
		self.dlgShop.Hide()
		if app.ENABLE_INVENTORY_SLOT_MARKING:
			self.dlgShop.BindInterface(self)
		if app.ENABLE_OFFLINE_SHOP:
			from _weakref import proxy
			self.dlgShop.interface = proxy(self)

		# Pazar Arama (ShopSearch) penceresi - ilk acilista (lazy) olusturulur.
		# Boylece uiscript/shopsearchwindow.py eksik olsa bile login etkilenmez.
		self.offlineShopSearch = None

		# IKASHOP global arama penceresi - ilk acilista (lazy) olusturulur.
		self.ikaShopSearch = None

		# "Pazarima Isinlan" geri sayim popup'i - ilk kullanimda (lazy) olusturulur
		self.shopWarpCountdownDlg = None

		if app.ENABLE_OFFLINE_SHOP:
			self.wndGiftBox = uigift.GiftDialog()
			self.wndGiftBox.Hide()

		self.dlgRestart = uiRestart.RestartDialog()
		self.dlgRestart.LoadDialog()
		self.dlgRestart.Hide()

		self.dlgSystem = uiSystem.SystemDialog()
		self.dlgSystem.LoadDialog()
		self.dlgSystem.SetOpenGmCallDialogEvent(ui.__mem_func__(self.OpenGmCallDialog))
		self.dlgSystem.BindInterface(self)
		self.dlgSystem.Hide()

		self.dlgPassword = uiSafebox.PasswordDialog()
		self.dlgPassword.Hide()

		self.hyperlinkItemTooltip = uiToolTip.HyperlinkItemToolTip()
		self.hyperlinkItemTooltip.Hide()

		if app.__BL_MULTI_LANGUAGE_PREMIUM__:	
			self.countryTooltip = uiToolTip.CountryToolTip()
			self.countryTooltip.Hide()

		self.tooltipItem = uiToolTip.ItemToolTip()
		self.tooltipItem.Hide()

		self.tooltipSkill = uiToolTip.SkillToolTip()
		self.tooltipSkill.Hide()

		self.privateShopBuilder = uiPrivateShopBuilder.PrivateShopBuilder()
		self.privateShopBuilder.Hide()
		if app.ENABLE_INVENTORY_SLOT_MARKING:
			self.privateShopBuilder.BindInterface(self)
			self.privateShopBuilder.SetInven(self.wndInventory)
			self.wndInventory.BindWindow(self.privateShopBuilder)

		self.dlgRefineNew = uiRefine.RefineDialogNew()
		self.dlgRefineNew.Hide()
		if app.ENABLE_INVENTORY_SLOT_MARKING:
			self.dlgRefineNew.SetInven(self.wndInventory)
			self.wndInventory.BindWindow(self.dlgRefineNew)

		if app.WJ_NEW_DROP_DIALOG:
			self.deleteitem = uiDeleteItem.DeleteItem()
			self.deleteitem.BindInterface(self)
			self.deleteitem.Hide()
			if self.wndInventory:
				self.wndInventory.SetDeleteItemDlg(self.deleteitem)

		if app.ENABLE_BULK_POTION_PANEL:
			self.wndBulkPotion = uiBulkPotion.BulkPotionWindow()
			self.wndBulkPotion.Hide()

		if app.ENABLE_GM_PLAYER_PANEL:
			self.wndGmPlayerPanel = uigmpanel.GmPlayerPanelWindow()
			self.wndGmPlayerPanel.Hide()

		if getattr(app, "ENABLE_WS_TOURNAMENT", 0):
			self.wndWSWatch = uiwswatch.WSWatchBoard()
			self.wndWSWatch.Hide()

		# FFA: pencereler server ffa_rank/ffa_warmup komutlari gelince kendini gosterir
		self.wndFFABoard = None
		self.wndFFAWarmup = None
		if uiffaboard:
			self.wndFFABoard = uiffaboard.FFABoardWindow()
			self.wndFFABoard.Hide()
			self.wndFFAWarmup = uiffaboard.FFAWarmupCounter()
			self.wndFFAWarmup.Hide()

		# Boss Hasar Siralamasi: pencere server boss_rank komutu gelince kendini gosterir
		self.wndBossRank = uibossrank.BossRankBoard()
		self.wndBossRank.Hide()

		# Kure Avi: pano server orb_start gelince kendini gosterir; kure alani dunya
		# efektlerini tutar (binary ENABLE_ORB_EVENT kapaliysa ikisi de kurulmaz)
		self.wndOrbBoard = None
		self.orbField = None
		if uiorbevent and getattr(app, "ENABLE_ORB_EVENT", 0):
			self.orbField = uiorbevent.OrbField()
			self.wndOrbBoard = uiorbevent.OrbBoard()
			self.wndOrbBoard.Hide()

	def __MakeHelpWindow(self):
		self.wndHelp = uiHelp.HelpWindow()
		self.wndHelp.LoadDialog()
		self.wndHelp.SetCloseEvent(ui.__mem_func__(self.CloseHelpWindow))
		self.wndHelp.Hide()

		if app.ENABLE_ITEM_SHOP_SYSTEM:
			self.ItemShop = uiItemShop.ItemShopWindow(self)
			self.ItemShop.LoadWindow()
			self.ItemShop.Close()
		else:
			self.ItemShop = None

	def __MakeTipBoard(self):
		self.tipBoard = uiTip.TipBoard()
		self.tipBoard.Hide()

		self.bigBoard = uiTip.BigBoard()
		self.bigBoard.Hide()

		self.centerNotifyBoard = uiTip.CenterNotifyBoard()
		self.centerNotifyBoard.Hide()

	def ShowCenterNotify(self, text):
		if self.centerNotifyBoard:
			self.centerNotifyBoard.ShowMessage(text)

	def UpdateCenterNotify(self):
		if self.centerNotifyBoard and self.centerNotifyBoard.IsShow():
			self.centerNotifyBoard.OnUpdate()

	def __MakeWebWindow(self):
		if constInfo.IN_GAME_SHOP_ENABLE:
			import uiWeb
			self.wndWeb = uiWeb.WebWindow()
			self.wndWeb.LoadWindow()
			self.wndWeb.Hide()

	if app.ENABLE_CUBE_RENEWAL:
		def __MakeCubeRenewal(self):
			self.wndCubeRenewal = uicuberenewal.CubeRenewalWindows()
			self.wndCubeRenewal.Hide()
			self.wndCubeRenewal.BindInterfaceClass(self)
			if self.wndInventory:
				self.wndInventory.SetCubeRenewalDlg(self.wndCubeRenewal)

	def __MakeCubeWindow(self):
		self.wndCube = uiCube.CubeWindow()
		self.wndCube.LoadWindow()
		self.wndCube.Hide()

	def __MakeCubeResultWindow(self):
		self.wndCubeResult = uiCube.CubeResultWindow()
		self.wndCubeResult.LoadWindow()
		self.wndCubeResult.Hide()

	if app.ENABLE_ACCE_COSTUME_SYSTEM:
		def __MakeAcceWindow(self):
			self.wndAcceCombine = uiacce.CombineWindow()
			self.wndAcceCombine.LoadWindow()
			self.wndAcceCombine.Hide()

			self.wndAcceAbsorption = uiacce.AbsorbWindow()
			self.wndAcceAbsorption.LoadWindow()
			self.wndAcceAbsorption.Hide()

			if self.wndInventory:
				self.wndInventory.SetAcceWindow(self.wndAcceCombine, self.wndAcceAbsorption)

	# ACCESSORY_REFINE_ADD_METIN_STONE
	def __MakeItemSelectWindow(self):
		self.wndItemSelect = uiSelectItem.SelectItemWindow()
		self.wndItemSelect.Hide()
	# END_OF_ACCESSORY_REFINE_ADD_METIN_STONE

	def MakeInterface(self):
		self.__MakeMessengerWindow()
		self.__MakeGuildWindow()
		self.__MakeChatWindow()
		self.__MakeParty()
		self.__MakeWindows()
		self.__MakeDialogs()

		self.__MakeUICurtain()
		self.__MakeTaskBar()
		self.__MakeGameButtonWindow()
		self.__MakeHelpWindow()
		self.__MakeTipBoard()
		self.__MakeWebWindow()
		self.__MakeCubeWindow()
		self.__MakeCubeResultWindow()
		if app.ENABLE_ACCE_COSTUME_SYSTEM:
			self.__MakeAcceWindow()
		if app.ENABLE_CUBE_RENEWAL:
			self.__MakeCubeRenewal()
		if app.ENABLE_CHARACTER_CHEST:
			self.wndCharacterChestPack = uicharacterchest.CharacterChestPackDialog()
			self.wndCharacterChestUnpack = uicharacterchest.CharacterChestUnpackDialog()
			self.wndCharacterChestPreview = uicharacterchest.CharacterChestPreviewDialog()
			if self.tooltipItem:
				self.wndCharacterChestPreview.SetItemToolTip(self.tooltipItem)
		if app.ENABLE_GIFT_SEND_SYSTEM:
			self.wndGiftSend = uigiftsend.GiftSendDialog()
			self.wndGiftRank = uigiftrank.GiftRankDialog()
			self.wndGiftSend.SetRankOpenEvent(ui.__mem_func__(self.ToggleGiftRankWindow))
		# ACCESSORY_REFINE_ADD_METIN_STONE
		self.__MakeItemSelectWindow()
		# END_OF_ACCESSORY_REFINE_ADD_METIN_STONE

		self.questButtonList = []
		self.whisperButtonList = []
		self.whisperDialogDict = {}
		self.privateShopAdvertisementBoardDict = {}

		self.wndInventory.SetItemToolTip(self.tooltipItem)
		if app.ENABLE_DRAGON_SOUL_SYSTEM:
			self.wndDragonSoul.SetItemToolTip(self.tooltipItem)
			self.wndDragonSoulRefine.SetItemToolTip(self.tooltipItem)
		self.wndSafebox.SetItemToolTip(self.tooltipItem)
		self.wndCube.SetItemToolTip(self.tooltipItem)
		self.wndCubeResult.SetItemToolTip(self.tooltipItem)

		if app.ENABLE_ACCE_COSTUME_SYSTEM:
			self.wndAcceCombine.SetItemToolTip(self.tooltipItem)
			self.wndAcceAbsorption.SetItemToolTip(self.tooltipItem)

		if app.KYGN_CHEST_INFO and self.wndKygnChestInfo:
			self.wndKygnChestInfo.SetItemToolTip(self.tooltipItem)

		if getattr(app, "ENABLE_LUCKY_DRAW", 0):
			if self.wndLuckyDraw:
				self.wndLuckyDraw.SetItemToolTip(self.tooltipItem)

		if app.WJ_NEW_DROP_DIALOG:
			self.deleteitem.SetItemToolTip(self.tooltipItem)

		if app.ENABLE_BULK_POTION_PANEL and self.wndBulkPotion:
			self.wndBulkPotion.SetItemToolTip(self.tooltipItem)

		# ITEM_MALL
		self.wndMall.SetItemToolTip(self.tooltipItem)
		# END_OF_ITEM_MALL

		self.wndCharacter.SetSkillToolTip(self.tooltipSkill)
		self.wndTaskBar.SetItemToolTip(self.tooltipItem)
		self.wndTaskBar.SetSkillToolTip(self.tooltipSkill)
		self.wndGuild.SetSkillToolTip(self.tooltipSkill)

		# ACCESSORY_REFINE_ADD_METIN_STONE
		self.wndItemSelect.SetItemToolTip(self.tooltipItem)
		# END_OF_ACCESSORY_REFINE_ADD_METIN_STONE

		self.dlgShop.SetItemToolTip(self.tooltipItem)
		self.dlgExchange.SetItemToolTip(self.tooltipItem)
		self.privateShopBuilder.SetItemToolTip(self.tooltipItem)

		if app.ENABLE_ITEM_SHOP_SYSTEM:
			self.ItemShop.SetItemToolTip(self.tooltipItem)

		self.__InitWhisper()
		self.DRAGON_SOUL_IS_QUALIFIED = True if app.ENABLE_NO_DSS_QUALIFICATION else False

	def MakeHyperlinkTooltip(self, hyperlink):
		tokens = hyperlink.split(":")
		if tokens and len(tokens):
			type = tokens[0]
			if "item" == type:
				self.hyperlinkItemTooltip.SetHyperlinkItem(tokens)
			elif app.ENABLE_WIKI and type == "wiki":
				self.MakeWiki()
				self.wndWiki.RunHistoryArgument(str(tokens[1]))
				self.wndWiki.Open()

	## Make Windows & Dialogs
	################################

	def Close(self):
		if app.__GEM_SHOP__:
			if self.wndGemConvertShop:
				self.wndGemConvertShop.Destroy()
				self.wndGemConvertShop=None
			if self.wndGemShop:
				self.wndGemShop.Destroy()
				self.wndGemShop=None
		if app.ENABLE_WIKI:
			if self.wndWiki:
				self.wndWiki.Close()
				self.wndWiki.Destroy()
				self.wndWiki=None
		if app.ENABLE_OFFLINE_SHOP:
			if self.wndGiftBox:
				self.wndGiftBox.Destroy()
				self.wndGiftBox = None
		if self.dlgWhisperWithoutTarget:
			self.dlgWhisperWithoutTarget.Destroy()
			del self.dlgWhisperWithoutTarget

		if self.dlgGmCall:
			self._DestroyGmCallDialog()

		if uiQuest.QuestDialog.__dict__.has_key("QuestCurtain"):
			uiQuest.QuestDialog.QuestCurtain.Close()
			del uiQuest.QuestDialog.QuestCurtain #@fixme016 it's recreated only if it's deleted from scope

		if self.wndQuestWindow:
			for key, eachQuestWindow in self.wndQuestWindow.items():
				eachQuestWindow.nextCurtainMode = -1
				eachQuestWindow.CloseSelf()
				eachQuestWindow = None
		self.wndQuestWindow = {}

		if self.wndChat:
			self.wndChat.Destroy()

		if self.wndTaskBar:
			self.wndTaskBar.Destroy()

		if self.wndExpandedTaskBar:
			self.wndExpandedTaskBar.Destroy()

		if self.wndEnergyBar:
			self.wndEnergyBar.Destroy()

		if self.wndCharacter:
			self.wndCharacter.Destroy()

		if app.ENABLE_ATTRIBUTE_LIST and self.wndAttributeList:
			self.wndAttributeList.Destroy()

		if self.wndInventory:
			self.wndInventory.Destroy()

		if self.wndDragonSoul:
			self.wndDragonSoul.Destroy()

		if self.wndDragonSoulRefine:
			self.wndDragonSoulRefine.Destroy()

		if app.ENABLE_CUBE_RENEWAL:
			if self.wndCubeRenewal:
				self.wndCubeRenewal.Hide()
				self.wndCubeRenewal.Destroy()
				self.wndCubeRenewal = None
				del self.wndCubeRenewal

		if app.ENABLE_CHARACTER_CHEST:
			if self.wndCharacterChestPack:
				self.wndCharacterChestPack.Destroy()
				self.wndCharacterChestPack = None
			if self.wndCharacterChestUnpack:
				self.wndCharacterChestUnpack.Destroy()
				self.wndCharacterChestUnpack = None
			if self.wndCharacterChestPreview:
				self.wndCharacterChestPreview.Destroy()
				self.wndCharacterChestPreview = None

		if app.ENABLE_GIFT_SEND_SYSTEM:
			if self.wndGiftSend:
				self.wndGiftSend.Destroy()
				self.wndGiftSend = None
			if self.wndGiftRank:
				self.wndGiftRank.Destroy()
				self.wndGiftRank = None

		if app.ENABLE_ITEM_SHOP_SYSTEM:
			if self.ItemShop:
				self.ItemShop.Close()
				self.ItemShop.Destroy()
				self.ItemShop = None
				del self.ItemShop

		if self.dlgExchange:
			self.dlgExchange.Destroy()

		if self.dlgPointReset:
			self.dlgPointReset.Destroy()

		if self.dlgShop:
			self.dlgShop.Destroy()

		if self.offlineShopSearch:
			self.offlineShopSearch.Destroy()

		if self.ikaShopSearch:
			self.ikaShopSearch.Destroy()
			self.ikaShopSearch = None

		if self.dlgRestart:
			self.dlgRestart.Destroy()

		if self.dlgSystem:
			self.dlgSystem.Destroy()

		if self.dlgPassword:
			self.dlgPassword.Destroy()

		if self.wndMiniMap:
			self.wndMiniMap.Destroy()

		if self.wndSafebox:
			self.wndSafebox.Destroy()

		if app.WJ_NEW_DROP_DIALOG:
			if self.deleteitem:
				self.deleteitem.Hide()
				self.deleteitem.Destroy()
				self.deleteitem = None
				del self.deleteitem

		if app.ENABLE_BULK_POTION_PANEL:
			if self.wndBulkPotion:
				self.wndBulkPotion.Hide()
				self.wndBulkPotion.Destroy()
				self.wndBulkPotion = None

		if app.ENABLE_GM_PLAYER_PANEL:
			if self.wndGmPlayerPanel:
				self.wndGmPlayerPanel.Hide()
				self.wndGmPlayerPanel.Destroy()
				self.wndGmPlayerPanel = None

		if getattr(app, "ENABLE_WS_TOURNAMENT", 0):
			for wndName in ("wndWSWatch",):
				wnd = getattr(self, wndName, None)
				if wnd:
					wnd.Hide()
					wnd.Destroy()
					setattr(self, wndName, None)

		# Kure Avi: dunya efektleri select fazina donuste motor tarafindan silinmez - elle temizle
		orbField = getattr(self, "orbField", None)
		if orbField:
			orbField.Clear()
			orbField.Destroy()
			self.orbField = None

		for wndName in ("wndFFABoard", "wndFFAWarmup", "wndBossRank", "wndOrbBoard"):
			wnd = getattr(self, wndName, None)
			if wnd:
				wnd.Hide()
				wnd.Destroy()
				setattr(self, wndName, None)

		wnd = getattr(self, "wndGeneralRanking", None)
		if wnd:
			wnd.Hide()
			wnd.Destroy()
			self.wndGeneralRanking = None

		if self.wndWeb:
			self.wndWeb.Destroy()
			self.wndWeb = None

		if self.wndMall:
			self.wndMall.Destroy()

		if self.wndParty:
			self.wndParty.Destroy()

		if self.wndHelp:
			self.wndHelp.Destroy()

		if self.wndCube:
			self.wndCube.Destroy()

		if app.ENABLE_ACCE_COSTUME_SYSTEM and self.wndAcceCombine:
			self.wndAcceCombine.Destroy()

		if app.ENABLE_ACCE_COSTUME_SYSTEM and self.wndAcceAbsorption:
			self.wndAcceAbsorption.Destroy()

		if app.ENABLE_MOVE_CHANNEL and self.wndMoveChannel:
			self.wndMoveChannel.Destroy()
			self.wndMoveChannel = None

		# Karakter Gecisi butonu (ENABLE_CHAR_SWITCH_LINGER)
		if self.wndCharSwitch:
			self.wndCharSwitch.Destroy()
			self.wndCharSwitch = None

		if app.ENABLE_OFFLINE_SHOP and getattr(self, "shopWarpCountdownDlg", None):
			self.shopWarpCountdownDlg.Destroy()
			self.shopWarpCountdownDlg = None

		if app.ENABLE_WON_EXCHANGE_WINDOW:
			self.wndWonExchange.Destroy()
			self.wndWonExchange = None

		if app.KYGN_CHEST_INFO and self.wndKygnChestInfo:
			self.wndKygnChestInfo.Close()

		if self.wndCubeResult:
			self.wndCubeResult.Destroy()

		if self.wndMessenger:
			self.wndMessenger.Destroy()

		if self.wndGuild:
			self.wndGuild.Destroy()

		if self.privateShopBuilder:
			self.privateShopBuilder.Destroy()

		if self.dlgRefineNew:
			self.dlgRefineNew.Destroy()

		if self.wndGuildBuilding:
			self.wndGuildBuilding.Destroy()

		if self.dlgGmCall:
			self._DestroyGmCallDialog()

		if self.wndGameButton:
			self.wndGameButton.Destroy()

		# ITEM_MALL
		if self.mallPageDlg:
			self.mallPageDlg.Destroy()
		# END_OF_ITEM_MALL

		# ACCESSORY_REFINE_ADD_METIN_STONE
		if self.wndItemSelect:
			self.wndItemSelect.Destroy()
		# END_OF_ACCESSORY_REFINE_ADD_METIN_STONE

		if app.ENABLE_BOT_CONTROL:
			if self.wndBotControl:
				self.wndBotControl.Destroy()

		if getattr(app, "ENABLE_LUCKY_DRAW", 0):
			if self.wndLuckyDraw:
				self.wndLuckyDraw.Destroy()
			if self.wndLuckyDrawPromo:
				self.wndLuckyDrawPromo.Destroy()
			if self.wndLuckyDrawIndicator:
				self.wndLuckyDrawIndicator.Destroy()

		self.wndChatLog.Destroy()
		for btn in self.questButtonList:
			btn.SetEvent(0)
		for btn in self.whisperButtonList:
			btn.SetEvent(0)
		for dlg in self.whisperDialogDict.itervalues():
			dlg.Destroy()
		for brd in self.guildScoreBoardDict.itervalues():
			brd.Destroy()
		for dlg in self.equipmentDialogDict.itervalues():
			dlg.Destroy()

		# ITEM_MALL
		del self.mallPageDlg
		# END_OF_ITEM_MALL

		del self.wndGuild
		del self.wndMessenger
		del self.wndUICurtain
		del self.wndChat
		del self.wndTaskBar
		if self.wndExpandedTaskBar:
			del self.wndExpandedTaskBar
		del self.wndEnergyBar
		del self.wndCharacter
		if app.ENABLE_ATTRIBUTE_LIST:
			del self.wndAttributeList
		del self.wndInventory
		if self.wndDragonSoul:
			del self.wndDragonSoul
		if self.wndDragonSoulRefine:
			del self.wndDragonSoulRefine
		if app.KYGN_CHEST_INFO and self.wndKygnChestInfo:
			del self.wndKygnChestInfo
		del self.dlgExchange
		del self.dlgPointReset
		del self.dlgShop
		del self.offlineShopSearch
		del self.ikaShopSearch
		del self.dlgRestart
		del self.dlgSystem
		del self.dlgPassword
		del self.hyperlinkItemTooltip
		if app.__BL_MULTI_LANGUAGE_PREMIUM__:
			del self.countryTooltip
		del self.tooltipItem
		del self.tooltipSkill
		del self.wndMiniMap
		del self.wndSafebox
		del self.wndMall
		del self.wndParty
		del self.wndHelp
		del self.wndCube
		del self.wndCubeResult
		del self.privateShopBuilder
		del self.inputDialog
		del self.dlgGmCall
		del self.wndChatLog
		del self.dlgRefineNew
		del self.wndGuildBuilding
		del self.wndGameButton
		del self.tipBoard
		del self.bigBoard
		del self.centerNotifyBoard
		del self.wndItemSelect

		if app.ENABLE_BOT_CONTROL:
			del self.wndBotControl

		if getattr(app, "ENABLE_LUCKY_DRAW", 0):
			del self.wndLuckyDraw
			del self.wndLuckyDrawPromo
			del self.wndLuckyDrawIndicator

		if app.ENABLE_ACCE_COSTUME_SYSTEM:
			del self.wndAcceCombine
			del self.wndAcceAbsorption

		if app.__BL_OFFICIAL_LOOT_FILTER__:
			if self.wndLootFilter:
				del self.wndLootFilter

		if app.ENABLE_EXCHANGE_LOG:
			if self.wndExchangeLog:
				self.wndExchangeLog.Close()
				self.wndExchangeLog.Destroy()
				self.wndExchangeLog = None

		self.questButtonList = []
		self.whisperButtonList = []
		self.whisperDialogDict = {}
		self.privateShopAdvertisementBoardDict = {}
		self.guildScoreBoardDict = {}
		self.equipmentDialogDict = {}

		uiChat.DestroyChatInputSetWindow()

	## Skill
	def OnUseSkill(self, slotIndex, coolTime):
		self.wndCharacter.OnUseSkill(slotIndex, coolTime)
		self.wndTaskBar.OnUseSkill(slotIndex, coolTime)
		self.wndGuild.OnUseSkill(slotIndex, coolTime)

	def OnActivateSkill(self, slotIndex):
		self.wndCharacter.OnActivateSkill(slotIndex)
		self.wndTaskBar.OnActivateSkill(slotIndex)

	def OnDeactivateSkill(self, slotIndex):
		self.wndCharacter.OnDeactivateSkill(slotIndex)
		self.wndTaskBar.OnDeactivateSkill(slotIndex)

	def OnChangeCurrentSkill(self, skillSlotNumber):
		self.wndTaskBar.OnChangeCurrentSkill(skillSlotNumber)

	def SelectMouseButtonEvent(self, dir, event):
		self.wndTaskBar.SelectMouseButtonEvent(dir, event)

	## Refresh
	def RefreshAlignment(self):
		self.wndCharacter.RefreshAlignment()

	def RefreshStatus(self):
		self.wndTaskBar.RefreshStatus()
		self.wndCharacter.RefreshStatus()
		self.wndInventory.RefreshStatus()
		if app.ENABLE_ATTRIBUTE_LIST and self.wndAttributeList:
			self.wndAttributeList.RefreshStatus()
		if self.wndEnergyBar:
			self.wndEnergyBar.RefreshStatus()
		if app.ENABLE_DRAGON_SOUL_SYSTEM:
			self.wndDragonSoul.RefreshStatus()

	def RefreshStamina(self):
		self.wndTaskBar.RefreshStamina()

	def RefreshSkill(self):
		self.wndCharacter.RefreshSkill()
		self.wndTaskBar.RefreshSkill()

	def RefreshInventory(self):
		self.wndTaskBar.RefreshQuickSlot()
		self.wndInventory.RefreshItemSlot()
		if app.ENABLE_DRAGON_SOUL_SYSTEM:
			self.wndDragonSoul.RefreshItemSlot()
		if app.ENABLE_BULK_POTION_PANEL:
			self.RefreshBulkPotionPanel()
		if app.KYGN_CHEST_INFO and self.wndKygnChestInfo:
			self.wndKygnChestInfo.CheckChestPos()
		
		if app.__GEM_SHOP__:
			self.RefreshGemConvert(False)
			self.RefreshGem(False)

	def RefreshCharacter(self):
		self.wndCharacter.RefreshCharacter()
		self.wndTaskBar.RefreshQuickSlot()

	def RefreshQuest(self):
		self.wndCharacter.RefreshQuest()

	def RefreshSafebox(self):
		self.wndSafebox.RefreshSafebox()

	## Safe Trade
	def __EnsureSafeTradeDepot(self):
		if not self.safeTradeWindow:
			self.safeTradeWindow = uisafetrade.SafeTradeWindow()
			if self.tooltipItem:
				self.safeTradeWindow.SetItemToolTip(self.tooltipItem)

	def __EnsureSafeTradeList(self):
		if not self.safeTradeListWindow:
			self.safeTradeListWindow = uisafetradelist.SafeTradeListWindow(self)

	def OpenSafeTradeWindow(self, tradeID):
		self.__EnsureSafeTradeDepot()
		self.safeTradeWindow.OpenForCreate(tradeID)

	def OpenSafeTradeClaimWindow(self, tradeID):
		self.__EnsureSafeTradeDepot()
		self.safeTradeWindow.OpenForClaim(tradeID)

	def OpenSafeTradeConfirmWindow(self, tradeID):
		self.__EnsureSafeTradeDepot()
		self.safeTradeWindow.OpenForConfirm(tradeID)

	def OpenSafeTradePreviewWindow(self, tradeID):
		self.__EnsureSafeTradeDepot()
		self.safeTradeWindow.OpenForPreview(tradeID)

	def RefreshSafeTrade(self):
		if self.safeTradeWindow:
			self.safeTradeWindow.RefreshItems()

	def SafeTradeStatus(self, status):
		if self.safeTradeWindow:
			self.safeTradeWindow.SetStatus(status)

	def CloseSafeTradeWindow(self):
		if self.safeTradeWindow:
			self.safeTradeWindow.CloseFromServer()

	def OpenSafeTradeListWindow(self, outgoing):
		self.__EnsureSafeTradeList()
		self.safeTradeListWindow.Open(outgoing)

	def SafeTradeText(self, code):
		import chat
		import localeInfo
		msgs = {
			1 : localeInfo.SAFETRADE_NO_SPACE,
			2 : localeInfo.SAFETRADE_CLAIMED_OK,
			3 : localeInfo.SAFETRADE_ALREADY,
			4 : localeInfo.SAFETRADE_CONFIRMED,
			5 : localeInfo.SAFETRADE_EMPTY_LIST,
			6 : localeInfo.SAFETRADE_TOO_MANY,
		}
		if code in msgs:
			chat.AppendChat(chat.CHAT_TYPE_INFO, msgs[code])
		# CLAIMED_OK (2): itemler teslim edildi -> depo + "bana gelen ticaretler"
		# liste penceresini de temizle/kapat (SUBGC_CLOSE C++ handler eski binary'de
		# yoksa diye yedek yol).
		if code == 2:
			if self.safeTradeWindow:
				self.safeTradeWindow.CloseFromServer()
			if self.safeTradeListWindow:
				self.safeTradeListWindow.OnClose()

	# ITEM_MALL
	def RefreshMall(self):
		self.wndMall.RefreshMall()

	def OpenItemMall(self):
		if not self.mallPageDlg:
			self.mallPageDlg = uiShop.MallPageDialog()

		self.mallPageDlg.Open()
	# END_OF_ITEM_MALL

	def RefreshMessenger(self):
		self.wndMessenger.RefreshMessenger()

	def RefreshGuildInfoPage(self):
		self.wndGuild.RefreshGuildInfoPage()

	def RefreshGuildBoardPage(self):
		self.wndGuild.RefreshGuildBoardPage()

	def RefreshGuildMemberPage(self):
		self.wndGuild.RefreshGuildMemberPage()

	def RefreshGuildMemberPageGradeComboBox(self):
		self.wndGuild.RefreshGuildMemberPageGradeComboBox()

	def RefreshGuildSkillPage(self):
		self.wndGuild.RefreshGuildSkillPage()

	def RefreshGuildGradePage(self):
		self.wndGuild.RefreshGuildGradePage()

	def DeleteGuild(self):
		self.wndMessenger.ClearGuildMember()
		self.wndGuild.DeleteGuild()

	def OnBlockMode(self, mode):
		self.dlgSystem.OnBlockMode(mode)

	## Calling Functions
	# PointReset
	def OpenPointResetDialog(self):
		self.dlgPointReset.Show()
		self.dlgPointReset.SetTop()

	def ClosePointResetDialog(self):
		self.dlgPointReset.Close()

	# Shop
	if app.ENABLE_OFFLINE_SHOP:
		def OpenShopDialog(self, vid, isMyShop = 0):
			self.wndInventory.Show()
			self.wndInventory.SetTop()
			self.dlgShop.Open(vid, isMyShop)
			self.dlgShop.SetTop()
	else:
		def OpenShopDialog(self, vid):
			self.wndInventory.Show()
			self.wndInventory.SetTop()
			self.dlgShop.Open(vid)
			self.dlgShop.SetTop()

	def CloseShopDialog(self):
		self.dlgShop.Close()

	def RefreshShopDialog(self):
		self.dlgShop.Refresh()

	if app.ENABLE_OFFLINE_SHOP:
		# Hediye kutusu (offline pazar geliri / satilmayan itemler)
		def ShowGift(self):
			if self.wndGiftBox:
				self.wndGiftBox.Open()

		def OpenGift(self):
			if self.wndGiftBox:
				self.wndGiftBox.Open()

		def ClearGift(self):
			if self.wndGiftBox:
				self.wndGiftBox.Clear()
				self.wndGiftBox.Refresh()

		# Offline dukkan duzenleme
		def OfflineShopEditStart(self):
			if self.dlgShop:
				self.dlgShop.StartEditMode()

		def OfflineShopEditStartRemote(self):
			if self.dlgShop:
				self.dlgShop.StartEditMode(True)

		def OfflineShopTooFar(self):
			self.wndPopupDialog = uiCommon.PopupDialog()
			self.wndPopupDialog.SetText("Dukkana yaklas.")
			self.wndPopupDialog.Open()

		# "Pazarima Isinlan": server geri sayimi basladiginda popup ac, iptal komutunda kapat
		def OfflineShopWarpCountdown(self, sec):
			if not self.shopWarpCountdownDlg:
				self.shopWarpCountdownDlg = uiShop.ShopWarpCountdownDialog()
			self.shopWarpCountdownDlg.Open(sec)

		def OfflineShopWarpCancel(self):
			if self.shopWarpCountdownDlg:
				self.shopWarpCountdownDlg.Close()

	## Quest
	def OpenCharacterWindowQuestPage(self):
		self.wndCharacter.Show()
		self.wndCharacter.SetState("QUEST")

	def OpenQuestWindow(self, skin, idx):

		wnds = ()

		q = uiQuest.QuestDialog(skin, idx)
		q.SetWindowName("QuestWindow" + str(idx))
		q.Show()
		if skin:
			q.Lock()
			wnds = self.__HideWindows()

			# UNKNOWN_UPDATE
			q.AddOnDoneEvent(lambda tmp_self, args=wnds: self.__ShowWindows(args))
			# END_OF_UNKNOWN_UPDATE

		if skin:
			q.AddOnCloseEvent(q.Unlock)
		q.AddOnCloseEvent(lambda key = self.wndQuestWindowNewKey:ui.__mem_func__(self.RemoveQuestDialog)(key))
		self.wndQuestWindow[self.wndQuestWindowNewKey] = q

		self.wndQuestWindowNewKey = self.wndQuestWindowNewKey + 1

		# END_OF_UNKNOWN_UPDATE

	def RemoveQuestDialog(self, key):
		del self.wndQuestWindow[key]

	## Exchange
	def StartExchange(self):
		# NOT: burada EXCHANGE_RESET_SLOTS cagrilmaz; GC_START, ilk item'in GC_ITEM_ADD'inden
		# once gelir ve surukleyerek baslatmada kaydedilen slotu silerdi. Temizlik EndExchange'te.
		self.dlgExchange.OpenDialog()
		self.dlgExchange.Refresh()
		if constInfo.ENABLE_EXCHANGE_ITEM_HIGHLIGHT and self.wndInventory:
			self.wndInventory.RefreshBagSlotWindow()

	def EndExchange(self):
		self.dlgExchange.CloseDialog()
		if constInfo.ENABLE_EXCHANGE_ITEM_HIGHLIGHT:
			constInfo.EXCHANGE_RESET_SLOTS()
			if self.wndInventory:
				self.wndInventory.RefreshBagSlotWindow()

	def RefreshExchange(self):
		self.dlgExchange.Refresh()
		if constInfo.ENABLE_EXCHANGE_ITEM_HIGHLIGHT and self.wndInventory:
			self.wndInventory.RefreshBagSlotWindow()

	if app.ENABLE_INVENTORY_SLOT_MARKING:
		def CantTradableItemExchange(self, dstSlotIndex, srcSlotIndex):
			self.dlgExchange.CantTradableItem(dstSlotIndex, srcSlotIndex)

	## Party
	def AddPartyMember(self, pid, name):
		self.wndParty.AddPartyMember(pid, name)

		self.__ArrangeQuestButton()

	def UpdatePartyMemberInfo(self, pid):
		self.wndParty.UpdatePartyMemberInfo(pid)

	def RemovePartyMember(self, pid):
		self.wndParty.RemovePartyMember(pid)

		self.__ArrangeQuestButton()

	def LinkPartyMember(self, pid, vid):
		self.wndParty.LinkPartyMember(pid, vid)

	def UnlinkPartyMember(self, pid):
		self.wndParty.UnlinkPartyMember(pid)

	def UnlinkAllPartyMember(self):
		self.wndParty.UnlinkAllPartyMember()

	def ExitParty(self):
		self.wndParty.ExitParty()

		self.__ArrangeQuestButton()

	def PartyHealReady(self):
		self.wndParty.PartyHealReady()

	def ChangePartyParameter(self, distributionMode):
		self.wndParty.ChangePartyParameter(distributionMode)

	if app.__BL_OFFICIAL_LOOT_FILTER__:
		def OpenLootingSystemWindow(self):
			if self.wndLootFilter:
				self.wndLootFilter.Open()

	## Safebox
	def AskSafeboxPassword(self):
		if self.wndSafebox.IsShow():
			return

		# SAFEBOX_PASSWORD
		self.dlgPassword.SetTitle(localeInfo.PASSWORD_TITLE)
		self.dlgPassword.SetSendMessage("/safebox_password ")
		# END_OF_SAFEBOX_PASSWORD

		self.dlgPassword.ShowDialog()

	def OpenSafeboxWindow(self, size):
		self.dlgPassword.CloseDialog()
		self.wndSafebox.ShowWindow(size)

	def RefreshSafeboxMoney(self):
		self.wndSafebox.RefreshSafeboxMoney()

	def CommandCloseSafebox(self):
		self.wndSafebox.CommandCloseSafebox()

	# ITEM_MALL
	def AskMallPassword(self):
		if self.wndMall.IsShow():
			return
		self.dlgPassword.SetTitle(localeInfo.MALL_PASSWORD_TITLE)
		self.dlgPassword.SetSendMessage("/mall_password ")
		self.dlgPassword.ShowDialog()

	def OpenMallWindow(self, size):
		self.dlgPassword.CloseDialog()
		self.wndMall.ShowWindow(size)

	def CommandCloseMall(self):
		self.wndMall.CommandCloseMall()
	# END_OF_ITEM_MALL

	## Guild
	def OnStartGuildWar(self, guildSelf, guildOpp):
		self.wndGuild.OnStartGuildWar(guildSelf, guildOpp)

		guildWarScoreBoard = uiGuild.GuildWarScoreBoard()
		guildWarScoreBoard.Open(guildSelf, guildOpp)
		guildWarScoreBoard.Show()
		self.guildScoreBoardDict[uiGuild.GetGVGKey(guildSelf, guildOpp)] = guildWarScoreBoard

	def OnEndGuildWar(self, guildSelf, guildOpp):
		self.wndGuild.OnEndGuildWar(guildSelf, guildOpp)

		key = uiGuild.GetGVGKey(guildSelf, guildOpp)

		if not self.guildScoreBoardDict.has_key(key):
			return

		self.guildScoreBoardDict[key].Destroy()
		del self.guildScoreBoardDict[key]

	# GUILDWAR_MEMBER_COUNT
	def UpdateMemberCount(self, gulidID1, memberCount1, guildID2, memberCount2):
		key = uiGuild.GetGVGKey(gulidID1, guildID2)

		if not self.guildScoreBoardDict.has_key(key):
			return

		self.guildScoreBoardDict[key].UpdateMemberCount(gulidID1, memberCount1, guildID2, memberCount2)
	# END_OF_GUILDWAR_MEMBER_COUNT

	def OnRecvGuildWarPoint(self, gainGuildID, opponentGuildID, point):
		key = uiGuild.GetGVGKey(gainGuildID, opponentGuildID)
		if not self.guildScoreBoardDict.has_key(key):
			return

		guildBoard = self.guildScoreBoardDict[key]
		guildBoard.SetScore(gainGuildID, opponentGuildID, point)

	## PK Mode
	def OnChangePKMode(self):
		self.wndCharacter.RefreshAlignment()
		self.dlgSystem.OnChangePKMode()

	if app.ENABLE_REFINE_RENEWAL:
		def CheckRefineDialog(self, isFail):
			self.dlgRefineNew.CheckRefine(isFail)

	## Refine
	def OpenRefineDialog(self, targetItemPos, nextGradeItemVnum, cost, prob, type):
		self.dlgRefineNew.Open(targetItemPos, nextGradeItemVnum, cost, prob, type)

	def AppendMaterialToRefineDialog(self, vnum, count):
		self.dlgRefineNew.AppendMaterial(vnum, count)

	## Show & Hide
	def ShowDefaultWindows(self):
		self.wndTaskBar.Show()
		self.wndMiniMap.Show()
		self.wndMiniMap.ShowMiniMap()
		if self.wndEnergyBar:
			self.wndEnergyBar.Show()
		# Karakter Gecisi butonu (ENABLE_CHAR_SWITCH_LINGER)
		if self.wndCharSwitch:
			self.wndCharSwitch.Open()

	def ShowAllWindows(self):
		self.wndTaskBar.Show()
		self.wndCharacter.Show()
		self.wndInventory.Show()
		if app.ENABLE_DRAGON_SOUL_SYSTEM:
			self.wndDragonSoul.Show()
			self.wndDragonSoulRefine.Show()
		self.wndChat.Show()
		self.wndMiniMap.Show()
		if self.wndEnergyBar:
			self.wndEnergyBar.Show()
		if self.wndExpandedTaskBar:
			self.wndExpandedTaskBar.Show()
			self.wndExpandedTaskBar.SetTop()

	def HideAllWindows(self):
		if self.wndTaskBar:
			self.wndTaskBar.Hide()

		if self.wndEnergyBar:
			self.wndEnergyBar.Hide()

		if self.wndCharacter:
			self.wndCharacter.Hide()

		if app.ENABLE_ATTRIBUTE_LIST and self.wndAttributeList:
			self.wndAttributeList.Hide()

		if self.wndInventory:
			self.wndInventory.Hide()

		if app.ENABLE_DRAGON_SOUL_SYSTEM:
			self.wndDragonSoul.Hide()
			self.wndDragonSoulRefine.Hide()

		if self.wndChat:
			self.wndChat.Hide()

		if self.wndMiniMap:
			self.wndMiniMap.Hide()

		if self.wndMessenger:
			self.wndMessenger.Hide()

		if self.wndGuild:
			self.wndGuild.Hide()

		if self.wndExpandedTaskBar:
			self.wndExpandedTaskBar.Hide()

		if app.ENABLE_MOVE_CHANNEL and self.wndMoveChannel:
			self.wndMoveChannel.Hide()

		# Karakter Gecisi butonu (ENABLE_CHAR_SWITCH_LINGER)
		if self.wndCharSwitch:
			self.wndCharSwitch.Hide()

		if app.ENABLE_WON_EXCHANGE_WINDOW:
			self.wndWonExchange.Hide()

		if app.ENABLE_BOT_CONTROL:
			if self.wndBotControl:
				self.wndBotControl.Hide()

		if getattr(app, "ENABLE_LUCKY_DRAW", 0):
			if self.wndLuckyDraw:
				self.wndLuckyDraw.Hide()
			if self.wndLuckyDrawPromo:
				self.wndLuckyDrawPromo.Hide()
			if self.wndLuckyDrawIndicator:
				self.wndLuckyDrawIndicator.Hide()
		if getattr(self, "wndGeneralRanking", None):
			self.wndGeneralRanking.Hide()

	def ShowMouseImage(self):
		self.wndTaskBar.ShowMouseImage()

	def HideMouseImage(self):
		self.wndTaskBar.HideMouseImage()

	def ToggleChat(self):
		if True == self.wndChat.IsEditMode():
			self.wndChat.CloseChat()
		else:
			if self.wndWeb and self.wndWeb.IsShow():
				pass
			else:
				self.wndChat.OpenChat()

	def IsOpenChat(self):
		return self.wndChat.IsEditMode()

	def SetChatFocus(self):
		self.wndChat.SetChatFocus()

	def OpenRestartDialog(self):
		self.dlgRestart.OpenDialog()
		self.dlgRestart.SetTop()

	def CloseRestartDialog(self):
		self.dlgRestart.Close()

	def ToggleSystemDialog(self):
		if False == self.dlgSystem.IsShow():
			self.dlgSystem.OpenDialog()
			self.dlgSystem.SetTop()
		else:
			self.dlgSystem.Close()

	def OpenSystemDialog(self):
		self.dlgSystem.OpenDialog()
		self.dlgSystem.SetTop()

	def ToggleMessenger(self):
		if self.wndMessenger.IsShow():
			self.wndMessenger.Hide()
		else:
			self.wndMessenger.SetTop()
			self.wndMessenger.Show()

	def ToggleMiniMap(self):
		if app.IsPressed(app.DIK_LSHIFT) or app.IsPressed(app.DIK_RSHIFT):
			if False == self.wndMiniMap.isShowMiniMap():
				self.wndMiniMap.ShowMiniMap()
				self.wndMiniMap.SetTop()
			else:
				self.wndMiniMap.HideMiniMap()

		else:
			self.wndMiniMap.ToggleAtlasWindow()

	def PressMKey(self):
		if app.IsPressed(app.DIK_LALT) or app.IsPressed(app.DIK_RALT):
			self.ToggleMessenger()

		else:
			self.ToggleMiniMap()

	def SetMapName(self, mapName):
		self.wndMiniMap.SetMapName(mapName)

	def MiniMapScaleUp(self):
		self.wndMiniMap.ScaleUp()

	def MiniMapScaleDown(self):
		self.wndMiniMap.ScaleDown()

	def ToggleCharacterWindow(self, state):
		if False == player.IsObserverMode():
			if False == self.wndCharacter.IsShow():
				self.OpenCharacterWindowWithState(state)
			else:
				if state == self.wndCharacter.GetState():
					self.wndCharacter.OverOutItem()
					self.wndCharacter.Hide()
				else:
					self.wndCharacter.SetState(state)

	def OpenCharacterWindowWithState(self, state):
		if False == player.IsObserverMode():
			self.wndCharacter.SetState(state)
			self.wndCharacter.Show()
			self.wndCharacter.SetTop()

	def ToggleCharacterWindowStatusPage(self):
		self.ToggleCharacterWindow("STATUS")

	def ToggleGeneralRankingWindow(self):
		wnd = getattr(self, "wndGeneralRanking", None)
		if wnd:
			wnd.ToggleWindow()

	def GetRankingWindow(self):
		return getattr(self, "wndGeneralRanking", None)

	def ToggleInventoryWindow(self):
		if False == player.IsObserverMode():
			if False == self.wndInventory.IsShow():
				self.wndInventory.Show()
				self.wndInventory.SetTop()
			else:
				self.wndInventory.OverOutItem()
				self.wndInventory.Close()

	def ToggleExpandedButton(self):
		if False == player.IsObserverMode():
			if False == self.wndExpandedTaskBar.IsShow():
				self.wndExpandedTaskBar.Show()
				self.wndExpandedTaskBar.SetTop()
			else:
				self.wndExpandedTaskBar.Close()

	def DragonSoulActivate(self, deck):
		if app.ENABLE_DRAGON_SOUL_SYSTEM:
			self.wndDragonSoul.ActivateDragonSoulByExtern(deck)

	def DragonSoulDeactivate(self):
		if app.ENABLE_DRAGON_SOUL_SYSTEM:
			self.wndDragonSoul.DeactivateDragonSoul()

	def Highligt_Item(self, inven_type, inven_pos):
		if player.DRAGON_SOUL_INVENTORY == inven_type:
			if app.ENABLE_DRAGON_SOUL_SYSTEM:
				self.wndDragonSoul.HighlightSlot(inven_pos)

		elif app.ENABLE_HIGHLIGHT_NEW_ITEM and player.SLOT_TYPE_INVENTORY == inven_type:
			self.wndInventory.HighlightSlot(inven_pos)


	def DragonSoulGiveQuilification(self):
		self.DRAGON_SOUL_IS_QUALIFIED = True
		if self.wndExpandedTaskBar:
			self.wndExpandedTaskBar.SetToolTipText(uiTaskBar.ExpandedTaskBar.BUTTON_DRAGON_SOUL, uiScriptLocale.TASKBAR_DRAGON_SOUL)

	def ToggleDragonSoulWindow(self):
		if False == player.IsObserverMode():
			if app.ENABLE_DRAGON_SOUL_SYSTEM:
				if False == self.wndDragonSoul.IsShow():
					if self.DRAGON_SOUL_IS_QUALIFIED:
						self.wndDragonSoul.Show()
					else:
						try:
							self.wndPopupDialog.SetText(localeInfo.DRAGON_SOUL_UNQUALIFIED)
							self.wndPopupDialog.Open()
						except:
							self.wndPopupDialog = uiCommon.PopupDialog()
							self.wndPopupDialog.SetText(localeInfo.DRAGON_SOUL_UNQUALIFIED)
							self.wndPopupDialog.Open()
				else:
					self.wndDragonSoul.Close()

	def ToggleDragonSoulWindowWithNoInfo(self):
		if False == player.IsObserverMode():
			if app.ENABLE_DRAGON_SOUL_SYSTEM:
				if False == self.wndDragonSoul.IsShow():
					if self.DRAGON_SOUL_IS_QUALIFIED:
						self.wndDragonSoul.Show()
				else:
					self.wndDragonSoul.Close()

	def FailDragonSoulRefine(self, reason, inven_type, inven_pos):
		if False == player.IsObserverMode():
			if app.ENABLE_DRAGON_SOUL_SYSTEM:
				if True == self.wndDragonSoulRefine.IsShow():
					self.wndDragonSoulRefine.RefineFail(reason, inven_type, inven_pos)

	def SucceedDragonSoulRefine(self, inven_type, inven_pos):
		if False == player.IsObserverMode():
			if app.ENABLE_DRAGON_SOUL_SYSTEM:
				if True == self.wndDragonSoulRefine.IsShow():
					self.wndDragonSoulRefine.RefineSucceed(inven_type, inven_pos)

	def OpenDragonSoulRefineWindow(self):
		if False == player.IsObserverMode():
			if app.ENABLE_DRAGON_SOUL_SYSTEM:
				if False == self.wndDragonSoulRefine.IsShow():
					self.wndDragonSoulRefine.Show()
					if None != self.wndDragonSoul:
						if False == self.wndDragonSoul.IsShow():
							self.wndDragonSoul.Show()

	def CloseDragonSoulRefineWindow(self):
		if False == player.IsObserverMode():
			if app.ENABLE_DRAGON_SOUL_SYSTEM:
				if True == self.wndDragonSoulRefine.IsShow():
					self.wndDragonSoulRefine.Close()


	def ToggleGuildWindow(self):
		if not self.wndGuild.IsShow():
			if self.wndGuild.CanOpen():
				self.wndGuild.Open()
			else:
				chat.AppendChat(chat.CHAT_TYPE_INFO, localeInfo.GUILD_YOU_DO_NOT_JOIN)
		else:
			self.wndGuild.OverOutItem()
			self.wndGuild.Hide()

	def ToggleChatLogWindow(self):
		if self.wndChatLog.IsShow():
			self.wndChatLog.Hide()
		else:
			self.wndChatLog.Show()

	def CheckGameButton(self):
		if self.wndGameButton:
			self.wndGameButton.CheckGameButton()

	def __OnClickStatusPlusButton(self):
		self.ToggleCharacterWindow("STATUS")

	def __OnClickSkillPlusButton(self):
		self.ToggleCharacterWindow("SKILL")

	def __OnClickQuestButton(self):
		self.ToggleCharacterWindow("QUEST")

	def __OnClickHelpButton(self):
		player.SetPlayTime(1)
		self.CheckGameButton()
		self.OpenHelpWindow()

	def _DestroyGmCallDialog(self):
		if not self.dlgGmCall:
			return
		self.dlgGmCall.Close()
		self.dlgGmCall.ClearDictionary()
		self.dlgGmCall = None

	def _GetGmCallManualTargets(self):
		try:
			raw = str(localeInfo.GM_CALL_MANUAL_NAMES).strip()
		except:
			raw = ""
		names = [s.strip() for s in raw.split("|") if s.strip()] if raw else []
		if not names:
			names = ["[SA]Zhifu", "[TL]Beta"]
		return names

	def _GmCallSuppressWindowActive(self):
		if not self._gmCallSuppressNames:
			return False
		if app.GetTime() > self._gmCallSuppressUntil:
			self._gmCallSuppressUntil = 0
			self._gmCallSuppressNames = None
			return False
		return True

	def ShouldSuppressGmCallWhisperFeedback(self, mode, name):
		# C++ WHISPER_TYPE_NOT_EXIST == 1 (not routed as SYSTEM on this client).
		if mode != 1:
			return False
		if not self._GmCallSuppressWindowActive():
			return False
		if not name:
			return False
		return name.lower() in self._gmCallSuppressNames

	def ShouldSuppressGmCallWhisperSystemMessage(self, mode, name, line):
		# WHISPER_TYPE_ERROR == 4 ve WHISPER_TYPE_SYSTEM == 255 system-message yolunu kullanir (255: seviye limiti uyarisi).
		if mode != 4 and mode != 255:
			return False
		if not self._GmCallSuppressWindowActive():
			return False
		if not name:
			return False
		return name.lower() in self._gmCallSuppressNames

	def _OnGmCallAccept(self):
		self._DestroyGmCallDialog()
		targets = self._GetGmCallManualTargets()
		if not targets:
			chat.AppendChat(chat.CHAT_TYPE_INFO, localeInfo.GM_CALL_NO_GM)
			return True
		text = localeInfo.GM_CALL_WHISPER_TEXT
		try:
			msg = text % player.GetName()
		except TypeError:
			try:
				msg = text % (player.GetName(), "", "")
			except TypeError:
				msg = text
		if net.IsInsultIn(msg):
			chat.AppendChat(chat.CHAT_TYPE_INFO, localeInfo.CHAT_INSULT_STRING)
			return True
		self._gmCallSuppressUntil = app.GetTime() + 12.0
		self._gmCallSuppressNames = set()
		for gmName in targets:
			self._gmCallSuppressNames.add(gmName.lower())
			net.SendWhisperPacket(gmName, msg)
		sent = localeInfo.GM_CALL_SENT
		if "%" in sent:
			try:
				sent = sent % ", ".join(targets)
			except TypeError:
				pass
		chat.AppendChat(chat.CHAT_TYPE_INFO, sent)

	def _OnGmCallCancel(self):
		self._DestroyGmCallDialog()
		return True

	def _SplitGmCallBodyLines(self, body):
		# Each non-empty line in GM_CALL_CONFIRM_BODY becomes one UI row (max 6).
		raw = body.replace("\r\n", "\n").replace("\r", "\n")
		return [s.strip() for s in raw.split("\n") if s.strip()]

	def OpenGmCallDialog(self):
		self._DestroyGmCallDialog()
		dlg = uiCommon.GmCallWarnDialog()
		dlg.SetTitle(localeInfo.GM_CALL_CONFIRM_TITLE)
		dlg.titleLine.SetPackedFontColor(0xffff3333)
		for w in dlg.bodyLines:
			w.SetHorizontalAlignCenter()
			w.SetVerticalAlignTop()
		dlg.SetManualBodyLines(self._SplitGmCallBodyLines(localeInfo.GM_CALL_CONFIRM_BODY))
		dlg.SetAcceptText(localeInfo.GM_CALL_ACCEPT)
		dlg.SetCancelText(localeInfo.GM_CALL_CANCEL)
		dlg.SetAcceptEvent(ui.__mem_func__(self._OnGmCallAccept))
		dlg.SetCancelEvent(ui.__mem_func__(self._OnGmCallCancel))
		dlg.Open()
		self.dlgGmCall = dlg

	def __OnClickBuildButton(self):
		self.BUILD_OpenWindow()

	def OpenCharacterChestPack(self, entryList, itemCell):
		if not app.ENABLE_CHARACTER_CHEST:
			import dbg
			dbg.TraceError("OpenCharacterChestPack: ENABLE_CHARACTER_CHEST=0 (rebuild client)")
			return
		if not self.wndCharacterChestPack:
			import dbg
			dbg.TraceError("OpenCharacterChestPack: wndCharacterChestPack is None")
			return
		self.wndCharacterChestPack.Open(entryList, itemCell)

	def OpenCharacterChestUnpack(self, packedName, itemCell, targetPid):
		if not app.ENABLE_CHARACTER_CHEST:
			return
		if not self.wndCharacterChestUnpack:
			return
		self.wndCharacterChestUnpack.Open(packedName, itemCell, targetPid)

	def OpenCharacterChestPreview(self, itemCell, targetPid, packedName, playerData, skillList, itemList, biologistList=None):
		if not app.ENABLE_CHARACTER_CHEST:
			return
		if not self.wndCharacterChestPreview:
			return
		import uicharacterchest
		readOnly = uicharacterchest.ShouldOpenCharacterChestPreviewReadOnly(itemCell)
		self.wndCharacterChestPreview.Open(itemCell, targetPid, packedName, playerData, skillList, itemList, biologistList, readOnly)

	def TryCharacterChestPreviewHyperlink(self, hyperlink):
		if not app.ENABLE_CHARACTER_CHEST:
			return False
		import uicharacterchest
		if not uicharacterchest.IsCharacterChestPreviewShortcutPressed():
			return False
		tokens = hyperlink.split(":")
		if not tokens or tokens[0] != "item":
			return False
		minTokenCount = 3 + player.METIN_SOCKET_MAX_NUM
		if len(tokens) < minTokenCount:
			return False
		try:
			itemVnum = int(tokens[1], 16)
		except:
			return False
		metinSlot = []
		for i in xrange(player.METIN_SOCKET_MAX_NUM):
			try:
				metinSlot.append(int(tokens[3 + i], 16))
			except:
				metinSlot.append(0)
		return uicharacterchest.TryOpenCharacterChestPreviewFromItem(itemVnum, metinSlot)

	def TryCharacterChestPreviewFromTooltip(self):
		if not app.ENABLE_CHARACTER_CHEST:
			return False
		import uicharacterchest
		if not uicharacterchest.IsCharacterChestPreviewShortcutPressed():
			return False
		if not self.tooltipItem or not self.tooltipItem.IsShow():
			return False
		return self.tooltipItem.TryCharacterChestPreview()

	def CloseCharacterChestPack(self):
		if self.wndCharacterChestPack:
			self.wndCharacterChestPack.Close()

	def CloseCharacterChestUnpack(self):
		if self.wndCharacterChestUnpack:
			self.wndCharacterChestUnpack.Close()

	def CloseCharacterChestPreview(self):
		if self.wndCharacterChestPreview:
			self.wndCharacterChestPreview.Close()

	def CloseAllCharacterChestWindows(self):
		if not app.ENABLE_CHARACTER_CHEST:
			return
		self.CloseCharacterChestPack()
		self.CloseCharacterChestUnpack()
		self.CloseCharacterChestPreview()
		import uicharacterchest
		uicharacterchest.ResetCharacterChestState()

	def IsCharacterChestWindowOpen(self):
		if not app.ENABLE_CHARACTER_CHEST:
			return False

		def _IsShown(wnd):
			try:
				return wnd and wnd.IsShow()
			except:
				return False

		if _IsShown(self.wndCharacterChestPack):
			return True
		if _IsShown(self.wndCharacterChestUnpack):
			return True
		if _IsShown(self.wndCharacterChestPreview):
			return True
		return False

	# ---- Hediye Gonderme Sistemi ----
	def OpenGiftSendDialog(self, targetName=""):
		if not app.ENABLE_GIFT_SEND_SYSTEM:
			return
		if not self.wndGiftSend:
			return
		self.wndGiftSend.Open(targetName)

	def CloseGiftSendDialog(self):
		if app.ENABLE_GIFT_SEND_SYSTEM and self.wndGiftSend:
			self.wndGiftSend.Close()

	def ToggleGiftSendDialog(self):
		if not app.ENABLE_GIFT_SEND_SYSTEM or not self.wndGiftSend:
			return
		if self.wndGiftSend.IsShow():
			self.wndGiftSend.Close()
		else:
			self.wndGiftSend.Open("")

	def ToggleGiftRankWindow(self):
		if not app.ENABLE_GIFT_SEND_SYSTEM or not self.wndGiftRank:
			return
		if self.wndGiftRank.IsShow():
			self.wndGiftRank.Close()
		else:
			self.wndGiftRank.Open()

	def GiftRankData(self, boardType, entries, myRank, myPoint):
		if app.ENABLE_GIFT_SEND_SYSTEM and self.wndGiftRank:
			self.wndGiftRank.SetRankData(boardType, entries, myRank, myPoint)

	def GiftSetList(self, giftList):
		if app.ENABLE_GIFT_SEND_SYSTEM and self.wndGiftSend:
			self.wndGiftSend.SetGiftList(giftList)

	def GiftSetEP(self, ep):
		if app.ENABLE_GIFT_SEND_SYSTEM and self.wndGiftSend:
			self.wndGiftSend.SetEP(ep)

	def GiftSetPoint(self, point):
		if app.ENABLE_GIFT_SEND_SYSTEM and self.wndGiftSend:
			self.wndGiftSend.SetGiftPoint(point)

	def GiftFindResult(self, result, name):
		if app.ENABLE_GIFT_SEND_SYSTEM and self.wndGiftSend:
			self.wndGiftSend.OnFindResult(result, name)

	def GiftSendResult(self, result, newEP, giftIndex, count):
		if app.ENABLE_GIFT_SEND_SYSTEM and self.wndGiftSend:
			self.wndGiftSend.OnSendResult(result, newEP, giftIndex, count)

	def IsCharacterChestBlockedByUI(self):
		import uicharacterchest
		if uicharacterchest.CHARACTER_CHEST_BUSY:
			return True

		def _IsShown(wnd):
			try:
				return wnd and wnd.IsShow()
			except:
				return False

		if _IsShown(self.dlgExchange):
			return True
		if _IsShown(self.dlgShop):
			return True
		if _IsShown(self.wndSafebox):
			return True
		if _IsShown(self.wndMall):
			return True
		if _IsShown(self.wndCube):
			return True
		if _IsShown(self.wndCubeResult):
			return True
		if app.ENABLE_CUBE_RENEWAL and _IsShown(self.wndCubeRenewal):
			return True
		if _IsShown(self.privateShopBuilder):
			return True
		return False

	def OpenHelpWindow(self):
		self.wndUICurtain.Show()
		self.wndHelp.Open()

	def CloseHelpWindow(self):
		self.wndUICurtain.Hide()
		self.wndHelp.Close()

	def OpenWebWindow(self, url):
		self.wndWeb.Open(url)

		self.wndChat.CloseChat()

	# show GIFT
	def ShowGift(self):
		self.wndTaskBar.ShowGift()

	def CloseWbWindow(self):
		self.wndWeb.Close()

	def OpenCubeWindow(self):
		self.wndCube.Open()

		if False == self.wndInventory.IsShow():
			self.wndInventory.Show()

	def UpdateCubeInfo(self, gold, itemVnum, count):
		self.wndCube.UpdateInfo(gold, itemVnum, count)

	def CloseCubeWindow(self):
		self.wndCube.Close()

	def FailedCubeWork(self):
		self.wndCube.Refresh()

	def SucceedCubeWork(self, itemVnum, count):
		self.wndCube.Clear()

		if 0:
			self.wndCubeResult.SetPosition(*self.wndCube.GetGlobalPosition())
			self.wndCubeResult.SetCubeResultItem(itemVnum, count)
			self.wndCubeResult.Open()
			self.wndCubeResult.SetTop()

	if app.ENABLE_MOVE_CHANNEL:
		def ToggleMoveChannelWindow(self):
			if not player.IsObserverMode():
				if not self.wndMoveChannel.IsShow():
					self.wndMoveChannel.Open()
				else:
					self.wndMoveChannel.Hide()

	if app.ENABLE_WON_EXCHANGE_WINDOW:
		def ToggleWonExchangeWindow(self):
			if player.IsObserverMode():
				return

			if not self.wndWonExchange.IsShow():
				self.wndWonExchange.Open()
				self.wndWonExchange.SetTop()
			else:
				self.wndWonExchange.Close()

	if app.ENABLE_ACCE_COSTUME_SYSTEM:
		def ActAcce(self, iAct, bWindow):
			board = (self.wndAcceAbsorption,self.wndAcceCombine)[int(bWindow)]
			if iAct == 1:
				self.ActAcceOpen(board)
			elif iAct == 2:
				self.ActAcceClose(board)
			elif iAct == 3 or iAct == 4:
				self.ActAcceRefresh(board, iAct)

		def ActAcceOpen(self,board):
			if not board.IsOpened():
				board.Open()
			if not self.wndInventory.IsShow():
				self.wndInventory.Show()
			self.wndInventory.RefreshBagSlotWindow()

		def ActAcceClose(self,board):
			if board.IsOpened():
				board.Close()
			self.wndInventory.RefreshBagSlotWindow()

		def ActAcceRefresh(self,board,iAct):
			if board.IsOpened():
				board.Refresh(iAct)
			self.wndInventory.RefreshBagSlotWindow()

	def __HideWindows(self):
		hideWindows = self.wndTaskBar,\
						self.wndCharacter,\
						self.wndInventory,\
						self.wndMiniMap,\
						self.wndGuild,\
						self.wndMessenger,\
						self.wndChat,\
						self.wndParty,\
						self.wndGameButton,

		if self.wndEnergyBar:
			hideWindows += self.wndEnergyBar,

		if self.wndExpandedTaskBar:
			hideWindows += self.wndExpandedTaskBar,

		if app.ENABLE_DRAGON_SOUL_SYSTEM:
			hideWindows += self.wndDragonSoul,\
						self.wndDragonSoulRefine,

		if app.ENABLE_MOVE_CHANNEL and self.wndMoveChannel:
			hideWindows += self.wndMoveChannel,

		# Karakter Gecisi butonu (ENABLE_CHAR_SWITCH_LINGER)
		if self.wndCharSwitch:
			hideWindows += self.wndCharSwitch,

		if getattr(self, "wndGeneralRanking", None):
			hideWindows += self.wndGeneralRanking,

		hideWindows = filter(lambda x:x.IsShow(), hideWindows)
		map(lambda x:x.Hide(), hideWindows)

		self.HideAllQuestButton()
		self.HideAllWhisperButton()

		if self.wndChat.IsEditMode():
			self.wndChat.CloseChat()

		return hideWindows

	def __ShowWindows(self, wnds):
		map(lambda x:x.Show(), wnds)
		global IsQBHide
		if not IsQBHide:
			self.ShowAllQuestButton()
		else:
			self.HideAllQuestButton()

		self.ShowAllWhisperButton()

	def BINARY_OpenAtlasWindow(self):
		if self.wndMiniMap:
			self.wndMiniMap.ShowAtlas()

	def BINARY_SetObserverMode(self, flag):
		self.wndGameButton.SetObserverMode(flag)

	# ACCESSORY_REFINE_ADD_METIN_STONE
	def BINARY_OpenSelectItemWindow(self):
		self.wndItemSelect.Open()
	# END_OF_ACCESSORY_REFINE_ADD_METIN_STONE

	#####################################################################################
	### Private Shop ###

	def OpenPrivateShopInputNameDialog(self):
		#if player.IsInSafeArea():
		#	chat.AppendChat(chat.CHAT_TYPE_INFO, localeInfo.CANNOT_OPEN_PRIVATE_SHOP_IN_SAFE_AREA)
		#	return

		inputDialog = uiCommon.InputDialog()
		inputDialog.SetTitle(localeInfo.PRIVATE_SHOP_INPUT_NAME_DIALOG_TITLE)
		inputDialog.SetMaxLength(32)
		inputDialog.SetAcceptEvent(ui.__mem_func__(self.OpenPrivateShopBuilder))
		inputDialog.SetCancelEvent(ui.__mem_func__(self.ClosePrivateShopInputNameDialog))
		inputDialog.Open()
		self.inputDialog = inputDialog

	def ClosePrivateShopInputNameDialog(self):
		self.inputDialog = None
		return True

	def OpenPrivateShopBuilder(self):

		if not self.inputDialog:
			return True

		if not len(self.inputDialog.GetText()):
			return True

		self.privateShopBuilder.Open(self.inputDialog.GetText())
		self.ClosePrivateShopInputNameDialog()
		return True

	# Pazar Arama (ShopSearch) penceresini ac/kapat (ilk cagrida olusturulur)
	def OpenShopSearch(self):
		if offlineshopsearch is None:
			chat.AppendChat(chat.CHAT_TYPE_INFO, localeInfo.SHOP_SEARCH_MODULE_MISSING)
			return
		if not self.offlineShopSearch:
			self.offlineShopSearch = offlineshopsearch.ShopSearchWindow()
			self.offlineShopSearch.SetToolTip(self.tooltipItem)
			self.offlineShopSearch.Hide()
		self.offlineShopSearch.Open()

	# IKASHOP global arama penceresini ac/kapat (ilk cagrida olusturulur)
	def OpenIkaShopSearch(self):
		if uiikashopsearch is None:
			chat.AppendChat(chat.CHAT_TYPE_INFO, getattr(localeInfo, "IKASHOP_SEARCH_MODULE_MISSING", "Pazar Arama modulu bulunamadi."))
			return
		# Pencere olusturma/acma sirasinda herhangi bir hata (eksik PNG, eski ui.py vs.)
		# oyuncuyu oyundan atmasin diye try/except ile sarildi.
		try:
			if not self.ikaShopSearch:
				self.ikaShopSearch = uiikashopsearch.IkaShopSearchWindow()
				self.ikaShopSearch.SetToolTip(self.tooltipItem)
				self.ikaShopSearch.Hide()
			if self.ikaShopSearch.IsShow():
				self.ikaShopSearch.Close()
			else:
				self.ikaShopSearch.Open()
		except Exception, e:
			self.ikaShopSearch = None
			try:
				import dbg
				dbg.TraceError("OpenIkaShopSearch error: %s" % str(e))
			except:
				pass
			chat.AppendChat(chat.CHAT_TYPE_INFO, "Pazar Arama penceresi acilamadi (repack gerekli olabilir): %s" % str(e))

	# Binary -> game.py -> interface callback zinciri (arama sonucu/silme/popup)
	def OnIkaShopSearchResult(self, count):
		if self.ikaShopSearch:
			self.ikaShopSearch.OnIkaShopSearchResult(count)

	def OnIkaShopResultDelete(self, itemDBID):
		if self.ikaShopSearch:
			self.ikaShopSearch.OnIkaShopResultDelete(itemDBID)

	def OnIkaShopPopup(self, localeKey):
		if self.ikaShopSearch:
			self.ikaShopSearch.OnIkaShopPopup(localeKey)
		else:
			chat.AppendChat(chat.CHAT_TYPE_INFO, getattr(localeInfo, localeKey, localeKey))

	def AppearPrivateShop(self, vid, text):

		board = uiPrivateShopBuilder.PrivateShopAdvertisementBoard()
		board.Open(vid, text)

		self.privateShopAdvertisementBoardDict[vid] = board

		# Tabelalar artik kendi OnUpdate'iyle degil, merkezi yonetici tarafindan
		# guncelleniyor. Yoneticinin var oldugundan emin ol ve yeni tabelayi hemen
		# konumlandirmasi icin throttle'i sifirla.
		uiPrivateShopBuilder.EnsureADBoardManager().ForceUpdate()

	def DisappearPrivateShop(self, vid):

		if not self.privateShopAdvertisementBoardDict.has_key(vid):
			return

		del self.privateShopAdvertisementBoardDict[vid]
		uiPrivateShopBuilder.DeleteADBoard(vid)

	#####################################################################################
	### Equipment ###

	def OpenEquipmentDialog(self, vid):
		dlg = uiEquipmentDialog.EquipmentDialog()
		dlg.SetItemToolTip(self.tooltipItem)
		dlg.SetCloseEvent(ui.__mem_func__(self.CloseEquipmentDialog))
		dlg.Open(vid)

		self.equipmentDialogDict[vid] = dlg

	def SetEquipmentDialogItem(self, vid, slotIndex, vnum, count):
		if not vid in self.equipmentDialogDict:
			return
		self.equipmentDialogDict[vid].SetEquipmentDialogItem(slotIndex, vnum, count)

	def SetEquipmentDialogSocket(self, vid, slotIndex, socketIndex, value):
		if not vid in self.equipmentDialogDict:
			return
		self.equipmentDialogDict[vid].SetEquipmentDialogSocket(slotIndex, socketIndex, value)

	def SetEquipmentDialogAttr(self, vid, slotIndex, attrIndex, type, value):
		if not vid in self.equipmentDialogDict:
			return
		self.equipmentDialogDict[vid].SetEquipmentDialogAttr(slotIndex, attrIndex, type, value)

	def CloseEquipmentDialog(self, vid):
		if not vid in self.equipmentDialogDict:
			return
		del self.equipmentDialogDict[vid]

	#####################################################################################

	#####################################################################################
	### Quest ###
	def BINARY_ClearQuest(self, index):
		btn = self.__FindQuestButton(index)
		if 0 != btn:
			self.__DestroyQuestButton(btn)

	def RecvQuest(self, index, name):
		# QUEST_LETTER_IMAGE
		self.BINARY_RecvQuest(index, name, "file", localeInfo.GetLetterImageName())
		# END_OF_QUEST_LETTER_IMAGE

	def BINARY_RecvQuest(self, index, name, iconType, iconName):

		btn = self.__FindQuestButton(index)
		if 0 != btn:
			self.__DestroyQuestButton(btn)

		btn = uiWhisper.WhisperButton()

		# QUEST_LETTER_IMAGE
		import item
		if "item"==iconType:
			item.SelectItem(int(iconName))
			buttonImageFileName=item.GetIconImageFileName()
		else:
			buttonImageFileName=iconName

		if iconName and (iconType not in ("item", "file")): # type "ex" implied
			btn.SetUpVisual("d:/ymir work/ui/game/quest/questicon/%s" % (iconName.replace("open", "close")))
			btn.SetOverVisual("d:/ymir work/ui/game/quest/questicon/%s" % (iconName))
			btn.SetDownVisual("d:/ymir work/ui/game/quest/questicon/%s" % (iconName))
		else:
			if localeInfo.IsEUROPE():
				btn.SetUpVisual(localeInfo.GetLetterCloseImageName())
				btn.SetOverVisual(localeInfo.GetLetterOpenImageName())
				btn.SetDownVisual(localeInfo.GetLetterOpenImageName())
			else:
				btn.SetUpVisual(buttonImageFileName)
				btn.SetOverVisual(buttonImageFileName)
				btn.SetDownVisual(buttonImageFileName)
				btn.Flash()
		# END_OF_QUEST_LETTER_IMAGE

		if localeInfo.IsARABIC():
			btn.SetToolTipText(name, 0, 35)
			btn.ToolTipText.SetHorizontalAlignCenter()
		else:
			btn.SetToolTipText(name, -20, 35)
			btn.ToolTipText.SetHorizontalAlignLeft()

		listOfTypes = iconType.split(",")
		if "blink" in listOfTypes:
			btn.Flash()

		listOfColors = {
			"golden":	0xFFffa200,
			"green":	0xFF00e600,
			"blue":		0xFF0099ff,
			"purple":	0xFFcc33ff,

			"fucsia":	0xFFcc0099,
			"aqua":		0xFF00ffff,
		}
		for k,v in listOfColors.iteritems():
			if k in listOfTypes:
				btn.ToolTipText.SetPackedFontColor(v)

		btn.SetEvent(ui.__mem_func__(self.__StartQuest), btn)
		btn.Show()

		btn.index = index
		btn.name = name

		self.questButtonList.insert(0, btn)
		self.__ArrangeQuestButton()

	def __ArrangeQuestButton(self):

		screenWidth = wndMgr.GetScreenWidth()
		screenHeight = wndMgr.GetScreenHeight()

		if self.wndParty.IsShow():
			xPos = 100 + 30
		else:
			xPos = 20

		if localeInfo.IsARABIC():
			xPos = xPos + 15

		yPos = 170 * screenHeight / 600
		yCount = (screenHeight - 330) / 63

		count = 0
		for btn in self.questButtonList:

			btn.SetPosition(xPos + (int(count/yCount) * 100), yPos + (count%yCount * 63))
			count += 1
			global IsQBHide
			if IsQBHide:
				btn.Hide()
			else:
				btn.Show()

	def __StartQuest(self, btn):
		event.QuestButtonClick(btn.index)
		self.__DestroyQuestButton(btn)

	def __FindQuestButton(self, index):
		for btn in self.questButtonList:
			if btn.index == index:
				return btn

		return 0

	def __DestroyQuestButton(self, btn):
		btn.SetEvent(0)
		self.questButtonList.remove(btn)
		self.__ArrangeQuestButton()

	def HideAllQuestButton(self):
		for btn in self.questButtonList:
			btn.Hide()

	def ShowAllQuestButton(self):
		for btn in self.questButtonList:
			btn.Show()
	#####################################################################################

	#####################################################################################
	### Whisper ###

	def __InitWhisper(self):
		chat.InitWhisper(self)

	def OpenWhisperDialogWithoutTarget(self):
		if not self.dlgWhisperWithoutTarget:
			dlgWhisper = uiWhisper.WhisperDialog(self.MinimizeWhisperDialog, self.CloseWhisperDialog)
			dlgWhisper.BindInterface(self)
			dlgWhisper.LoadDialog()
			dlgWhisper.OpenWithoutTarget(self.RegisterTemporaryWhisperDialog)
			dlgWhisper.SetPosition(self.windowOpenPosition*30,self.windowOpenPosition*30)
			dlgWhisper.Show()
			self.dlgWhisperWithoutTarget = dlgWhisper

			self.windowOpenPosition = (self.windowOpenPosition+1) % 5

		else:
			self.dlgWhisperWithoutTarget.SetTop()
			self.dlgWhisperWithoutTarget.OpenWithoutTarget(self.RegisterTemporaryWhisperDialog)

	def RegisterTemporaryWhisperDialog(self, name):
		if not self.dlgWhisperWithoutTarget:
			return

		btn = self.__FindWhisperButton(name)
		if 0 != btn:
			self.__DestroyWhisperButton(btn)

		elif self.whisperDialogDict.has_key(name):
			oldDialog = self.whisperDialogDict[name]
			oldDialog.Destroy()
			del self.whisperDialogDict[name]

		self.whisperDialogDict[name] = self.dlgWhisperWithoutTarget
		self.dlgWhisperWithoutTarget.OpenWithTarget(name)
		self.dlgWhisperWithoutTarget = None
		self.__CheckGameMaster(name)

	def OpenWhisperDialog(self, name):
		if not self.whisperDialogDict.has_key(name):
			dlg = self.__MakeWhisperDialog(name)
			dlg.OpenWithTarget(name)
			dlg.chatLine.SetFocus()
			dlg.Show()

			self.__CheckGameMaster(name)
			btn = self.__FindWhisperButton(name)
			if 0 != btn:
				self.__DestroyWhisperButton(btn)

	def RecvWhisper(self, name):
		if not self.whisperDialogDict.has_key(name):
			btn = self.__FindWhisperButton(name)
			if 0 == btn:
				btn = self.__MakeWhisperButton(name)
				btn.Flash()

				chat.AppendChat(chat.CHAT_TYPE_NOTICE, localeInfo.RECEIVE_MESSAGE % (name))

			else:
				btn.Flash()
		elif self.IsGameMasterName(name):
			dlg = self.whisperDialogDict[name]
			dlg.SetGameMasterLook()

	def MakeWhisperButton(self, name):
		self.__MakeWhisperButton(name)

	def ShowWhisperDialog(self, btn):
		try:
			self.__MakeWhisperDialog(btn.name)
			dlgWhisper = self.whisperDialogDict[btn.name]
			dlgWhisper.OpenWithTarget(btn.name)
			dlgWhisper.Show()
			self.__CheckGameMaster(btn.name)
		except:
			import dbg
			dbg.TraceError("interface.ShowWhisperDialog - Failed to find key")

		self.__DestroyWhisperButton(btn)

	def MinimizeWhisperDialog(self, name):

		if 0 != name:
			self.__MakeWhisperButton(name)

		self.CloseWhisperDialog(name)

	def CloseWhisperDialog(self, name):

		if 0 == name:

			if self.dlgWhisperWithoutTarget:
				self.dlgWhisperWithoutTarget.Destroy()
				self.dlgWhisperWithoutTarget = None

			return

		try:
			dlgWhisper = self.whisperDialogDict[name]
			dlgWhisper.Destroy()
			del self.whisperDialogDict[name]
		except:
			import dbg
			dbg.TraceError("interface.CloseWhisperDialog - Failed to find key")

	def __ArrangeWhisperButton(self):

		screenWidth = wndMgr.GetScreenWidth()
		screenHeight = wndMgr.GetScreenHeight()

		xPos = screenWidth - 70
		yPos = 170 * screenHeight / 600
		yCount = (screenHeight - 330) / 63
		#yCount = (screenHeight - 285) / 63

		count = 0
		for button in self.whisperButtonList:

			button.SetPosition(xPos + (int(count/yCount) * -50), yPos + (count%yCount * 63))
			count += 1

	def __FindWhisperButton(self, name):
		for button in self.whisperButtonList:
			if button.name == name:
				return button

		return 0

	def __MakeWhisperDialog(self, name):
		dlgWhisper = uiWhisper.WhisperDialog(self.MinimizeWhisperDialog, self.CloseWhisperDialog)
		dlgWhisper.BindInterface(self)
		dlgWhisper.LoadDialog()
		dlgWhisper.SetPosition(self.windowOpenPosition*30,self.windowOpenPosition*30)
		self.whisperDialogDict[name] = dlgWhisper

		self.windowOpenPosition = (self.windowOpenPosition+1) % 5

		return dlgWhisper

	def __MakeWhisperButton(self, name):
		whisperButton = uiWhisper.WhisperButton()
		whisperButton.SetUpVisual("d:/ymir work/ui/game/windows/btn_mail_up.sub")
		whisperButton.SetOverVisual("d:/ymir work/ui/game/windows/btn_mail_up.sub")
		whisperButton.SetDownVisual("d:/ymir work/ui/game/windows/btn_mail_up.sub")
		if self.IsGameMasterName(name):
			whisperButton.SetToolTipTextWithColor(name, 0xffffa200)
		else:
			whisperButton.SetToolTipText(name)
		whisperButton.ToolTipText.SetHorizontalAlignCenter()
		whisperButton.SetEvent(ui.__mem_func__(self.ShowWhisperDialog), whisperButton)
		whisperButton.Show()
		whisperButton.name = name

		self.whisperButtonList.insert(0, whisperButton)
		self.__ArrangeWhisperButton()

		return whisperButton

	def __DestroyWhisperButton(self, button):
		button.SetEvent(0)
		self.whisperButtonList.remove(button)
		self.__ArrangeWhisperButton()

	def HideAllWhisperButton(self):
		for btn in self.whisperButtonList:
			btn.Hide()

	def ShowAllWhisperButton(self):
		for btn in self.whisperButtonList:
			btn.Show()

	def __CheckGameMaster(self, name):
		if not self.listGMName.has_key(name):
			return
		if self.whisperDialogDict.has_key(name):
			dlg = self.whisperDialogDict[name]
			dlg.SetGameMasterLook()

	def RegisterGameMasterName(self, name):
		if self.listGMName.has_key(name):
			return
		self.listGMName[name] = "GM"

	def IsGameMasterName(self, name):
		if self.listGMName.has_key(name):
			return True
		else:
			return False

	#####################################################################################

	#####################################################################################
	### Guild Building ###

	def BUILD_OpenWindow(self):
		self.wndGuildBuilding = uiGuild.BuildGuildBuildingWindow()
		self.wndGuildBuilding.Open()
		self.wndGuildBuilding.wnds = self.__HideWindows()
		self.wndGuildBuilding.SetCloseEvent(ui.__mem_func__(self.BUILD_CloseWindow))

	def BUILD_CloseWindow(self):
		self.__ShowWindows(self.wndGuildBuilding.wnds)
		self.wndGuildBuilding = None

	def BUILD_OnUpdate(self):
		if not self.wndGuildBuilding:
			return

		if self.wndGuildBuilding.IsPositioningMode():
			import background
			x, y, z = background.GetPickingPoint()
			self.wndGuildBuilding.SetBuildingPosition(x, y, z)

	def BUILD_OnMouseLeftButtonDown(self):
		if not self.wndGuildBuilding:
			return

		# GUILD_BUILDING
		if self.wndGuildBuilding.IsPositioningMode():
			self.wndGuildBuilding.SettleCurrentPosition()
			return True
		elif self.wndGuildBuilding.IsPreviewMode():
			pass
		else:
			return True
		# END_OF_GUILD_BUILDING
		return False

	def BUILD_OnMouseLeftButtonUp(self):
		if not self.wndGuildBuilding:
			return

		if not self.wndGuildBuilding.IsPreviewMode():
			return True

		return False

	def BULID_EnterGuildArea(self, areaID):
		# GUILD_BUILDING
		mainCharacterName = player.GetMainCharacterName()
		masterName = guild.GetGuildMasterName()

		if mainCharacterName != masterName:
			return

		if areaID != player.GetGuildID():
			return
		# END_OF_GUILD_BUILDING

		self.wndGameButton.ShowBuildButton()

	def BULID_ExitGuildArea(self, areaID):
		self.wndGameButton.HideBuildButton()

	if app.ENABLE_CUBE_RENEWAL:
		def BINARY_CUBE_RENEWAL_OPEN(self):
			# Server OPEN_RECEIVE'i SADECE acmak icin yollar (IsCubeOpen guard'i reopen'i bloklar),
			# bu yuzden kor IsShow() toggle'i yerine net Show. Eski toggle, IsShow desync'inde
			# pencereyi yanlislikla kapatip "acilmadi" hissi verebiliyordu.
			# Acmadan once edit odaklarini birak (CanEdit(False) editline ime capture ile klavyeyi
			# kilitleyip donma yapabiliyor) ve pencereyi one al (baska pencerenin arkasinda gizli kalmasin).
			w = self.wndCubeRenewal
			if not w:
				return
			try:
				if w.result_qty:
					w.result_qty.KillFocus()
				if w.searchEdit:
					w.searchEdit.KillFocus()
			except:
				pass
			w.Show()
			try:
				w.SetTop()
			except:
				pass

		# YENI: server->client 'cube_skill_grid' komutu; beceri kitabi grid'ini sadece 20001'de acar
		def SetCubeSkillGridEnable(self, enable):
			if self.wndCubeRenewal:
				self.wndCubeRenewal.SetSkillGridEnable(enable)

	#####################################################################################

	def IsEditLineFocus(self):
		if self.ChatWindow.chatLine.IsFocus():
			return 1

		if self.ChatWindow.chatToLine.IsFocus():
			return 1

		return 0

	def EmptyFunction(self):
		pass

	def GetInventoryPageIndex(self):
		if self.wndInventory:
			return self.wndInventory.GetInventoryPageIndex()
		else:
			return -1

	if app.ENABLE_INVENTORY_SLOT_MARKING:
		def SetOnTopWindow(self, onTopWnd):
			self.onTopWindow = onTopWnd

		def GetOnTopWindow(self):
			return self.onTopWindow

		def RefreshMarkInventoryBag(self):
			if self.wndInventory:
				self.wndInventory.RefreshMarkSlots()

	if app.WJ_NEW_DROP_DIALOG:
		def OpenDeleteItem(self):
			if False == player.IsObserverMode():
				if False == self.deleteitem.IsShow():
					self.deleteitem.Open()
				else:
					self.deleteitem.Close()

	if app.ENABLE_BULK_POTION_PANEL:
		def OpenBulkPotionPanel(self):
			if player.IsObserverMode():
				return
			if not self.wndBulkPotion:
				return
			if self.wndBulkPotion.IsShow():
				self.wndBulkPotion.Close()
			else:
				self.wndBulkPotion.Open(self.wndInventory)

		def RefreshBulkPotionPanel(self):
			if self.wndBulkPotion and self.wndBulkPotion.IsShow():
				self.wndBulkPotion.Refresh()

	if app.ENABLE_GM_PLAYER_PANEL:
		def ToggleGmPlayerPanel(self):
			if player.IsObserverMode():
				return
			if not chr.IsGameMaster(player.GetMainCharacterIndex()):
				return
			if not self.wndGmPlayerPanel:
				return
			if self.wndGmPlayerPanel.IsShow():
				self.wndGmPlayerPanel.Close()
			else:
				self.wndGmPlayerPanel.Open()

		def GmPlayerPanelSetList(self, playerList, total=0, ch1=0, ch2=0, ch3=0, ch4=0):
			if self.wndGmPlayerPanel:
				self.wndGmPlayerPanel.SetPlayerList(playerList, total, ch1, ch2, ch3, ch4)

	if getattr(app, "ENABLE_WS_TOURNAMENT", 0):
		def ToggleWSWatch(self):
			if not self.wndWSWatch:
				return
			if self.wndWSWatch.IsShow():
				self.wndWSWatch.Close()
			else:
				self.wndWSWatch.Open()

	def FFA_SetRank(self, payload):
		wnd = getattr(self, "wndFFABoard", None)
		if wnd:
			wnd.SetRankPayload(payload)
		# kalan sure ekran-ortasi sayacta gosterilir (ayni payload iki pencereyi besler)
		cnt = getattr(self, "wndFFAWarmup", None)
		if cnt:
			cnt.SetWarRemainPayload(payload)

	def FFA_Warmup(self, seconds):
		wnd = getattr(self, "wndFFAWarmup", None)
		if wnd:
			wnd.StartCountdown(seconds)

	def FFA_FightStart(self):
		wnd = getattr(self, "wndFFAWarmup", None)
		if wnd:
			wnd.FightStart()

	def BOSSRANK_SetRank(self, payload):
		wnd = getattr(self, "wndBossRank", None)
		if wnd:
			wnd.SetRankPayload(payload)

	def BOSSRANK_End(self, vid):
		wnd = getattr(self, "wndBossRank", None)
		if wnd:
			wnd.OnBossEnd(vid)

	# Kure Avi (orb event) kopruleri (bkz. uiorbevent.py; define kapaliysa ikisi de None)
	def ORB_Start(self, eid, remain, minscore=0):
		field = getattr(self, "orbField", None)
		if field:
			field.Clear()
		wnd = getattr(self, "wndOrbBoard", None)
		if wnd:
			wnd.OnRoundStart(eid, remain, minscore)

	def ORB_Put(self, payload):
		field = getattr(self, "orbField", None)
		if field:
			field.PutPayload(payload)

	def ORB_Take(self, slot, gain, total, nx, ny, ntype):
		field = getattr(self, "orbField", None)
		if field:
			field.Collect(slot, nx, ny, ntype, gain)
		wnd = getattr(self, "wndOrbBoard", None)
		if wnd:
			wnd.OnTake(gain, total)

	def ORB_Clear(self):
		field = getattr(self, "orbField", None)
		if field:
			field.Clear()

	def ORB_Del(self, slot):
		field = getattr(self, "orbField", None)
		if field:
			field.Take(slot)

	def ORB_Top(self, payload):
		wnd = getattr(self, "wndOrbBoard", None)
		if wnd:
			wnd.SetTopPayload(payload)

	def ORB_Me(self, rank, score, participants):
		wnd = getattr(self, "wndOrbBoard", None)
		if wnd:
			wnd.SetMe(rank, score, participants)

	def ORB_End(self, eid):
		field = getattr(self, "orbField", None)
		if field:
			field.Clear()
		wnd = getattr(self, "wndOrbBoard", None)
		if wnd:
			wnd.OnRoundEnd(eid)

	def ORB_Result(self, rank, count):
		wnd = getattr(self, "wndOrbBoard", None)
		if wnd:
			wnd.OnResult(rank, count)

	if app.ENABLE_GM_PLAYER_PANEL or app.ENABLE_BULK_POTION_PANEL:
		def ToggleTabPanel(self):
			# WS Turnuvasi: duello haritasinda TAB seyirci kamera panelini acar/kapatir
			if getattr(app, "ENABLE_WS_TOURNAMENT", 0):
				import background
				if background.GetCurrentMapName() == "metin2_map_duel":
					self.ToggleWSWatch()
					return
			if app.ENABLE_GM_PLAYER_PANEL and chr.IsGameMaster(player.GetMainCharacterIndex()):
				self.ToggleGmPlayerPanel()
				return

			if app.ENABLE_BULK_POTION_PANEL:
				self.OpenBulkPotionPanel()

	if app.ENABLE_ITEM_SHOP_SYSTEM:
		def RefreshItemShop(self):
			constInfo.ITEM_DATA = {}
			constInfo.ITEM_SEARCH_DATA = []
			if self.ItemShop:
				self.ItemShop.RefreshProcess()
				# self.ItemShop.Destroy()
		def OpenItemShop(self):
			if self.ItemShop:
				self.ItemShop.LoadWindow()
				net.SendChatPacket("/nesneyenile")
				self.ItemShop.Open()

	if app.ENABLE_BOT_CONTROL:
		def ShowBotControlWnd(self, verifyCode, remainSec):
			self.wndBotControl.ShowBotControl(verifyCode, remainSec)

	if getattr(app, "ENABLE_LUCKY_DRAW", 0):
		# Sansli Cekilis: game.py LD_* callback'lerinden pencereye iletim
		def LD_ClearCachedData(self):
			if self.wndLuckyDraw:
				self.wndLuckyDraw.ClearCachedData()

		def LD_SetLuckyDrawInfo(self, endTime, joinCount, maxJoinCount, myJoinCount, maxTicketCount, neededYang):
			if self.wndLuckyDraw:
				self.wndLuckyDraw.SetLuckyDrawInfo(endTime, joinCount, maxJoinCount, myJoinCount, maxTicketCount, neededYang)

		def LD_SetRequirement(self, reqIndex, itemVnum, itemCount):
			if self.wndLuckyDraw:
				self.wndLuckyDraw.SetRequirement(reqIndex, itemVnum, itemCount)

		def LD_SetWinnerName(self, winnerIndex, name, ticketCount):
			if self.wndLuckyDraw:
				self.wndLuckyDraw.SetWinnerName(winnerIndex, name, ticketCount)

		def LD_SetRewards(self, winnerIndex, rewardVnum):
			if self.wndLuckyDraw:
				self.wndLuckyDraw.SetRewards(winnerIndex, rewardVnum)

		def LD_SetJoiner(self, joinerIndex, name, ticketCount):
			if self.wndLuckyDraw:
				self.wndLuckyDraw.SetJoiner(joinerIndex, name, ticketCount)

		def LD_RefreshUI(self):
			if self.wndLuckyDraw:
				self.wndLuckyDraw.RefreshUI()

		# Giris tanitim gorseli: tiklayinca cekilis penceresi acilir.
		# Donus: 1 = gosterildi (game.py bayragi ancak o zaman isaretler)
		def ShowLuckyDrawPromo(self):
			if self.wndLuckyDrawPromo is None:
				self.wndLuckyDrawPromo = uiluckydraw.LuckyDrawPromoWindow()
				self.wndLuckyDrawPromo.SetClickEvent(ui.__mem_func__(self.__OnLuckyDrawPromoClick))
			if self.wndLuckyDrawPromo.IsImageLoaded():
				self.wndLuckyDrawPromo.Open()
				return 1
			return 0

		def __OnLuckyDrawPromoClick(self):
			if self.wndLuckyDrawPromo:
				self.wndLuckyDrawPromo.Close()
			net.SendChatPacket("/lucky_draw 1")

		# Minimap gostergesi: etkinlik aktifken minimap solunda ikon
		def SetLuckyDrawIndicator(self, isActive):
			if isActive:
				if self.wndLuckyDrawIndicator is None:
					self.wndLuckyDrawIndicator = uiluckydraw.LuckyDrawMinimapIcon()
					self.wndLuckyDrawIndicator.SetClickEvent(ui.__mem_func__(self.__OnLuckyDrawIndicatorClick))
				self.wndLuckyDrawIndicator.Open()
			else:
				if self.wndLuckyDrawIndicator:
					self.wndLuckyDrawIndicator.Close()

		def __OnLuckyDrawIndicatorClick(self):
			net.SendChatPacket("/lucky_draw 1")

	if app.__BL_MULTI_LANGUAGE__:
		def LanguageChange(self):
			if self.dlgSystem:
				self.dlgSystem.LanguageChange()
	if app.__BL_MULTI_LANGUAGE_PREMIUM__:
		def __MakeFlagTooltip(self, arg):
			if not arg:
				return

			pos_x, pos_y = wndMgr.GetMousePosition()
			self.countryTooltip.ClearToolTip()
			self.countryTooltip.SetThinBoardSize(11 * len(arg))
			self.countryTooltip.SetToolTipPosition(pos_x, pos_y)
			self.countryTooltip.AppendTextLine(arg, 0xffffff00)
			self.countryTooltip.ShowToolTip()
		
		def MakeCountryTooltip(self, arg):
			self.__MakeFlagTooltip(uiScriptLocale.LOCALE_NAME_DICT.get(arg, ""))

		def MakeEmpireTooltip(self, arg):
			self.__MakeFlagTooltip(self.EMPIRE_NAME.get(arg, ""))
	if app.__BL_MULTI_LANGUAGE_ULTIMATE__:
		def LanguageChangeAnonymous(self):
			if self.dlgSystem:
				self.dlgSystem.LanguageChangeAnonymous()

	if app.ENABLE_EXCHANGE_LOG:
		def MakeExchangeLogWindow(self):
			if self.wndExchangeLog == None:
				self.wndExchangeLog = uiExchangeLog.ExchangeLog()
		def OpenExchangeLog(self):
			self.MakeExchangeLogWindow()
			if self.wndExchangeLog.IsShow():
				self.wndExchangeLog.Close()
			else:
				self.wndExchangeLog.Open()
		def ExchangeLogClear(self, playerCode):
			if self.wndExchangeLog:
				self.wndExchangeLog.Clear(playerCode)
		def ExchangeLogRefresh(self, isLogItemRefresh):
			if self.wndExchangeLog:
				if isLogItemRefresh:
					self.wndExchangeLog.RefreshItems(isLogItemRefresh)
				else:
					self.wndExchangeLog.Refresh()
		def ExchangeLogAppend(self, logID, ownerName, ownerGold, ownerIP, targetName, targetGold, targetIP, date):
			if self.wndExchangeLog:
				self.wndExchangeLog.ExchangeLogAppend(logID, ownerName, ownerGold, ownerIP, targetName, targetGold, targetIP, date)
		def ExchangeLogItemAppend(self, logID, itemPos, itemVnum, itemCount, metinSlot, attrType, attrValue, isOwnerItem):
			if self.wndExchangeLog:
				self.wndExchangeLog.ExchangeLogItemAppend(logID, itemPos, itemVnum, itemCount, metinSlot, attrType, attrValue, isOwnerItem)

	if app.KYGN_CHEST_INFO:
		def ShowChestRewardsWithVnum(self, chestVnum):
			if self.wndKygnChestInfo:
				self.wndKygnChestInfo.ShowChestRewardsWithVnum(chestVnum)

		def ClearChestRewardData(self):
			if self.wndKygnChestInfo:
				self.wndKygnChestInfo.ClearChest()
		def SetChestRewardData(self, vnum, count):
			if self.wndKygnChestInfo:
				self.wndKygnChestInfo.AddItem(vnum, count)
		def ShowChestRewardData(self):
			if self.wndKygnChestInfo:
				self.wndKygnChestInfo.Open()
	
	if app.ENABLE_WIKI:
		def MakeWiki(self):
			if self.wndWiki == None:
				self.wndWiki = uiWiki.EncyclopediaofGame()
				self.wndWiki.LoadGuidePage()
		def OpenWikiWindow(self):
			self.MakeWiki()
			if self.wndWiki.IsShow():
				self.wndWiki.Close()
			else:
				self.wndWiki.Open()

	if app.__GEM_SHOP__:
		def RefreshGemConvert(self, force_show):
			if not self.wndGemConvertShop:
				self.wndGemConvertShop = uiGem.ConvertWindow()
			if self.wndGemConvertShop.IsShow():
				self.wndGemConvertShop.Refresh()
				return
			if force_show:
				self.wndGemConvertShop.Open()

		def RefreshGem(self, force_show):
			if not self.wndGemShop:
				self.wndGemShop = uiGem.ShopWindow()
			if self.wndGemShop.IsShow():
				self.wndGemShop.Refresh()
				return
			if force_show:
				self.wndGemShop.Open()

	if app.AUTO_CHAT_ENABLE:
		def UpdateAutoChat(self, status):
			uiChat.SetStatusAutoChat(int(status))