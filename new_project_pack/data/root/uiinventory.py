import ui
import player
import mouseModule
import net
import app
import snd
import item
import chat
import exchange
import grp
import uiScriptLocale
import uiRefine
import uiAttachMetin
if app.ENABLE_EFSUN_CHANGE_DIALOG:
	import uiefsunchange
if app.ENABLE_KADIM_EFSUN_SYSTEM:
	import uiAttachBonus
import uiPickMoney
import uiCommon
import uiPrivateShopBuilder
import localeInfo
import constInfo
import ime
import wndMgr

if app.KYGN_CHEST_INFO:
	import chr

if app.ENABLE_CHEQUE_SYSTEM:
	import uiToolTip
	import uiPickETC

if app.ENABLE_ACCE_COSTUME_SYSTEM:
	import acce
from grid_delete import Grid
from _weakref import proxy

ITEM_MALL_BUTTON_ENABLE = True

ITEM_FLAG_APPLICABLE = 1 << 14

class CostumeWindow(ui.ScriptWindow):

	def __init__(self, wndInventory):
		import exception

		if not app.ENABLE_COSTUME_SYSTEM:
			exception.Abort("What do you do?")
			return

		if not wndInventory:
			exception.Abort("wndInventory parameter must be set to InventoryWindow")
			return

		ui.ScriptWindow.__init__(self)

		self.isLoaded = 0
		self.wndInventory = wndInventory;

		self.__LoadWindow()

	def __del__(self):
		ui.ScriptWindow.__del__(self)

	@ui.WindowDestroy
	def Destroy(self):
		self.ClearDictionary()
		self.wndInventory = None

	def Show(self):
		self.__LoadWindow()
		self.RefreshCostumeSlot()

		ui.ScriptWindow.Show(self)

	def Close(self):
		self.Hide()

	def __LoadWindow(self):
		if self.isLoaded == 1:
			return

		self.isLoaded = 1

		try:
			pyScrLoader = ui.PythonScriptLoader()
			pyScrLoader.LoadScriptFile(self, "UIScript/CostumeWindow.py")
		except:
			import exception
			exception.Abort("CostumeWindow.LoadWindow.LoadObject")

		try:
			wndEquip = self.GetChild("CostumeSlot")
			self.GetChild("TitleBar").SetCloseEvent(ui.__mem_func__(self.Close))

		except:
			import exception
			exception.Abort("CostumeWindow.LoadWindow.BindObject")

		## Equipment
		wndEquip.SetOverInItemEvent(ui.__mem_func__(self.wndInventory.OverInItem))
		wndEquip.SetOverOutItemEvent(ui.__mem_func__(self.wndInventory.OverOutItem))
		wndEquip.SetUnselectItemSlotEvent(ui.__mem_func__(self.wndInventory.UseItemSlot))
		wndEquip.SetUseSlotEvent(ui.__mem_func__(self.wndInventory.UseItemSlot))
		wndEquip.SetSelectEmptySlotEvent(ui.__mem_func__(self.wndInventory.SelectEmptySlot))
		wndEquip.SetSelectItemSlotEvent(ui.__mem_func__(self.wndInventory.SelectItemSlot))

		self.wndEquip = wndEquip

	def RefreshCostumeSlot(self):
		getItemVNum=player.GetItemIndex

		for i in xrange(item.COSTUME_SLOT_COUNT):
			slotNumber = item.COSTUME_SLOT_START + i
			self.wndEquip.SetItemSlot(slotNumber, getItemVNum(slotNumber), 0)

		if app.ENABLE_WEAPON_COSTUME_SYSTEM:
			self.wndEquip.SetItemSlot(item.COSTUME_SLOT_WEAPON, getItemVNum(item.COSTUME_SLOT_WEAPON), 0)
			
		# Eldiven slotu (WEAR_GLOVE=25, hucre 205) - Nazar Tilsimi kostum penceresinde
		self.wndEquip.SetItemSlot(180+25, getItemVNum(180+25), 0)
		# Kostum yuzugu slotu (WEAR_COSTUME_RING=26, hucre 206) - en alt slot
		self.wndEquip.SetItemSlot(180+26, getItemVNum(180+26), 0)

		self.wndEquip.RefreshSlot()

class BeltInventoryWindow(ui.ScriptWindow):

	def __init__(self, wndInventory):
		import exception

		if not app.ENABLE_NEW_EQUIPMENT_SYSTEM:
			exception.Abort("What do you do?")
			return

		if not wndInventory:
			exception.Abort("wndInventory parameter must be set to InventoryWindow")
			return

		ui.ScriptWindow.__init__(self)

		self.isLoaded = 0
		self.wndInventory = wndInventory

		self.wndBeltInventoryLayer = None
		self.wndBeltInventorySlot = None
		self.expandBtn = None
		self.minBtn = None

		self.__LoadWindow()

	def __del__(self):
		ui.ScriptWindow.__del__(self)

	@ui.WindowDestroy
	def Destroy(self):
		self.wndInventory = None

	def Show(self, openBeltSlot = False):
		self.__LoadWindow()
		self.RefreshSlot()

		ui.ScriptWindow.Show(self)

		if openBeltSlot:
			self.OpenInventory()
		else:
			self.CloseInventory()

	def Close(self):
		self.Hide()

	def IsOpeningInventory(self):
		if self.wndBeltInventoryLayer:
			return self.wndBeltInventoryLayer.IsShow()
		return False

	def OpenInventory(self):
		self.wndBeltInventoryLayer.Show()
		self.expandBtn.Hide()

		if localeInfo.IsARABIC() == 0:
			self.AdjustPositionAndSize()

	def CloseInventory(self):
		self.wndBeltInventoryLayer.Hide()
		self.expandBtn.Show()

		if localeInfo.IsARABIC() == 0:
			self.AdjustPositionAndSize()

	def GetBasePosition(self):
		x, y = self.wndInventory.GetGlobalPosition()
		return x - 148, y + 241

	def AdjustPositionAndSize(self):
		bx, by = self.GetBasePosition()

		if self.IsOpeningInventory():
			self.SetPosition(bx, by)
			self.SetSize(self.ORIGINAL_WIDTH, self.GetHeight())

		else:
			self.SetPosition(bx + 138, by);
			self.SetSize(10, self.GetHeight())

	def __LoadWindow(self):
		if self.isLoaded == 1:
			return

		self.isLoaded = 1

		try:
			pyScrLoader = ui.PythonScriptLoader()
			pyScrLoader.LoadScriptFile(self, "UIScript/BeltInventoryWindow.py")
		except:
			import exception
			exception.Abort("CostumeWindow.LoadWindow.LoadObject")

		try:
			self.ORIGINAL_WIDTH = self.GetWidth()
			wndBeltInventorySlot = self.GetChild("BeltInventorySlot")
			self.wndBeltInventoryLayer = self.GetChild("BeltInventoryLayer")
			self.expandBtn = self.GetChild("ExpandBtn")
			self.minBtn = self.GetChild("MinimizeBtn")

			self.expandBtn.SetEvent(ui.__mem_func__(self.OpenInventory))
			self.minBtn.SetEvent(ui.__mem_func__(self.CloseInventory))

			if localeInfo.IsARABIC() :
				self.expandBtn.SetPosition(self.expandBtn.GetWidth() - 2, 15)
				self.wndBeltInventoryLayer.SetPosition(self.wndBeltInventoryLayer.GetWidth() - 5, 0)
				self.minBtn.SetPosition(self.minBtn.GetWidth() + 3, 15)

			for i in xrange(item.BELT_INVENTORY_SLOT_COUNT):
				slotNumber = item.BELT_INVENTORY_SLOT_START + i
				wndBeltInventorySlot.SetCoverButton(slotNumber,	"d:/ymir work/ui/game/quest/slot_button_01.sub",\
												"d:/ymir work/ui/game/quest/slot_button_01.sub",\
												"d:/ymir work/ui/game/quest/slot_button_01.sub",\
												"d:/ymir work/ui/game/belt_inventory/slot_disabled.tga", False, False)

		except:
			import exception
			exception.Abort("CostumeWindow.LoadWindow.BindObject")

		## Equipment
		wndBeltInventorySlot.SetOverInItemEvent(ui.__mem_func__(self.wndInventory.OverInItem))
		wndBeltInventorySlot.SetOverOutItemEvent(ui.__mem_func__(self.wndInventory.OverOutItem))
		wndBeltInventorySlot.SetUnselectItemSlotEvent(ui.__mem_func__(self.wndInventory.UseItemSlot))
		wndBeltInventorySlot.SetUseSlotEvent(ui.__mem_func__(self.wndInventory.UseItemSlot))
		wndBeltInventorySlot.SetSelectEmptySlotEvent(ui.__mem_func__(self.wndInventory.SelectEmptySlot))
		wndBeltInventorySlot.SetSelectItemSlotEvent(ui.__mem_func__(self.wndInventory.SelectItemSlot))

		self.wndBeltInventorySlot = wndBeltInventorySlot

	def RefreshSlot(self):
		getItemVNum=player.GetItemIndex

		for i in xrange(item.BELT_INVENTORY_SLOT_COUNT):
			slotNumber = item.BELT_INVENTORY_SLOT_START + i
			self.wndBeltInventorySlot.SetItemSlot(slotNumber, getItemVNum(slotNumber), player.GetItemCount(slotNumber))
			self.wndBeltInventorySlot.SetAlwaysRenderCoverButton(slotNumber, True)

			avail = "0"

			if player.IsAvailableBeltInventoryCell(slotNumber):
				self.wndBeltInventorySlot.EnableCoverButton(slotNumber)
			else:
				self.wndBeltInventorySlot.DisableCoverButton(slotNumber)

		self.wndBeltInventorySlot.RefreshSlot()


class InventoryWindow(ui.ScriptWindow):

	USE_TYPE_TUPLE = ("USE_CLEAN_SOCKET", "USE_CHANGE_ATTRIBUTE", "USE_ADD_ATTRIBUTE", "USE_ADD_ATTRIBUTE2", "USE_ADD_ACCESSORY_SOCKET", "USE_PUT_INTO_ACCESSORY_SOCKET", "USE_PUT_INTO_BELT_SOCKET", "USE_PUT_INTO_RING_SOCKET")
	if app.ENABLE_USE_COSTUME_ATTR:
		USE_TYPE_TUPLE = tuple(list(USE_TYPE_TUPLE) + ["USE_CHANGE_COSTUME_ATTR", "USE_RESET_COSTUME_ATTR"])

	questionDialog = None
	tooltipItem = None
	wndCostume = None
	wndBelt = None
	dlgPickMoney = None
	interface = None
	if app.ENABLE_INVENTORY_SLOT_MARKING:
		bindWnds = []
	if app.ENABLE_CHEQUE_SYSTEM:
		dlgPickETC = None
	if app.ENABLE_CUBE_RENEWAL:
		wndCubeRenewal = None
	if app.WJ_NEW_DROP_DIALOG:
		wndItemDelete = None
	sellingSlotNumber = -1
	isLoaded = 0
	isOpenedCostumeWindowWhenClosingInventory = 0
	isOpenedBeltWindowWhenClosingInventory = 0

	def __init__(self):
		ui.ScriptWindow.__init__(self)

		self.isOpenedBeltWindowWhenClosingInventory = 0

		self.inventoryPageIndex = 0

		if app.ENABLE_ACCE_COSTUME_SYSTEM:
			self.wndAcceCombine = None
			self.wndAcceAbsorption = None

		if app.KYGN_CHEST_INFO:
			self.KygnChestReward = None

		self.__LoadWindow()

	def __del__(self):
		ui.ScriptWindow.__del__(self)

	def Show(self):
		self.__LoadWindow()

		ui.ScriptWindow.Show(self)

		if self.isOpenedCostumeWindowWhenClosingInventory and self.wndCostume:
			self.wndCostume.Show()

		if self.wndBelt:
			self.wndBelt.Show(self.isOpenedBeltWindowWhenClosingInventory)

	def BindInterfaceClass(self, interface):
		self.interface = interface
		if app.ENABLE_WON_EXCHANGE_WINDOW and self.interface and self.wndChequeSlot:
			self.wndChequeSlot.SetEvent(ui.__mem_func__(self.interface.ToggleWonExchangeWindow))

	if app.ENABLE_INVENTORY_SLOT_MARKING:
		def BindWindow(self, wnd):
			self.bindWnds.append(wnd)

	def __LoadWindow(self):
		if self.isLoaded == 1:
			return

		self.isLoaded = 1

		try:
			pyScrLoader = ui.PythonScriptLoader()

			if app.ENABLE_EXTEND_INVEN_SYSTEM:
				if not localeInfo.IsARABIC():
					pyScrLoader.LoadScriptFile(self, "UIScript/InventoryWindowEx.py")
				else:
					pyScrLoader.LoadScriptFile(self, uiScriptLocale.LOCALE_UISCRIPT_PATH + "InventoryWindow.py")
			else:
				pyScrLoader.LoadScriptFile(self, "UIScript/InventoryWindow.py")
		except:
			import exception
			exception.Abort("InventoryWindow.LoadWindow.LoadObject")

		try:
			wndItem = self.GetChild("ItemSlot")
			wndEquip = self.GetChild("EquipmentSlot")
			self.GetChild("TitleBar").SetCloseEvent(ui.__mem_func__(self.Close))
			self.wndMoney = self.GetChild("Money")
			self.wndMoneySlot = self.GetChild("Money_Slot")
			self.mallButton = self.GetChild2("MallButton")
			self.DSSButton = self.GetChild2("DSSButton")
			self.costumeButton = self.GetChild2("CostumeButton")

			if app.ENABLE_CHEQUE_SYSTEM:
				self.wndCheque = self.GetChild("Cheque")
				self.wndChequeSlot = self.GetChild("Cheque_Slot")

				self.wndMoneyIcon = self.GetChild("Money_Icon")
				self.wndChequeIcon = self.GetChild("Cheque_Icon")

				self.wndMoneyIcon.SetEvent(ui.__mem_func__(self.EventProgress), "mouse_over_in", 0)
				self.wndChequeIcon.SetEvent(ui.__mem_func__(self.EventProgress), "mouse_over_in", 1)

				self.wndMoneyIcon.SetEvent(ui.__mem_func__(self.EventProgress), "mouse_over_out", 0)
				self.wndChequeIcon.SetEvent(ui.__mem_func__(self.EventProgress), "mouse_over_out", 1)

				self.toolTip = uiToolTip.ToolTip()
				self.toolTip.ClearToolTip()


			self.inventoryTab = []
			for i in xrange(player.INVENTORY_PAGE_COUNT):
				self.inventoryTab.append(self.GetChild("Inventory_Tab_%02d" % (i+1)))

			self.equipmentTab = []
			self.equipmentTab.append(self.GetChild("Equipment_Tab_01"))
			self.equipmentTab.append(self.GetChild("Equipment_Tab_02"))

			if self.DSSButton and not app.ENABLE_DRAGON_SOUL_SYSTEM:
				self.DSSButton.Hide()
				self.DSSButton.Destroy()
				self.DSSButton = None

			if self.costumeButton and not app.ENABLE_COSTUME_SYSTEM:
				self.costumeButton.Hide()
				self.costumeButton.Destroy()
				self.costumeButton = None

			# Belt Inventory Window
			self.wndBelt = None

			if app.ENABLE_NEW_EQUIPMENT_SYSTEM:
				self.wndBelt = BeltInventoryWindow(self)

		except:
			import exception
			exception.Abort("InventoryWindow.LoadWindow.BindObject")

		## Item
		wndItem.SetSelectEmptySlotEvent(ui.__mem_func__(self.SelectEmptySlot))
		wndItem.SetSelectItemSlotEvent(ui.__mem_func__(self.SelectItemSlot))
		wndItem.SetUnselectItemSlotEvent(ui.__mem_func__(self.UseItemSlot))
		wndItem.SetUseSlotEvent(ui.__mem_func__(self.UseItemSlot))
		wndItem.SetOverInItemEvent(ui.__mem_func__(self.OverInItem))
		wndItem.SetOverOutItemEvent(ui.__mem_func__(self.OverOutItem))

		## Equipment
		wndEquip.SetSelectEmptySlotEvent(ui.__mem_func__(self.SelectEmptySlot))
		wndEquip.SetSelectItemSlotEvent(ui.__mem_func__(self.SelectItemSlot))
		wndEquip.SetUnselectItemSlotEvent(ui.__mem_func__(self.UseItemSlot))
		wndEquip.SetUseSlotEvent(ui.__mem_func__(self.UseItemSlot))
		wndEquip.SetOverInItemEvent(ui.__mem_func__(self.OverInItem))
		wndEquip.SetOverOutItemEvent(ui.__mem_func__(self.OverOutItem))

		## PickMoneyDialog
		dlgPickMoney = uiPickMoney.PickMoneyDialog()
		dlgPickMoney.LoadDialog()
		dlgPickMoney.Hide()

		## PickETCDialog
		if app.ENABLE_CHEQUE_SYSTEM:
			dlgPickETC = uiPickETC.PickETCDialog()
			dlgPickETC.LoadDialog()
			dlgPickETC.Hide()

		## RefineDialog
		self.refineDialog = uiRefine.RefineDialog()
		self.refineDialog.Hide()

		## AttachMetinDialog
		if app.ENABLE_INVENTORY_SLOT_MARKING:
			self.attachMetinDialog = uiAttachMetin.AttachMetinDialog(self)
			self.BindWindow(self.attachMetinDialog)
		else:
			self.attachMetinDialog = uiAttachMetin.AttachMetinDialog()
		self.attachMetinDialog.Hide()

		if app.ENABLE_KADIM_EFSUN_SYSTEM:
			self.attachBonusDialog = uiAttachBonus.AttachBonusDialog()
			self.attachBonusDialog.Hide()

		if app.ENABLE_EFSUN_CHANGE_DIALOG:
			self.efsunChangeDialog = uiefsunchange.EfsunChangeDialog()
			self.efsunChangeDialog.Hide()
		else:
			self.efsunChangeDialog = None

		## MoneySlot
		if app.ENABLE_CHEQUE_SYSTEM:
			self.wndChequeSlot.SetEvent(ui.__mem_func__(self.OpenPickMoneyDialog), 1)
			self.wndMoneySlot.SetEvent(ui.__mem_func__(self.OpenPickMoneyDialog), 0)
		else:
			self.wndMoneySlot.SetEvent(ui.__mem_func__(self.OpenPickMoneyDialog))

		for i in xrange(player.INVENTORY_PAGE_COUNT):
			self.inventoryTab[i].SAFE_SetEvent(self.SetInventoryPage, i)
		self.inventoryTab[0].Down()

		self.equipmentTab[0].SAFE_SetEvent(self.SetEquipmentPage, 0)
		self.equipmentTab[1].SAFE_SetEvent(self.SetEquipmentPage, 1)
		self.equipmentTab[0].Down()
		self.equipmentTab[0].Hide()
		self.equipmentTab[1].Hide()

		self.wndItem = wndItem
		self.wndEquip = wndEquip
		self.dlgPickMoney = dlgPickMoney

		if app.ENABLE_CHEQUE_SYSTEM:
			self.dlgPickETC = dlgPickETC

		# MallButton
		if self.mallButton:
			self.mallButton.SetEvent(ui.__mem_func__(self.ClickMallButton))

		if self.DSSButton:
			self.DSSButton.SetEvent(ui.__mem_func__(self.ClickDSSButton))

		# Costume Button
		if self.costumeButton:
			self.costumeButton.SetEvent(ui.__mem_func__(self.ClickCostumeButton))

		self.wndCostume = None

 		#####
		if app.ENABLE_HIGHLIGHT_NEW_ITEM:
			self.listHighlightedSlot = []

		if app.ENABLE_ACCE_COSTUME_SYSTEM:
			self.listHighlightedAcceSlot = []

		# Baska bir yere (ticaret / F5 sil-sat) konuldugu icin kirmiziya boyadigim slotlar (cikinca geri al)
		self.listHighlightedMarkSlot = []

		## Refresh
		self.SetInventoryPage(0)
		self.SetEquipmentPage(0)
		self.RefreshItemSlot()
		self.RefreshStatus()

	def OnMouseWheel(self, delta):
		if delta < 0:
			next_page = min(self.inventoryPageIndex+1, player.INVENTORY_PAGE_COUNT-1)
			self.SetInventoryPage(next_page)
			self.inventoryTab[next_page].Down()
		else:
			prev_page = max(self.inventoryPageIndex-1, 0)
			self.SetInventoryPage(prev_page)
			self.inventoryTab[prev_page].Down()
		return True

	@ui.WindowDestroy
	def Destroy(self):
		self.ClearDictionary()

		if self.dlgPickMoney:
			self.dlgPickMoney.Destroy()
			self.dlgPickMoney = 0

		if self.refineDialog:
			self.refineDialog.Destroy()
			self.refineDialog = 0

		if app.ENABLE_CHEQUE_SYSTEM and self.dlgPickETC:
			self.dlgPickETC.Destroy()
			self.dlgPickETC = 0

		if self.attachMetinDialog:
			self.attachMetinDialog.Destroy()
			self.attachMetinDialog = 0

		if app.ENABLE_KADIM_EFSUN_SYSTEM and self.attachBonusDialog:
			self.attachBonusDialog.Destroy()
			self.attachBonusDialog = 0

		if app.ENABLE_EFSUN_CHANGE_DIALOG and self.efsunChangeDialog:
			self.efsunChangeDialog.Destroy()
			self.efsunChangeDialog = 0

		self.tooltipItem = None
		self.wndItem = 0
		self.wndEquip = 0
		self.dlgPickMoney = 0
		self.wndMoney = 0
		self.wndMoneySlot = 0
		if app.ENABLE_CHEQUE_SYSTEM:
			self.wndCheque = 0
			self.wndChequeSlot = 0
			self.dlgPickETC = 0
		self.questionDialog = None
		self.mallButton = None
		self.DSSButton = None
		self.costumeButton = None
		self.wndDragonSoulRefine = None
		self.interface = None
		if app.ENABLE_INVENTORY_SLOT_MARKING:
			self.bindWnds = []

		if self.wndCostume:
			self.wndCostume.Destroy()
			self.wndCostume = None

		if self.wndBelt:
			self.wndBelt.Destroy()
			self.wndBelt = None

		if app.ENABLE_ACCE_COSTUME_SYSTEM:
			self.wndAcceCombine = None
			self.wndAcceAbsorption = None

		self.inventoryTab = []
		self.equipmentTab = []

	def Hide(self):
		if app.ENABLE_SOULBIND_SYSTEM:
			self.__CloseSealQuestionDialog()

		if constInfo.GET_ITEM_QUESTION_DIALOG_STATUS():
			self.OnCloseQuestionDialog()
			return
		if None != self.tooltipItem:
			self.tooltipItem.HideToolTip()

		if self.wndCostume:
			self.isOpenedCostumeWindowWhenClosingInventory = self.wndCostume.IsShow()
			self.wndCostume.Close()

		if self.wndBelt:
			self.isOpenedBeltWindowWhenClosingInventory = self.wndBelt.IsOpeningInventory()
			print("Is Opening Belt Inven?? ", self.isOpenedBeltWindowWhenClosingInventory)
			self.wndBelt.Close()

		if self.dlgPickMoney:
			self.dlgPickMoney.Close()

		if app.ENABLE_CHEQUE_SYSTEM:
			if self.dlgPickETC:
				self.dlgPickETC.Close()

		wndMgr.Hide(self.hWnd)


	def Close(self):
		self.Hide()

	def SetInventoryPage(self, page):
		self.inventoryPageIndex = page
		for i in xrange(player.INVENTORY_PAGE_COUNT):
			if i!=page:
				self.inventoryTab[i].SetUp()
		self.RefreshBagSlotWindow()

	def SetEquipmentPage(self, page):
		self.equipmentPageIndex = page
		self.equipmentTab[1-page].SetUp()
		self.RefreshEquipSlotWindow()

	def ClickMallButton(self):
		print("click_mall_button")
		net.SendChatPacket("/click_mall")

	# DSSButton
	def ClickDSSButton(self):
		print("click_dss_button")
		self.interface.ToggleDragonSoulWindow()

	def ClickCostumeButton(self):
		print("Click Costume Button")
		if self.wndCostume:
			if self.wndCostume.IsShow():
				self.wndCostume.Hide()
			else:
				self.wndCostume.Show()
		else:
			self.wndCostume = CostumeWindow(self)
			self.wndCostume.Show()

	def OpenPickMoneyDialog(self, focus_idx = 0):
		if mouseModule.mouseController.isAttached():
			attachedSlotPos = mouseModule.mouseController.GetAttachedSlotNumber()
			if player.SLOT_TYPE_SAFEBOX == mouseModule.mouseController.GetAttachedType():
				if player.ITEM_MONEY == mouseModule.mouseController.GetAttachedItemIndex():
					net.SendSafeboxWithdrawMoneyPacket(mouseModule.mouseController.GetAttachedItemCount())
					snd.PlaySound("sound/ui/money.wav")

			mouseModule.mouseController.DeattachObject()

		else:
			curMoney = player.GetElk()
			if app.ENABLE_CHEQUE_SYSTEM:
				curCheque = player.GetCheque()
				if curMoney <= 0 and curCheque <= 0:
					return
			else:
				curCheque = 1 # default money value
				if curMoney <= 0:
					return

			self.dlgPickMoney.SetTitleName(localeInfo.PICK_MONEY_TITLE)
			self.dlgPickMoney.SetAcceptEvent(ui.__mem_func__(self.OnPickMoney))
			self.dlgPickMoney.Open(curMoney, curCheque)
			if app.ENABLE_CHEQUE_SYSTEM:
				if focus_idx==0:
					self.dlgPickMoney.SetMaxCheque(3)
					self.dlgPickMoney.SetMax(9)
				else:
					self.dlgPickMoney.SetMax(9)
					self.dlgPickMoney.SetMaxCheque(3)
				self.dlgPickMoney.SetFocus(focus_idx)
			else:
				self.dlgPickMoney.SetMax(9)

	def OnPickMoney(self, money, cheque=0):
		mouseModule.mouseController.AttachMoney(self, player.SLOT_TYPE_INVENTORY, money, cheque)

	def OnPickItem(self, count):
		if app.ENABLE_CHEQUE_SYSTEM:
			itemSlotIndex = self.dlgPickETC.itemGlobalSlotIndex
		else:
			itemSlotIndex = self.dlgPickMoney.itemGlobalSlotIndex
		selectedItemVNum = player.GetItemIndex(itemSlotIndex)
		mouseModule.mouseController.AttachObject(self, player.SLOT_TYPE_INVENTORY, itemSlotIndex, selectedItemVNum, count)

	def __InventoryLocalSlotPosToGlobalSlotPos(self, local):
		if player.IsEquipmentSlot(local) or player.IsCostumeSlot(local) or (app.ENABLE_NEW_EQUIPMENT_SYSTEM and player.IsBeltInventorySlot(local)):
			return local

		return self.inventoryPageIndex*player.INVENTORY_PAGE_SIZE + local

	def GetInventoryPageIndex(self):
		return self.inventoryPageIndex

	if app.ENABLE_INVENTORY_SLOT_MARKING:
		def RefreshMarkSlots(self, localIndex=None):
			if not self.interface:
				return

			onTopWnd = self.interface.GetOnTopWindow()
			if localIndex:
				slotNumber = self.__InventoryLocalSlotPosToGlobalSlotPos(localIndex)
				if onTopWnd == player.ON_TOP_WND_NONE:
					self.wndItem.SetUsableSlotOnTopWnd(localIndex)

				elif onTopWnd == player.ON_TOP_WND_SHOP:
					if player.IsAntiFlagBySlot(slotNumber, item.ANTIFLAG_SELL):
						self.wndItem.SetUnusableSlotOnTopWnd(localIndex)
					else:
						self.wndItem.SetUsableSlotOnTopWnd(localIndex)

				elif onTopWnd == player.ON_TOP_WND_EXCHANGE:
					if player.IsAntiFlagBySlot(slotNumber, item.ANTIFLAG_GIVE):
						self.wndItem.SetUnusableSlotOnTopWnd(localIndex)
					else:
						self.wndItem.SetUsableSlotOnTopWnd(localIndex)

				elif onTopWnd == player.ON_TOP_WND_PRIVATE_SHOP:
					if player.IsAntiFlagBySlot(slotNumber, item.ITEM_ANTIFLAG_MYSHOP):
						self.wndItem.SetUnusableSlotOnTopWnd(localIndex)
					else:
						self.wndItem.SetUsableSlotOnTopWnd(localIndex)

				elif onTopWnd == player.ON_TOP_WND_SAFEBOX:
					if player.IsAntiFlagBySlot(slotNumber, item.ANTIFLAG_SAFEBOX):
						self.wndItem.SetUnusableSlotOnTopWnd(localIndex)
					else:
						self.wndItem.SetUsableSlotOnTopWnd(localIndex)

				return

			for i in xrange(player.INVENTORY_PAGE_SIZE):
				slotNumber = self.__InventoryLocalSlotPosToGlobalSlotPos(i)

				if onTopWnd == player.ON_TOP_WND_NONE:
					self.wndItem.SetUsableSlotOnTopWnd(i)

				elif onTopWnd == player.ON_TOP_WND_SHOP:
					if player.IsAntiFlagBySlot(slotNumber, item.ANTIFLAG_SELL):
						self.wndItem.SetUnusableSlotOnTopWnd(i)
					else:
						self.wndItem.SetUsableSlotOnTopWnd(i)

				elif onTopWnd == player.ON_TOP_WND_EXCHANGE:
					if player.IsAntiFlagBySlot(slotNumber, item.ANTIFLAG_GIVE):
						self.wndItem.SetUnusableSlotOnTopWnd(i)
					else:
						self.wndItem.SetUsableSlotOnTopWnd(i)

				elif onTopWnd == player.ON_TOP_WND_PRIVATE_SHOP:
					if player.IsAntiFlagBySlot(slotNumber, item.ITEM_ANTIFLAG_MYSHOP):
						self.wndItem.SetUnusableSlotOnTopWnd(i)
					else:
						self.wndItem.SetUsableSlotOnTopWnd(i)

				elif onTopWnd == player.ON_TOP_WND_SAFEBOX:
					if player.IsAntiFlagBySlot(slotNumber, item.ANTIFLAG_SAFEBOX):
						self.wndItem.SetUnusableSlotOnTopWnd(i)
					else:
						self.wndItem.SetUsableSlotOnTopWnd(i)

	def RefreshBagSlotWindow(self):
		getItemVNum=player.GetItemIndex
		getItemCount=player.GetItemCount
		setItemVNum=self.wndItem.SetItemSlot

		for i in xrange(player.INVENTORY_PAGE_SIZE):
			slotNumber = self.__InventoryLocalSlotPosToGlobalSlotPos(i)

			itemCount = getItemCount(slotNumber)
			if 0 == itemCount:
				self.wndItem.ClearSlot(i)
				continue
			elif 1 == itemCount:
				itemCount = 0

			itemVnum = getItemVNum(slotNumber)

			if app.__RENEWAL_SKILL_BOOK__:
				if itemVnum == 50300:
					if self.wndItem.SetSkillBookSlot(i, player.GetItemMetinSocket(slotNumber, 0), itemCount):
						continue

			setItemVNum(i, itemVnum, itemCount)

			if constInfo.IS_AUTO_POTION(itemVnum):
				metinSocket = [player.GetItemMetinSocket(slotNumber, j) for j in xrange(player.METIN_SOCKET_MAX_NUM)]

				isActivated = 0 != metinSocket[0]

				if isActivated:
					self.wndItem.ActivateSlot(i)
					potionType = 0
					if constInfo.IS_AUTO_POTION_HP(itemVnum):
						potionType = player.AUTO_POTION_TYPE_HP
					elif constInfo.IS_AUTO_POTION_SP(itemVnum):
						potionType = player.AUTO_POTION_TYPE_SP

					usedAmount = int(metinSocket[1])
					totalAmount = int(metinSocket[2])
					player.SetAutoPotionInfo(potionType, isActivated, (totalAmount - usedAmount), totalAmount, self.__InventoryLocalSlotPosToGlobalSlotPos(i))

				else:
					self.wndItem.DeactivateSlot(i)

			if app.ENABLE_ACCE_COSTUME_SYSTEM:
				slotNumberChecked = 0
				if not constInfo.IS_AUTO_POTION(itemVnum):
					if app.ENABLE_HIGHLIGHT_NEW_ITEM:
						if not slotNumber in self.listHighlightedSlot:
							self.wndItem.DeactivateSlot(i)
					else:
						self.wndItem.DeactivateSlot(i)

				for j in xrange(acce.WINDOW_MAX_MATERIALS):
					(isHere, iCell) = acce.GetAttachedItem(j)
					if isHere:
						if iCell == slotNumber:
							self.wndItem.ActivateSlot(i, (36.00 / 255.0), (222.00 / 255.0), (3.00 / 255.0), 1.0)
							if not slotNumber in self.listHighlightedAcceSlot:
								self.listHighlightedAcceSlot.append(slotNumber)

							slotNumberChecked = 1
					else:
						if slotNumber in self.listHighlightedAcceSlot and not slotNumberChecked:
							self.wndItem.DeactivateSlot(i)
							self.listHighlightedAcceSlot.remove(slotNumber)

			elif app.ENABLE_HIGHLIGHT_NEW_ITEM and not constInfo.IS_AUTO_POTION(itemVnum):
				if not slotNumber in self.listHighlightedSlot:
					self.wndItem.DeactivateSlot(i)

			if constInfo.ENABLE_ACTIVE_PET_SEAL_EFFECT and constInfo.IS_PET_SEAL(itemVnum):
				metinSocket = [player.GetItemMetinSocket(slotNumber, j) for j in xrange(player.METIN_SOCKET_MAX_NUM)]
				isActivated = 0 != metinSocket[2]
				if isActivated:
					self.wndItem.ActivateSlot(i)
				else:
					self.wndItem.DeactivateSlot(i)

			if app.ENABLE_INVENTORY_SLOT_MARKING:
				self.RefreshMarkSlots(i)

		self.wndItem.RefreshSlot()
		if app.ENABLE_HIGHLIGHT_NEW_ITEM:
			self.__RefreshHighlights()

		# Offline dukkan duzenlemede: pazara eklenen item'lerin envanter slotuna kirmizi overlay
		if app.ENABLE_OFFLINE_SHOP and constInfo.OFFLINE_SHOP_EDITING:
			for i in xrange(player.INVENTORY_PAGE_SIZE):
				slotNumber = self.__InventoryLocalSlotPosToGlobalSlotPos(i)
				if slotNumber in constInfo.OFFLINE_SHOP_ADDED_SLOTS:
					self.wndItem.ActivateSlot(i, 220.0 / 255.0, 52.0 / 255.0, 52.0 / 255.0, 0.62)
				else:
					self.wndItem.DeactivateSlot(i)

		# Baska bir yere (ticaret veya F5 hizli sil/sat) konulan kendi item'lerimin envanter slotuna kirmizi overlay
		# Offline pazar duzenleme overlay'i ile ayni anda calismaz (karsilikli dislama).
		if not (app.ENABLE_OFFLINE_SHOP and constInfo.OFFLINE_SHOP_EDITING):
			markedSlots = {}
			if constInfo.ENABLE_EXCHANGE_ITEM_HIGHLIGHT and exchange.isTrading():
				markedSlots.update(constInfo.EXCHANGE_GET_ADDED_SLOTS())
			if constInfo.ENABLE_ITEM_DELETE_HIGHLIGHT:
				markedSlots.update(constInfo.ITEM_DELETE_GET_INVEN_SLOTS())
			# Hicbir isaret yoksa ve temizlenecek kirmizi yoksa hic donme
			if markedSlots or self.listHighlightedMarkSlot:
				for i in xrange(player.INVENTORY_PAGE_SIZE):
					slotNumber = self.__InventoryLocalSlotPosToGlobalSlotPos(i)
					if slotNumber in markedSlots:
						self.wndItem.ActivateSlot(i, 220.0 / 255.0, 52.0 / 255.0, 52.0 / 255.0, 0.62)
						if not slotNumber in self.listHighlightedMarkSlot:
							self.listHighlightedMarkSlot.append(slotNumber)
					# Sadece BENIM boyadigim slotu geri al; auto-potion/yeni-item parlamasini bozma
					elif slotNumber in self.listHighlightedMarkSlot:
						self.wndItem.DeactivateSlot(i)
						self.listHighlightedMarkSlot.remove(slotNumber)

		if self.wndBelt:
			self.wndBelt.RefreshSlot()

		if app.ENABLE_INVENTORY_SLOT_MARKING:
			map(lambda wnd:wnd.RefreshLockedSlot(), self.bindWnds)

	if app.ENABLE_HIGHLIGHT_NEW_ITEM:
		def HighlightSlot(self, slot):
			if not slot in self.listHighlightedSlot:
				self.listHighlightedSlot.append(slot)

		def __RefreshHighlights(self):
			for i in xrange(player.INVENTORY_PAGE_SIZE):
				slotNumber = self.__InventoryLocalSlotPosToGlobalSlotPos(i)
				if slotNumber in self.listHighlightedSlot:
					self.wndItem.ActivateSlot(i)


	def SetItemSlotVnum(self, slotNumber):
		getItemVNum=player.GetItemIndex
		getItemCount=player.GetItemCount
		setItemVNum=self.wndEquip.SetItemSlot
		itemCount = getItemCount(slotNumber)
		if itemCount <= 1:
			itemCount = 0
		setItemVNum(slotNumber, getItemVNum(slotNumber), itemCount)
		return

	def RefreshEquipSlotWindow(self):
		SetItemSlotVnum = self.SetItemSlotVnum
		for i in xrange(player.EQUIPMENT_PAGE_COUNT):
			SetItemSlotVnum(player.EQUIPMENT_SLOT_START + i)

		if app.ENABLE_NEW_EQUIPMENT_SYSTEM and hasattr(item, "EQUIPMENT_BELT"):
			SetItemSlotVnum(item.EQUIPMENT_BELT)
		if app.ENABLE_PENDANT_SYSTEM and hasattr(item, "EQUIPMENT_PENDANT"):
			SetItemSlotVnum(item.EQUIPMENT_PENDANT)
		if app.ENABLE_GLOVE_SYSTEM and hasattr(item, "EQUIPMENT_GLOVE"):
			SetItemSlotVnum(item.EQUIPMENT_GLOVE)

		self.wndEquip.RefreshSlot()

		if self.wndCostume:
			self.wndCostume.RefreshCostumeSlot()

	def RefreshItemSlot(self):
		if app.ENABLE_EFSUN_CHANGE_DIALOG and self.efsunChangeDialog and self.efsunChangeDialog.IsShow():
			self.efsunChangeDialog.RefreshDisplay()
		if app.ENABLE_SOULBIND_SYSTEM:
			self.__RefreshSealQuestionDialog()
		self.RefreshBagSlotWindow()
		self.RefreshEquipSlotWindow()

	def RefreshStatus(self):
		money = player.GetElk()
		self.wndMoney.SetText(localeInfo.NumberToString(money) if app.ENABLE_CHEQUE_SYSTEM else localeInfo.NumberToMoneyString(money))
		if app.ENABLE_CHEQUE_SYSTEM:
			cheque = player.GetCheque()
			self.wndCheque.SetText(localeInfo.NumberToGoldNotText(cheque))

		if app.__GEM_SHOP__:
			wndGem = self.GetChild2("Gem")
			if wndGem:
				wndGem.SetText(localeInfo.NumberToString(player.GetGem()))

	def SetItemToolTip(self, tooltipItem):
		self.tooltipItem = tooltipItem

	if app.ENABLE_CHARACTER_CHEST:
		def __IsCharacterChestInventoryLocked(self):
			import uicharacterchest
			return uicharacterchest.IsCharacterChestInventoryLocked()

		def __BlockCharacterChestInventory(self):
			import uicharacterchest
			import mouseModule as mouseMod
			uicharacterchest.NotifyCharacterChestInventoryLocked()
			if mouseMod.mouseController.isAttached():
				mouseMod.mouseController.DeattachObject()

	def SellItem(self):
		if self.sellingSlotitemIndex == player.GetItemIndex(self.sellingSlotNumber):
			if self.sellingSlotitemCount == player.GetItemCount(self.sellingSlotNumber):
				net.SendShopSellPacketNew(self.sellingSlotNumber, self.questionDialog.count, player.INVENTORY)
				snd.PlaySound("sound/ui/money.wav")
		self.OnCloseQuestionDialog()

	def OnDetachMetinFromItem(self):
		if None == self.questionDialog:
			return

		#net.SendItemUseToItemPacket(self.questionDialog.sourcePos, self.questionDialog.targetPos)
		self.__SendUseItemToItemPacket(self.questionDialog.sourcePos, self.questionDialog.targetPos)
		self.OnCloseQuestionDialog()

	def OnCloseQuestionDialog(self):
		if not self.questionDialog:
			return

		self.questionDialog.Close()
		self.questionDialog = None
		constInfo.SET_ITEM_QUESTION_DIALOG_STATUS(0)

	## Slot Event
	def SelectEmptySlot(self, selectedSlotPos):
		if constInfo.GET_ITEM_QUESTION_DIALOG_STATUS() == 1:
			return

		if app.ENABLE_CHARACTER_CHEST and self.__IsCharacterChestInventoryLocked():
			self.__BlockCharacterChestInventory()
			return

		selectedSlotPos = self.__InventoryLocalSlotPosToGlobalSlotPos(selectedSlotPos)

		if mouseModule.mouseController.isAttached():

			attachedSlotType = mouseModule.mouseController.GetAttachedType()
			attachedSlotPos = mouseModule.mouseController.GetAttachedSlotNumber()
			attachedItemCount = mouseModule.mouseController.GetAttachedItemCount()
			attachedItemIndex = mouseModule.mouseController.GetAttachedItemIndex()

			if player.SLOT_TYPE_INVENTORY == attachedSlotType:
				#@fixme011 BEGIN (block ds equip)
				attachedInvenType = player.SlotTypeToInvenType(attachedSlotType)
				if player.IsDSEquipmentSlot(attachedInvenType, attachedSlotPos):
					mouseModule.mouseController.DeattachObject()
					return
				#@fixme011 END

				itemCount = player.GetItemCount(attachedSlotPos)
				attachedCount = mouseModule.mouseController.GetAttachedItemCount()
				self.__SendMoveItemPacket(attachedSlotPos, selectedSlotPos, attachedCount)

				if item.IsRefineScroll(attachedItemIndex):
					self.wndItem.SetUseMode(False)

			elif player.SLOT_TYPE_PRIVATE_SHOP == attachedSlotType:
				mouseModule.mouseController.RunCallBack("INVENTORY")

			elif player.SLOT_TYPE_SHOP == attachedSlotType:
				net.SendShopBuyPacket(attachedSlotPos)

			elif player.SLOT_TYPE_SAFEBOX == attachedSlotType:

				if player.ITEM_MONEY == attachedItemIndex:
					net.SendSafeboxWithdrawMoneyPacket(mouseModule.mouseController.GetAttachedItemCount())
					snd.PlaySound("sound/ui/money.wav")

				else:
					net.SendSafeboxCheckoutPacket(attachedSlotPos, selectedSlotPos)

			elif player.SLOT_TYPE_MALL == attachedSlotType:
				net.SendMallCheckoutPacket(attachedSlotPos, selectedSlotPos)

			mouseModule.mouseController.DeattachObject()

	def SelectItemSlot(self, itemSlotIndex):
		if constInfo.GET_ITEM_QUESTION_DIALOG_STATUS() == 1:
			return

		if app.ENABLE_CHARACTER_CHEST and self.__IsCharacterChestInventoryLocked():
			self.__BlockCharacterChestInventory()
			return

		itemSlotIndex = self.__InventoryLocalSlotPosToGlobalSlotPos(itemSlotIndex)

		if mouseModule.mouseController.isAttached():
			attachedSlotType = mouseModule.mouseController.GetAttachedType()
			attachedSlotPos = mouseModule.mouseController.GetAttachedSlotNumber()
			attachedItemVID = mouseModule.mouseController.GetAttachedItemIndex()

			if player.SLOT_TYPE_INVENTORY == attachedSlotType:
				#@fixme011 BEGIN (block ds equip)
				attachedInvenType = player.SlotTypeToInvenType(attachedSlotType)
				if player.IsDSEquipmentSlot(attachedInvenType, attachedSlotPos):
					mouseModule.mouseController.DeattachObject()
					return
				#@fixme011 END
				self.__DropSrcItemToDestItemInInventory(attachedItemVID, attachedSlotPos, itemSlotIndex)

			mouseModule.mouseController.DeattachObject()

		else:

			curCursorNum = app.GetCursor()
			if app.SELL == curCursorNum:
				self.__SellItem(itemSlotIndex)

			elif app.BUY == curCursorNum:
				chat.AppendChat(chat.CHAT_TYPE_INFO, localeInfo.SHOP_BUY_INFO)

			elif app.IsPressed(app.DIK_LALT):
				link = player.GetItemLink(itemSlotIndex)
				ime.PasteString(link)

			elif app.IsPressed(app.DIK_LSHIFT):
				itemCount = player.GetItemCount(itemSlotIndex)

				if app.ENABLE_CHEQUE_SYSTEM:
					if itemCount > 1:
						self.dlgPickETC.SetTitleName(localeInfo.PICK_ITEM_TITLE)
						self.dlgPickETC.SetAcceptEvent(ui.__mem_func__(self.OnPickItem))
						self.dlgPickETC.Open(itemCount)
						self.dlgPickETC.itemGlobalSlotIndex = itemSlotIndex
				else:
					if itemCount > 1:
						self.dlgPickMoney.SetTitleName(localeInfo.PICK_ITEM_TITLE)
						self.dlgPickMoney.SetAcceptEvent(ui.__mem_func__(self.OnPickItem))
						self.dlgPickMoney.Open(itemCount)
						self.dlgPickMoney.itemGlobalSlotIndex = itemSlotIndex
				#else:
					#selectedItemVNum = player.GetItemIndex(itemSlotIndex)
					#mouseModule.mouseController.AttachObject(self, player.SLOT_TYPE_INVENTORY, itemSlotIndex, selectedItemVNum)

			elif app.IsPressed(app.DIK_LCONTROL):
				itemIndex = player.GetItemIndex(itemSlotIndex)

				if True == item.CanAddToQuickSlotItem(itemIndex):
					player.RequestAddToEmptyLocalQuickSlot(player.SLOT_TYPE_INVENTORY, itemSlotIndex)
				else:
					chat.AppendChat(chat.CHAT_TYPE_INFO, localeInfo.QUICKSLOT_REGISTER_DISABLE_ITEM)

			else:
				selectedItemVNum = player.GetItemIndex(itemSlotIndex)
				itemCount = player.GetItemCount(itemSlotIndex)
				mouseModule.mouseController.AttachObject(self, player.SLOT_TYPE_INVENTORY, itemSlotIndex, selectedItemVNum, itemCount)

				if self.__IsUsableItemToItem(selectedItemVNum, itemSlotIndex):
					self.wndItem.SetUseMode(True)
				else:
					self.wndItem.SetUseMode(False)

				snd.PlaySound("sound/ui/pick.wav")

	if app.ENABLE_CHEQUE_SYSTEM:
		def OverInToolTip(self, arg):
			arglen = len(str(arg))
			pos_x, pos_y = wndMgr.GetMousePosition()

			self.toolTip.ClearToolTip()
			self.toolTip.SetThinBoardSize(11 * arglen)
			self.toolTip.SetToolTipPosition(pos_x + 5, pos_y - 5)
			self.toolTip.AppendTextLine(arg, 0xffffff00)
			self.toolTip.Show()

		def OverOutToolTip(self):
			self.toolTip.Hide()

		def EventProgress(self, event_type, idx):
			if "mouse_over_in" == str(event_type):
				if idx == 0 :
					self.OverInToolTip(localeInfo.CHEQUE_SYSTEM_UNIT_YANG)
				elif idx == 1 :
					self.OverInToolTip(localeInfo.CHEQUE_SYSTEM_UNIT_WON)
				else:
					return
			elif "mouse_over_out" == str(event_type) :
				self.OverOutToolTip()
			else:
				return

	def __DropSrcItemToDestItemInInventory(self, srcItemVID, srcItemSlotPos, dstItemSlotPos):
		if srcItemSlotPos == dstItemSlotPos:
			return

		# cyh itemseal 2013 11 08
		# Baglama / Ayirma Parsomeni gecerli hedefe birakildi: paket onay penceresinden sonra gider
		if app.ENABLE_SOULBIND_SYSTEM and self.__GetSoulbindScrollAction(srcItemVID, dstItemSlotPos):
			self.__OpenSealQuestionDialog(srcItemVID, srcItemSlotPos, dstItemSlotPos)

		# Parsomen gecersiz bir hedefe (dolu hucre) birakildi: sessiz bir tasima paketi yerine nedenini soyle
		elif app.ENABLE_SOULBIND_SYSTEM and self.__IsSoulbindScroll(srcItemVID) and not player.GetItemIndex(dstItemSlotPos) in (0, srcItemVID):
			chat.AppendChat(chat.CHAT_TYPE_INFO, self.__GetSoulbindScrollRefuseText(srcItemVID, dstItemSlotPos))

		elif item.IsRefineScroll(srcItemVID):
			if constInfo.ENABLE_SELF_STACK_SCROLLS and player.GetItemIndex(srcItemSlotPos) == player.GetItemIndex(dstItemSlotPos):
				self.__SendMoveItemPacket(srcItemSlotPos, dstItemSlotPos,0)
			else:
				self.RefineItem(srcItemSlotPos, dstItemSlotPos)
				self.wndItem.SetUseMode(False)

		# elif item.IsMetin(srcItemVID):
		elif item.IsMetin(srcItemVID) and not item.IsMetin(player.GetItemIndex(dstItemSlotPos)):
			self.AttachMetinToItem(srcItemSlotPos, dstItemSlotPos)

		elif item.IsDetachScroll(srcItemVID):
			self.DetachMetinFromItem(srcItemSlotPos, dstItemSlotPos)

		elif item.IsKey(srcItemVID):
			self.__SendUseItemToItemPacket(srcItemSlotPos, dstItemSlotPos)

		elif srcItemVID == 38103: # Appaloosa Cerezi: Nazar Tilsimi'na surukle -> sure uzat
			self.__SendUseItemToItemPacket(srcItemSlotPos, dstItemSlotPos)

		elif (player.GetItemFlags(srcItemSlotPos) & ITEM_FLAG_APPLICABLE) == ITEM_FLAG_APPLICABLE:
			self.__SendUseItemToItemPacket(srcItemSlotPos, dstItemSlotPos)

		elif item.GetUseType(srcItemVID) in self.USE_TYPE_TUPLE:
			if app.ENABLE_EFSUN_CHANGE_DIALOG and self.__TryOpenEfsunChangeDialog(srcItemVID, srcItemSlotPos, dstItemSlotPos):
				pass
			else:
				self.__SendUseItemToItemPacket(srcItemSlotPos, dstItemSlotPos)

		elif app.ENABLE_KADIM_EFSUN_SYSTEM and player.GetItemIndex(srcItemSlotPos) == 71189:
			if constInfo.ENABLE_SELF_STACK_SCROLLS and player.GetItemIndex(srcItemSlotPos) == player.GetItemIndex(dstItemSlotPos):
				self.__SendUseItemToItemPacket(srcItemSlotPos, dstItemSlotPos)
			else:
				self.AttachBonusToItem(srcItemSlotPos, dstItemSlotPos)

		elif constInfo.ENABLE_SELF_STACK_SCROLLS and srcItemVID in (71052,71051,71084,71085):
			self.__SendUseItemToItemPacket(srcItemSlotPos, dstItemSlotPos)

		else:
			#snd.PlaySound("sound/ui/drop.wav")

			if player.IsEquipmentSlot(dstItemSlotPos):

				if item.IsEquipmentVID(srcItemVID):
					self.__UseItem(srcItemSlotPos)

			else:
				self.__SendMoveItemPacket(srcItemSlotPos, dstItemSlotPos, 0)
				#net.SendItemMovePacket(srcItemSlotPos, dstItemSlotPos, 0)

	def __SellItem(self, itemSlotPos):
		if not player.IsEquipmentSlot(itemSlotPos):
			self.sellingSlotNumber = itemSlotPos
			itemIndex = player.GetItemIndex(itemSlotPos)
			itemCount = player.GetItemCount(itemSlotPos)


			self.sellingSlotitemIndex = itemIndex
			self.sellingSlotitemCount = itemCount

			item.SelectItem(itemIndex)
			## 20140220
			if item.IsAntiFlag(item.ANTIFLAG_SELL):
				popup = uiCommon.PopupDialog()
				popup.SetText(localeInfo.SHOP_CANNOT_SELL_ITEM)
				popup.SetAcceptEvent(self.__OnClosePopupDialog)
				popup.Open()
				self.popup = popup
				return

			itemPrice = item.GetISellItemPrice()

			if item.Is1GoldItem():
				itemPrice = itemCount / itemPrice
			else:
				itemPrice = itemPrice * itemCount

			if not app.ENABLE_NO_SELL_PRICE_DIVIDED_BY_5:
				# Seviye 40-59 ekipman /10; seviye 60+ silah /15, diger ekipman /10; gerisi /5
				sellDivisor = 5
				if item.GetItemType() in (item.ITEM_TYPE_WEAPON, item.ITEM_TYPE_ARMOR):
					itemLevelLimit = 0
					for limitIndex in xrange(item.LIMIT_MAX_NUM):
						(limitType, limitValue) = item.GetLimit(limitIndex)
						if item.LIMIT_LEVEL == limitType:
							itemLevelLimit = limitValue
							break
					if itemLevelLimit >= 40:
						if item.GetItemType() == item.ITEM_TYPE_WEAPON and itemLevelLimit >= 50:
							sellDivisor = 15
						else:
							sellDivisor = 10
				itemPrice /= sellDivisor

			item.GetItemName(itemIndex)
			itemName = item.GetItemName()

			self.questionDialog = uiCommon.QuestionDialog()
			self.questionDialog.SetText(localeInfo.DO_YOU_SELL_ITEM(itemName, itemCount, itemPrice))
			self.questionDialog.SetAcceptEvent(ui.__mem_func__(self.SellItem))
			self.questionDialog.SetCancelEvent(ui.__mem_func__(self.OnCloseQuestionDialog))
			self.questionDialog.Open()
			self.questionDialog.count = itemCount

			constInfo.SET_ITEM_QUESTION_DIALOG_STATUS(1)

	def __OnClosePopupDialog(self):
		self.pop = None

	def RefineItem(self, scrollSlotPos, targetSlotPos):

		scrollIndex = player.GetItemIndex(scrollSlotPos)
		targetIndex = player.GetItemIndex(targetSlotPos)

		if player.REFINE_OK != player.CanRefine(scrollIndex, targetSlotPos):
			return

		if app.ENABLE_REFINE_RENEWAL:
			constInfo.AUTO_REFINE_TYPE = 1
			constInfo.AUTO_REFINE_DATA["ITEM"][0] = scrollSlotPos
			constInfo.AUTO_REFINE_DATA["ITEM"][1] = targetSlotPos
			constInfo.AUTO_REFINE_RESET = 1

		###########################################################
		self.__SendUseItemToItemPacket(scrollSlotPos, targetSlotPos)
		#net.SendItemUseToItemPacket(scrollSlotPos, targetSlotPos)
		return

	def DetachMetinFromItem(self, scrollSlotPos, targetSlotPos):
		scrollIndex = player.GetItemIndex(scrollSlotPos)
		targetIndex = player.GetItemIndex(targetSlotPos)

		if not player.CanDetach(scrollIndex, targetSlotPos):
			if app.ENABLE_ACCE_COSTUME_SYSTEM:
				item.SelectItem(scrollIndex)
				if item.GetValue(0) == acce.CLEAN_ATTR_VALUE0:
					chat.AppendChat(chat.CHAT_TYPE_INFO, localeInfo.ACCE_FAILURE_CLEAN)
				else:
					chat.AppendChat(chat.CHAT_TYPE_INFO, localeInfo.REFINE_FAILURE_METIN_INSEPARABLE_ITEM)
			else:
				chat.AppendChat(chat.CHAT_TYPE_INFO, localeInfo.REFINE_FAILURE_METIN_INSEPARABLE_ITEM)
			return

		self.questionDialog = uiCommon.QuestionDialog()
		self.questionDialog.SetText(localeInfo.REFINE_DO_YOU_SEPARATE_METIN)
		if app.ENABLE_ACCE_COSTUME_SYSTEM:
			item.SelectItem(targetIndex)
			if item.GetItemType() == item.ITEM_TYPE_COSTUME and item.GetItemSubType() == item.COSTUME_TYPE_ACCE:
				item.SelectItem(scrollIndex)
				if item.GetValue(0) == acce.CLEAN_ATTR_VALUE0:
					self.questionDialog.SetText(localeInfo.ACCE_DO_YOU_CLEAN)

		self.questionDialog.SetAcceptEvent(ui.__mem_func__(self.OnDetachMetinFromItem))
		self.questionDialog.SetCancelEvent(ui.__mem_func__(self.OnCloseQuestionDialog))
		self.questionDialog.Open()
		self.questionDialog.sourcePos = scrollSlotPos
		self.questionDialog.targetPos = targetSlotPos

	def AttachMetinToItem(self, metinSlotPos, targetSlotPos):
		metinIndex = player.GetItemIndex(metinSlotPos)
		targetIndex = player.GetItemIndex(targetSlotPos)

		item.SelectItem(metinIndex)
		itemName = item.GetItemName()

		result = player.CanAttachMetin(metinIndex, targetSlotPos)

		if player.ATTACH_METIN_NOT_MATCHABLE_ITEM == result:
			chat.AppendChat(chat.CHAT_TYPE_INFO, localeInfo.REFINE_FAILURE_CAN_NOT_ATTACH(itemName))

		if player.ATTACH_METIN_NO_MATCHABLE_SOCKET == result:
			chat.AppendChat(chat.CHAT_TYPE_INFO, localeInfo.REFINE_FAILURE_NO_SOCKET(itemName))

		elif player.ATTACH_METIN_NOT_EXIST_GOLD_SOCKET == result:
			chat.AppendChat(chat.CHAT_TYPE_INFO, localeInfo.REFINE_FAILURE_NO_GOLD_SOCKET(itemName))

		elif player.ATTACH_METIN_CANT_ATTACH_TO_EQUIPMENT == result:
			chat.AppendChat(chat.CHAT_TYPE_INFO, localeInfo.REFINE_FAILURE_EQUIP_ITEM)

		if player.ATTACH_METIN_OK != result:
			return

		self.attachMetinDialog.Open(metinSlotPos, targetSlotPos)



	if app.ENABLE_KADIM_EFSUN_SYSTEM:
		def OnUpdate(self):
			if self.attachBonusDialog:
				if self.attachBonusDialog.IsShow():
					self.attachBonusDialog.Update()

		def AttachBonusToItem(self, sourceSlotPos, targetSlotPos):
			targetIndex = player.GetItemIndex(targetSlotPos)
			item.SelectItem(targetIndex)
			if item.GetItemType() not in (item.ITEM_TYPE_WEAPON, item.ITEM_TYPE_ARMOR):
				return False
			self.attachBonusDialog.Open(sourceSlotPos, targetSlotPos)

	def OverOutItem(self):
		self.wndItem.SetUsableItem(False)
		if None != self.tooltipItem:
			self.tooltipItem.HideToolTip()

	def OverInItem(self, overSlotPos):
		overSlotPosGlobal = self.__InventoryLocalSlotPosToGlobalSlotPos(overSlotPos)
		self.wndItem.SetUsableItem(False)


		if app.ENABLE_HIGHLIGHT_NEW_ITEM and overSlotPosGlobal in self.listHighlightedSlot:
			self.listHighlightedSlot.remove(overSlotPosGlobal)
			self.wndItem.DeactivateSlot(overSlotPos)


		if mouseModule.mouseController.isAttached():
			attachedItemType = mouseModule.mouseController.GetAttachedType()
			if player.SLOT_TYPE_INVENTORY == attachedItemType:

				attachedSlotPos = mouseModule.mouseController.GetAttachedSlotNumber()
				attachedItemVNum = mouseModule.mouseController.GetAttachedItemIndex()

				if attachedItemVNum==player.ITEM_MONEY: # @fixme005
					pass
				elif self.__CanUseSrcItemToDstItem(attachedItemVNum, attachedSlotPos, overSlotPosGlobal):
					self.wndItem.SetUsableItem(True)
					self.ShowToolTip(overSlotPosGlobal)
					return

		self.ShowToolTip(overSlotPosGlobal)


	def __IsUsableItemToItem(self, srcItemVNum, srcSlotPos):
		if item.IsRefineScroll(srcItemVNum):
			return True
		elif app.ENABLE_SOULBIND_SYSTEM and self.__IsSoulbindScroll(srcItemVNum):
			return True
		elif item.IsMetin(srcItemVNum):
			return True
		elif item.IsDetachScroll(srcItemVNum):
			return True
		elif item.IsKey(srcItemVNum):
			return True
		elif srcItemVNum == 38103: # Appaloosa Cerezi
			return True
		elif (player.GetItemFlags(srcSlotPos) & ITEM_FLAG_APPLICABLE) == ITEM_FLAG_APPLICABLE:
			return True
		elif app.ENABLE_KADIM_EFSUN_SYSTEM and srcItemVNum == 71189:
			return True
		elif constInfo.ENABLE_SELF_STACK_SCROLLS and srcItemVNum in (71052,71051,71084,71085):
			return True
		else:
			if item.GetUseType(srcItemVNum) in self.USE_TYPE_TUPLE:
				return True

		return False

	# Server ENABLE_EXTENSION_SEAL_COSTUME kurali ile ayni: 71202 veya govde/sac/silah kostumu (binek haric)
	def __CanUseExtensionSeal(self, dstSlotPos):
		dstItemVNum = player.GetItemIndex(dstSlotPos)
		if dstItemVNum == 71202:
			return True
		if dstItemVNum == 0:
			return False

		item.SelectItem(dstItemVNum)
		if item.GetItemType() != item.ITEM_TYPE_COSTUME:
			return False

		allowedSubTypes = [item.COSTUME_TYPE_BODY, item.COSTUME_TYPE_HAIR]
		if app.ENABLE_WEAPON_COSTUME_SYSTEM:
			allowedSubTypes.append(item.COSTUME_TYPE_WEAPON)

		return item.GetItemSubType() in allowedSubTypes

	def __CanUseSrcItemToDstItem(self, srcItemVNum, srcSlotPos, dstSlotPos):
		if srcSlotPos == dstSlotPos:
			return False

		if item.IsRefineScroll(srcItemVNum):
			if player.REFINE_OK == player.CanRefine(srcItemVNum, dstSlotPos):
				return True
			elif constInfo.ENABLE_SELF_STACK_SCROLLS and player.GetItemIndex(dstSlotPos) == srcItemVNum:
				return True
		elif item.IsMetin(srcItemVNum):
			if player.ATTACH_METIN_OK == player.CanAttachMetin(srcItemVNum, dstSlotPos):
				return True
		elif item.IsDetachScroll(srcItemVNum):
			if player.DETACH_METIN_OK == player.CanDetach(srcItemVNum, dstSlotPos):
				return True
		elif item.IsKey(srcItemVNum):
			if player.CanUnlock(srcItemVNum, dstSlotPos):
				return True
		elif app.ENABLE_SOULBIND_SYSTEM and self.__IsSoulbindScroll(srcItemVNum):
			if self.__GetSoulbindScrollAction(srcItemVNum, dstSlotPos):
				return True

		elif srcItemVNum == 38103: # Uzatma Muhru -> Nazar Tilsimi + kostum (govde/sac/silah)
			if self.__CanUseExtensionSeal(dstSlotPos):
				return True

		elif (player.GetItemFlags(srcSlotPos) & ITEM_FLAG_APPLICABLE) == ITEM_FLAG_APPLICABLE:
			return True

		elif app.ENABLE_KADIM_EFSUN_SYSTEM and srcItemVNum == 71189:
			if self.__CanPutNewAttribute(dstSlotPos):
				return True

		elif constInfo.ENABLE_SELF_STACK_SCROLLS and srcItemVNum in (71052,71051,71084,71085):
			return True

		else:
			useType=item.GetUseType(srcItemVNum)

			if "USE_CLEAN_SOCKET" == useType:
				if self.__CanCleanBrokenMetinStone(dstSlotPos):
					return True
			elif "USE_CHANGE_ATTRIBUTE" == useType:
				if self.__CanChangeItemAttrList(dstSlotPos):
					return True
			elif "USE_ADD_ATTRIBUTE" == useType:
				if self.__CanAddItemAttr(dstSlotPos):
					return True
			elif "USE_ADD_ATTRIBUTE2" == useType:
				if self.__CanAddItemAttr(dstSlotPos):
					return True
			elif "USE_ADD_ACCESSORY_SOCKET" == useType:
				if self.__CanAddAccessorySocket(dstSlotPos):
					return True
			elif "USE_PUT_INTO_ACCESSORY_SOCKET" == useType:
				if self.__CanPutAccessorySocket(dstSlotPos, srcItemVNum):
					return True;
			elif "USE_PUT_INTO_BELT_SOCKET" == useType:
				dstItemVNum = player.GetItemIndex(dstSlotPos)
				print("USE_PUT_INTO_BELT_SOCKET", srcItemVNum, dstItemVNum)

				item.SelectItem(dstItemVNum)

				if item.ITEM_TYPE_BELT == item.GetItemType():
					return True
			elif app.ENABLE_USE_COSTUME_ATTR and "USE_CHANGE_COSTUME_ATTR" == useType:
				if self.__CanChangeCostumeAttrList(dstSlotPos):
					return True
			elif app.ENABLE_USE_COSTUME_ATTR and "USE_RESET_COSTUME_ATTR" == useType:
				if self.__CanResetCostumeAttr(dstSlotPos):
					return True

		return False

	## ENABLE_SOULBIND_SYSTEM: Baglama / Ayirma Parsomeni (item.IsSealScroll / item.IsUnSealScroll)
	def __IsSoulbindScroll(self, itemVNum):
		if not app.ENABLE_SOULBIND_SYSTEM:
			return False

		# Yari guncel client: gereken C fonksiyonlari yoksa ozellik sessizce kapali kalir
		if not (hasattr(item, "IsSealScroll") and hasattr(item, "IsUnSealScroll") and hasattr(player, "GetItemSealDate")):
			return False

		if item.IsSealScroll(itemVNum) or item.IsUnSealScroll(itemVNum):
			return True

		return False

	# Sunucudaki parsomen kontrolunun aynasi (scrollVNum = parsomen vnum, dstSlotPos = hedef hucre).
	# Donus: 0 = gecersiz hedef, 1 = ruha bagla, 2 = suren ayirma islemini iptal et, 3 = ayirma islemini baslat
	def __GetSoulbindScrollAction(self, scrollVNum, dstSlotPos):
		if not self.__IsSoulbindScroll(scrollVNum):
			return 0

		# Sadece canta hucreleri: giyili esya, kostum ve kemer hucrelerini sunucu reddeder
		if dstSlotPos < 0 or dstSlotPos >= player.EQUIPMENT_SLOT_START:
			return 0

		dstItemVNum = player.GetItemIndex(dstSlotPos)
		if dstItemVNum == 0:
			return 0

		item.SelectItem(dstItemVNum)

		if not item.GetItemType() in (item.ITEM_TYPE_WEAPON, item.ITEM_TYPE_ARMOR, item.ITEM_TYPE_COSTUME):
			return 0

		# Ust uste konabilen esya ruha baglanamaz
		if item.IsFlag(item.ITEM_FLAG_STACKABLE) or player.GetItemCount(dstSlotPos) > 1:
			return 0

		sealDefault = getattr(item, "E_SEAL_DATE_DEFAULT_TIMESTAMP", 0)
		sealUnlimited = getattr(item, "E_SEAL_DATE_UNLIMITED_TIMESTAMP", -1)
		sealDate = player.GetItemSealDate(player.INVENTORY, dstSlotPos)

		if item.IsSealScroll(scrollVNum):
			if sealDate == sealDefault:
				return 1
			elif sealDate > 0:
				return 2
		elif sealDate == sealUnlimited:
			return 3

		return 0

	# Gecersiz hedef icin aciklama metni (sunucudaki ret mesajlariyla ayni anlam). Yalnizca
	# __GetSoulbindScrollAction 0 dondugunde ve hedef hucre dolu oldugunda cagrilir.
	def __GetSoulbindScrollRefuseText(self, scrollVNum, dstSlotPos):
		if dstSlotPos < 0 or dstSlotPos >= player.EQUIPMENT_SLOT_START:
			return getattr(localeInfo, "SOULBIND_REFUSE_BAG_ONLY", "Parsomen yalnizca cantadaki esyalarda kullanilabilir.")

		item.SelectItem(player.GetItemIndex(dstSlotPos))

		if not item.GetItemType() in (item.ITEM_TYPE_WEAPON, item.ITEM_TYPE_ARMOR, item.ITEM_TYPE_COSTUME):
			return getattr(localeInfo, "SOULBIND_REFUSE_TYPE", "Bu esya ruha baglanamaz.")
		if item.IsFlag(item.ITEM_FLAG_STACKABLE) or player.GetItemCount(dstSlotPos) > 1:
			return getattr(localeInfo, "SOULBIND_REFUSE_TYPE", "Bu esya ruha baglanamaz.")

		if item.IsSealScroll(scrollVNum):
			return getattr(localeInfo, "SOULBIND_REFUSE_ALREADY", "Bu esya zaten ruha bagli.")
		if player.GetItemSealDate(player.INVENTORY, dstSlotPos) > 0:
			return getattr(localeInfo, "SOULBIND_REFUSE_UNSEALING", "Bu esyanin ayirma islemi zaten suruyor.")
		return getattr(localeInfo, "SOULBIND_REFUSE_NOT_SEALED", "Bu esya ruha bagli degil.")

	def __OpenSealQuestionDialog(self, scrollVNum, scrollSlotPos, targetSlotPos):
		action = self.__GetSoulbindScrollAction(scrollVNum, targetSlotPos)
		if 0 == action:
			return

		targetVNum = player.GetItemIndex(targetSlotPos)
		item.SelectItem(targetVNum)
		itemName = item.GetItemName()

		if 1 == action:
			text1 = getattr(localeInfo, "SOULBIND_SEAL_QUESTION1", "%s ruha baglansin mi?")
			text2 = getattr(localeInfo, "SOULBIND_SEAL_QUESTION2", "Bagli esya takas edilemez, satilamaz, yukseltilemez ve efsunlanamaz.")
		elif 2 == action:
			text1 = getattr(localeInfo, "SOULBIND_RESEAL_QUESTION1", "%s yeniden ruha baglansin mi?")
			text2 = getattr(localeInfo, "SOULBIND_RESEAL_QUESTION2", "Suren ayirma islemi iptal edilir.")
		else:
			text1 = getattr(localeInfo, "SOULBIND_UNSEAL_QUESTION1", "%s ruhtan ayrilsin mi?")
			text2 = getattr(localeInfo, "SOULBIND_UNSEAL_QUESTION2", "Ayirma hemen bitmez, sure dolana kadar esya bagli kalir.")

		try:
			text1 = text1 % itemName
		except (TypeError, ValueError):
			pass

		# Onceki onay penceresi (varsa) yenisiyle degisir; durum bayragi (ITEM_QUESTION_DIALOG_STATUS) kullanilmaz,
		# bunun yerine kabul aninda hucreler yeniden dogrulanir.
		questionDialog = uiCommon.QuestionDialog2()
		questionDialog.SetText1(text1)
		questionDialog.SetText2(text2)
		questionDialog.SetWidth(max(460, 6 * max(len(text1), len(text2)) + 60))
		questionDialog.SetAcceptEvent(ui.__mem_func__(self.__OnAcceptSealQuestionDialog))
		questionDialog.SetCancelEvent(ui.__mem_func__(self.__CloseSealQuestionDialog))
		questionDialog.sealAction = action
		questionDialog.sealScrollPos = scrollSlotPos
		questionDialog.sealScrollVNum = scrollVNum
		questionDialog.sealTargetPos = targetSlotPos
		questionDialog.sealTargetSignature = self.__GetSealTargetSignature(targetSlotPos)
		questionDialog.Open()
		self.questionDialog = questionDialog

	# Hedef hucredeki esyanin izi: vnum + taslar + efsunlar. Ayni hucreye ayni vnum ile baska bir esya gelirse
	# (ornegin giyili esya ile yer degistirme) onay penceresi gecersiz sayilir.
	def __GetSealTargetSignature(self, slotPos):
		metinSlot = [player.GetItemMetinSocket(slotPos, i) for i in xrange(player.METIN_SOCKET_MAX_NUM)]
		attrSlot = [player.GetItemAttribute(slotPos, i) for i in xrange(player.ATTRIBUTE_SLOT_MAX_NUM)]
		return (player.GetItemIndex(slotPos), metinSlot, attrSlot)

	def __IsSealQuestionDialog(self):
		if not self.questionDialog:
			return False
		return hasattr(self.questionDialog, "sealTargetPos")

	# Sadece parsomen onay penceresini kapatir; diger onay pencerelerine ve durum bayragina dokunmaz
	def __CloseSealQuestionDialog(self):
		if not self.__IsSealQuestionDialog():
			return

		self.questionDialog.Close()
		self.questionDialog = None

	def __IsSealQuestionDialogValid(self):
		questionDialog = self.questionDialog

		if player.GetItemIndex(questionDialog.sealScrollPos) != questionDialog.sealScrollVNum:
			return False
		if self.__GetSealTargetSignature(questionDialog.sealTargetPos) != questionDialog.sealTargetSignature:
			return False
		if self.__GetSoulbindScrollAction(questionDialog.sealScrollVNum, questionDialog.sealTargetPos) != questionDialog.sealAction:
			return False

		return True

	# Envanter yenilendiginde: pencere gizlendiyse (ESC) ya da hucreler degistiyse onay penceresi dusurulur
	def __RefreshSealQuestionDialog(self):
		if not self.__IsSealQuestionDialog():
			return

		if not self.questionDialog.IsShow() or not self.__IsSealQuestionDialogValid():
			self.__CloseSealQuestionDialog()

	def __OnAcceptSealQuestionDialog(self):
		if not self.__IsSealQuestionDialog():
			return

		scrollSlotPos = self.questionDialog.sealScrollPos
		targetSlotPos = self.questionDialog.sealTargetPos

		# Pencere acikken hucreler degismis olabilir: paket gitmeden once yeniden dogrula
		isValid = self.__IsSealQuestionDialogValid()
		self.__CloseSealQuestionDialog()

		if isValid:
			self.__SendUseItemToItemPacket(scrollSlotPos, targetSlotPos)

	def __CanCleanBrokenMetinStone(self, dstSlotPos):
		dstItemVNum = player.GetItemIndex(dstSlotPos)
		if dstItemVNum == 0:
			return False

		item.SelectItem(dstItemVNum)

		if item.ITEM_TYPE_WEAPON != item.GetItemType():
			return False

		for i in xrange(player.METIN_SOCKET_MAX_NUM):
			if player.GetItemMetinSocket(dstSlotPos, i) == constInfo.ERROR_METIN_STONE:
				return True

		return False

	def __TryOpenEfsunChangeDialog(self, srcItemVID, srcItemSlotPos, dstItemSlotPos):
		if not self.efsunChangeDialog:
			return False

		useType = item.GetUseType(srcItemVID)
		if useType not in ("USE_CHANGE_ATTRIBUTE", "USE_CHANGE_ATTRIBUTE2"):
			return False

		if not self.__CanChangeItemAttrList(dstItemSlotPos):
			return False

		self.efsunChangeDialog.Open(srcItemSlotPos, dstItemSlotPos)
		return True

	if app.ENABLE_KADIM_EFSUN_SYSTEM:
		def __CanPutNewAttribute(self, dstSlotPos):
			dstItemVNum = player.GetItemIndex(dstSlotPos)

			if dstItemVNum == 0:
				return False

			item.SelectItem(dstItemVNum)

			if not item.GetItemType() in (item.ITEM_TYPE_WEAPON, item.ITEM_TYPE_ARMOR):
				return False

			return True

	def __CanChangeItemAttrList(self, dstSlotPos):
		dstItemVNum = player.GetItemIndex(dstSlotPos)
		if dstItemVNum == 0:
			return False

		item.SelectItem(dstItemVNum)

		if not item.GetItemType() in (item.ITEM_TYPE_WEAPON, item.ITEM_TYPE_ARMOR):
			return False

		for i in xrange(player.METIN_SOCKET_MAX_NUM):
			if player.GetItemAttribute(dstSlotPos, i)[0] != 0:
				return True

		return False

	if app.ENABLE_USE_COSTUME_ATTR:
		def __CanChangeCostumeAttrList(self, dstSlotPos):
			dstItemVNum = player.GetItemIndex(dstSlotPos)
			if dstItemVNum == 0:
				return False

			item.SelectItem(dstItemVNum)

			if item.GetItemType() != item.ITEM_TYPE_COSTUME:
				return False

			for i in xrange(player.METIN_SOCKET_MAX_NUM):
				if player.GetItemAttribute(dstSlotPos, i)[0] != 0:
					return True

			return False

		def __CanResetCostumeAttr(self, dstSlotPos):
			dstItemVNum = player.GetItemIndex(dstSlotPos)
			if dstItemVNum == 0:
				return False

			item.SelectItem(dstItemVNum)

			if item.GetItemType() != item.ITEM_TYPE_COSTUME:
				return False

			for i in xrange(player.METIN_SOCKET_MAX_NUM):
				if player.GetItemAttribute(dstSlotPos, i)[0] != 0:
					return True

			return False

	def __CanPutAccessorySocket(self, dstSlotPos, mtrlVnum):
		dstItemVNum = player.GetItemIndex(dstSlotPos)
		if dstItemVNum == 0:
			return False

		item.SelectItem(dstItemVNum)

		if item.GetItemType() != item.ITEM_TYPE_ARMOR:
			return False

		if not item.GetItemSubType() in (item.ARMOR_WRIST, item.ARMOR_NECK, item.ARMOR_EAR):
			return False

		curCount = player.GetItemMetinSocket(dstSlotPos, 0)
		maxCount = player.GetItemMetinSocket(dstSlotPos, 1)

		if mtrlVnum != constInfo.GET_ACCESSORY_MATERIAL_VNUM(dstItemVNum, item.GetItemSubType()):
			return False

		if curCount>=maxCount:
			return False

		return True

	def __CanAddAccessorySocket(self, dstSlotPos):
		dstItemVNum = player.GetItemIndex(dstSlotPos)
		if dstItemVNum == 0:
			return False

		item.SelectItem(dstItemVNum)

		if item.GetItemType() != item.ITEM_TYPE_ARMOR:
			return False

		if not item.GetItemSubType() in (item.ARMOR_WRIST, item.ARMOR_NECK, item.ARMOR_EAR):
			return False

		curCount = player.GetItemMetinSocket(dstSlotPos, 0)
		maxCount = player.GetItemMetinSocket(dstSlotPos, 1)

		ACCESSORY_SOCKET_MAX_SIZE = 3
		if maxCount >= ACCESSORY_SOCKET_MAX_SIZE:
			return False

		return True

	def __CanAddItemAttr(self, dstSlotPos):
		dstItemVNum = player.GetItemIndex(dstSlotPos)
		if dstItemVNum == 0:
			return False

		item.SelectItem(dstItemVNum)

		if not item.GetItemType() in (item.ITEM_TYPE_WEAPON, item.ITEM_TYPE_ARMOR):
			return False

		attrCount = 0
		for i in xrange(player.METIN_SOCKET_MAX_NUM):
			if player.GetItemAttribute(dstSlotPos, i)[0] != 0:
				attrCount += 1

		if attrCount<4:
			return True

		return False

	def ShowToolTip(self, slotIndex):
		if None != self.tooltipItem:
			self.tooltipItem.SetInventoryItem(slotIndex)

	def OnTop(self):
		if None != self.tooltipItem:
			self.tooltipItem.SetTop()

		if app.ENABLE_INVENTORY_SLOT_MARKING:
			map(lambda wnd:wnd.RefreshLockedSlot(), self.bindWnds)
			self.RefreshMarkSlots()

	def OnPressEscapeKey(self):
		self.Close()
		return True

	def __TryExchangeRightClickAdd(self, globalSlotIndex):
		if not getattr(self, "interface", None):
			return False
		dlgExchange = self.interface.dlgExchange
		if not dlgExchange or not dlgExchange.IsShow():
			return False
		if mouseModule.mouseController.isAttached():
			return False
		if player.IsEquipmentSlot(globalSlotIndex) or player.IsCostumeSlot(globalSlotIndex):
			return False
		if app.ENABLE_NEW_EQUIPMENT_SYSTEM and player.IsBeltInventorySlot(globalSlotIndex):
			return False
		if uiPrivateShopBuilder.IsBuildingPrivateShop():
			return False
		itemVnum = player.GetItemIndex(globalSlotIndex)
		if itemVnum == 0:
			return False
		item.SelectItem(itemVnum)
		if item.IsAntiFlag(item.ANTIFLAG_GIVE):
			chat.AppendChat(chat.CHAT_TYPE_INFO, localeInfo.EXCHANGE_CANNOT_GIVE)
			return True
		addW, addH = item.GetItemSize()
		exGrid = Grid(4, 3)
		for i in xrange(exchange.EXCHANGE_ITEM_MAX_NUM):
			ev = exchange.GetItemVnumFromSelf(i)
			if ev == 0:
				continue
			item.SelectItem(ev)
			w, h = item.GetItemSize()
			exGrid.put(i, w, h, i)
		item.SelectItem(itemVnum)
		dstSlot = exGrid.find_blank(addW, addH)
		if dstSlot == -1:
			chat.AppendChat(chat.CHAT_TYPE_INFO, localeInfo.INVENTORY_FULL)
			return True
		net.SendExchangeItemAddPacket(player.INVENTORY, globalSlotIndex, dstSlot)
		# Hizli koyma (CTRL/sag tik) ile eklenen item'in envanter slotunu kirmizi overlay icin kaydet
		if constInfo.ENABLE_EXCHANGE_ITEM_HIGHLIGHT:
			constInfo.EXCHANGE_RECORD_ADD_SLOT(dstSlot, globalSlotIndex)
		return True

	def UseItemSlot(self, slotIndex):
		curCursorNum = app.GetCursor()
		if app.SELL == curCursorNum:
			return

		if constInfo.GET_ITEM_QUESTION_DIALOG_STATUS():
			return

		if app.ENABLE_CHARACTER_CHEST and self.__IsCharacterChestInventoryLocked():
			self.__BlockCharacterChestInventory()
			return

		slotIndex = self.__InventoryLocalSlotPosToGlobalSlotPos(slotIndex)

		if app.ENABLE_DRAGON_SOUL_SYSTEM:
			if self.wndDragonSoulRefine.IsShow():
				self.wndDragonSoulRefine.AutoSetItem((player.INVENTORY, slotIndex), 1)
				return
		if app.ENABLE_ACCE_COSTUME_SYSTEM:
			if self.isShowAcceWindow():
				acce.Add(player.INVENTORY, slotIndex, 255)
				return

		if app.KYGN_CHEST_INFO and self.KygnChestReward and (app.IsPressed(app.DIK_LCONTROL) or app.IsPressed(app.DIK_RCONTROL)):
			if chr.IsGameMaster(player.GetMainCharacterIndex()) and player.IsGiftBox(slotIndex) == 1:
				self.KygnChestReward.ShowChestRewards(slotIndex)
				return

		if app.WJ_NEW_DROP_DIALOG:
			if self.isShowDeleteItemDlg():
				self.wndItemDelete.AddItemWithoutMouse(player.INVENTORY, slotIndex)
				return

		if self.__TryExchangeRightClickAdd(slotIndex):
			mouseModule.mouseController.DeattachObject()
			self.OverOutItem()
			return

		self.__UseItem(slotIndex)
		mouseModule.mouseController.DeattachObject()
		self.OverOutItem()

	def __UseItem(self, slotIndex):
		ItemVNum = player.GetItemIndex(slotIndex)
		item.SelectItem(ItemVNum)

		# IKASHOP Pazar Arama itemi (60005): kullaninca arama penceresini ac (tuketmez;
		# server'a use paketi gonderilmez). F7 yerine bu item ile acilir.
		if getattr(app, "ENABLE_IKASHOP_SEARCH", 0) and ItemVNum == 60005:
			if self.interface:
				self.interface.OpenIkaShopSearch()
			return

		if app.ENABLE_WIKI:
			if app.IsPressed(app.DIK_LCONTROL) and app.IsPressed(app.DIK_Z):
				if not self.interface.wndWiki:
					self.interface.MakeWiki()
				self.interface.wndWiki.ShowItemInfo(player.GetItemIndex(slotIndex), 0)
				self.interface.wndWiki.Open()
				return
		
		if app.ENABLE_SOULBIND_SYSTEM and self.__IsSoulbindScroll(ItemVNum):
			# Parsomen sag tikla kullanilmaz, hedef esyanin uzerine suruklenir
			chat.AppendChat(chat.CHAT_TYPE_INFO, getattr(localeInfo, "SOULBIND_SCROLL_USE_HINT", "Parsomeni kullanmak icin bir silah, zirh veya kostumun uzerine surukle."))
			return

		if item.IsFlag(item.ITEM_FLAG_CONFIRM_WHEN_USE):
			self.questionDialog = uiCommon.QuestionDialog()
			self.questionDialog.SetText(localeInfo.INVENTORY_REALLY_USE_ITEM)
			self.questionDialog.SetAcceptEvent(ui.__mem_func__(self.__UseItemQuestionDialog_OnAccept))
			self.questionDialog.SetCancelEvent(ui.__mem_func__(self.__UseItemQuestionDialog_OnCancel))
			self.questionDialog.Open()
			self.questionDialog.slotIndex = slotIndex

			constInfo.SET_ITEM_QUESTION_DIALOG_STATUS(1)

		else:
			self.__SendUseItemPacket(slotIndex)
			#net.SendItemUsePacket(slotIndex)

	def __UseItemQuestionDialog_OnCancel(self):
		self.OnCloseQuestionDialog()

	def __UseItemQuestionDialog_OnAccept(self):
		self.__SendUseItemPacket(self.questionDialog.slotIndex)
		self.OnCloseQuestionDialog()

	def __SendUseItemToItemPacket(self, srcSlotPos, dstSlotPos):
		if app.ENABLE_CHARACTER_CHEST and self.__IsCharacterChestInventoryLocked():
			self.__BlockCharacterChestInventory()
			return

		if uiPrivateShopBuilder.IsBuildingPrivateShop():
			chat.AppendChat(chat.CHAT_TYPE_INFO, localeInfo.USE_ITEM_FAILURE_PRIVATE_SHOP)
			return

		dstItemVNum = player.GetItemIndex(dstSlotPos)
		srcItemVNum = player.GetItemIndex(srcSlotPos)
		if constInfo.ENABLE_SELF_STACK_SCROLLS and dstItemVNum == srcItemVNum:
			self.__SendMoveItemPacket(srcSlotPos, dstSlotPos, 0)
		else:
			net.SendItemUseToItemPacket(srcSlotPos, dstSlotPos)

	def __SendUseItemPacket(self, slotPos):
		if app.ENABLE_CHARACTER_CHEST and self.__IsCharacterChestInventoryLocked():
			self.__BlockCharacterChestInventory()
			return

		if uiPrivateShopBuilder.IsBuildingPrivateShop():
			chat.AppendChat(chat.CHAT_TYPE_INFO, localeInfo.USE_ITEM_FAILURE_PRIVATE_SHOP)
			return

		if app.ENABLE_OFFLINE_SHOP and constInfo.OFFLINE_SHOP_EDITING:
			chat.AppendChat(chat.CHAT_TYPE_INFO, "Pazar duzenlerken esya kullanamazsiniz.")
			return

		net.SendItemUsePacket(slotPos)

	def __SendMoveItemPacket(self, srcSlotPos, dstSlotPos, srcItemCount):
		if app.ENABLE_CHARACTER_CHEST and self.__IsCharacterChestInventoryLocked():
			self.__BlockCharacterChestInventory()
			return

		if uiPrivateShopBuilder.IsBuildingPrivateShop():
			chat.AppendChat(chat.CHAT_TYPE_INFO, localeInfo.MOVE_ITEM_FAILURE_PRIVATE_SHOP)
			return

		if app.ENABLE_OFFLINE_SHOP and constInfo.OFFLINE_SHOP_EDITING:
			chat.AppendChat(chat.CHAT_TYPE_INFO, "Pazar duzenlerken esya tasiyamazsiniz.")
			return

		net.SendItemMovePacket(srcSlotPos, dstSlotPos, srcItemCount)

	def SetDragonSoulRefineWindow(self, wndDragonSoulRefine):
		if app.ENABLE_DRAGON_SOUL_SYSTEM:
			self.wndDragonSoulRefine = wndDragonSoulRefine

	def OnMoveWindow(self, x, y):
		# print "Inventory Global Pos : ", self.GetGlobalPosition()
		if self.wndBelt:
			# print "Belt Global Pos : ", self.wndBelt.GetGlobalPosition()
			self.wndBelt.AdjustPositionAndSize()

	if app.ENABLE_ACCE_COSTUME_SYSTEM:
		def SetAcceWindow(self, wndAcceCombine, wndAcceAbsorption):
			self.wndAcceCombine = wndAcceCombine
			self.wndAcceAbsorption = wndAcceAbsorption

		def isShowAcceWindow(self):
			if self.wndAcceCombine:
				if self.wndAcceCombine.IsShow():
					return 1
			if self.wndAcceAbsorption:
				if self.wndAcceAbsorption.IsShow():
					return 1
			return 0

	if app.KYGN_CHEST_INFO:
		def SetChestRewardWindow(self, wndPage):
			self.KygnChestReward = wndPage
				
	if app.ENABLE_CUBE_RENEWAL:
		def SetCubeRenewalDlg(self, wndCubeRenewal):
			self.wndCubeRenewal = wndCubeRenewal
		
		def isShowCubeRenewalDlg(self):
			if self.wndCubeRenewal:
				if self.wndCubeRenewal.IsShow():
					return 1
					
			return 0
			
	if app.WJ_NEW_DROP_DIALOG:
		def SetDeleteItemDlg(self, wndItemDelete):
			self.wndItemDelete = wndItemDelete
			
		def isShowDeleteItemDlg(self):
			if self.wndItemDelete:
				if self.wndItemDelete.IsShow():
					return 1
					
			return 0