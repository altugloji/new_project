# Karakter Gecisi (tek client, iki hesap) - client durumu + ekrandaki gecis butonu
# exe: app.ENABLE_CHAR_SWITCH_LINGER (Locale_inc.h), server: ENABLE_CHAR_SWITCH_LINGER (char_switch.cpp)
#
# NE YAPAR: oyuncu ekrandaki butona basinca diger hesabindaki kayitli karaktere gecer;
# biraktigi karakter sunucuda bir sure (varsayilan 15 dk) oyunda kalir ("bekleyen" karakter).
# Tekrar basinca geri doner.
#
# PROTOKOL (sohbet komutu / CHAT_TYPE_COMMAND cevabi):
#   C->S /charswitch go            gecis istegi
#   S->C charswitch_ok <imp>       bekleyen karakter ayni core'da: baglanti kopmadan gecis.
#                                  Client oyun penceresini kapatir, yukleme penceresini acar ve
#                                  "/charswitch commit" gonderir (introloading.py); sunucu diger
#                                  karakteri yukletir, oyuna giriste "charswitch_done 1" gelir.
#   S->C charswitch_relog <t1> <t2> bekleyen yok / baska core'da: client baglantiyi keser (bu
#                                  karakter bekleyene donusur), diger hesaba bulundugu kanaldan
#                                  otomatik giris yapar (intrologin.py), oyuna girince
#                                  "/charswitch link t1 t2" ile bekleyen karakterle eslesir.
#   S->C charswitch_fail           istek reddedildi (aciklama ayrica sohbet satiri olarak gelir)
#   S->C charswitch_state <0|1> <ad> <kalan_sn> <t1> <t2>   esli bekleyen karakter durumu
#   S->C charswitch_done <0|1>     yukleme bitti; 1 = diger karaktere gecildi, 0 = ayni karakter
#   C->S /charswitch drop          bekleyen karakteri oyundan cikar
#
# KAYIT: gecis yapilacak karakter, giris ekranindaki "hizli giris" kayitlarindan
# (quickcharacter.py) secilir; hesap sifresi oradan/kayitli hesaplardan okunur, bu dosya
# hicbir yere sifre YAZMAZ. Secim (hesap|ad|slot) karakter adina gore registry'de saklanir.
#
# NOT: wndMgr python referansi tutmaz - her widget self uzerinde saklanmali.
# NOT: arayuz metinleri aksansiz ASCII (kod sayfasi bagimsiz).
import os
import app
import net
import player
import chat
import ui
import wndMgr
import dbg
import constInfo
from _weakref import proxy

LINK_DELAY = 1.5			# oyuna giristen sonra "link" gonderme gecikmesi (sunucu komut seli korumasi)
LINK_RETRY = 3.0			# cevap gelmezse yeniden deneme araligi
LINK_MAX_TRIES = 3
GO_TIMEOUT = 5.0			# "go" cevabi bu surede gelmezse buton yeniden acilir
DONE_TIMEOUT = 8.0			# oyuna giristen sonra "charswitch_done" bekleme suresi
DEFER_MAX_AGE = 2.0			# ertelenmis faz degisikligi bu sureden eskiyse uygulanmaz
PENDING_LOGIN_MAX_AGE = 15.0	# giris ekranina tasinan gecis istegi bu sureden eskiyse yok sayilir
TOKEN_MAX_AGE = 7200.0		# esleme anahtari en fazla bu kadar saklanir (sunucu azami bekleme suresi)
LOAD_TIMEOUT = 12.0			# "commit" sonrasi sunucudan karakter gelmezse giris ekranina don (introloading.py)
LOGIN_MAX_TRIES = 5			# diger hesap "zaten bagli" derse yeniden giris deneme sayisi (intrologin.py)
LOGIN_RETRY_SEC = 2.0

REG_PATH_DEFAULT = r"SOFTWARE\AyazMt2_Srv1"
REG_PARTNER_KEY = "charswitch_%s"
REG_POS_KEY = "charswitchwnd_pos"	# "charswitch_<ad>" kayitlariyla cakismasin diye farkli on ek

BUTTON_PATH = "d:/ymir work/ui/public/"

TEXT_TITLE = "Karakter Gecisi"
TEXT_BTN_SWITCH = "Gecis Yap"
TEXT_BTN_SELECT = "Sec"
TEXT_BTN_CLEAR = "Kaydi Sil"
TEXT_BTN_DROP = "Bekleyen Karakteri Cikar"
TEXT_BTN_CLOSE = "Kapat"
TEXT_STATUS_NONE = "Karakter secilmedi"
TEXT_STATUS_TARGET = "Hedef: %s"
TEXT_STATUS_WAITING = "%s bekliyor %s"
TEXT_STATUS_BUSY = "Gecis yapiliyor..."
TEXT_LOADING = "Karakter degistiriliyor..."
TEXT_PICK_INFO = "Gecis yapilacak karakteri sec:"
TEXT_PICK_EMPTY = (
	"Kayitli karakter bulunamadi.",
	"Diger hesabinla giris yap ve karakter",
	"secim ekraninda hizli girise kaydet.",
)
TEXT_NO_CRED = "Diger karakterin giris bilgisi bulunamadi. Karakter secim ekraninda hizli girise kaydet."
TEXT_SESSION_MISSING = "Gecis bilgisi eksik, lutfen tekrar dene."
TEXT_SAVED = "%s gecis karakteri olarak kaydedildi."
TEXT_CLEARED = "Gecis karakteri kaydi silindi."
TEXT_GHOST_GONE = "Bekleyen karakter oyundan cikti."

_state = None
_windowPos = None	# oturum boyunca son buton konumu (registry yoksa da korunur)


def _Now():
	return app.GetTime()


def _Lower(s):
	try:
		return str(s).strip().lower()
	except Exception:
		return ""


def _Info(text):
	try:
		chat.AppendChat(chat.CHAT_TYPE_INFO, text)
	except Exception:
		pass


def _RegAvailable():
	if os.name != "nt":
		return False
	return hasattr(constInfo, "GetWinRegKeyValue") and hasattr(constInfo, "SetWinRegKeyValue")


def _RegPath():
	try:
		import quickcharacter
		return quickcharacter._QCF_REG_PATH
	except Exception:
		return REG_PATH_DEFAULT


def _RegGet(name):
	# constInfo.GetWinRegKeyValue kullanilmaz: degeri str() ile cevirir, aksanli karakter adinda
	# UnicodeEncodeError verir. _winreg REG_SZ degerini unicode dondurur; sistem kod sayfasina cevrilir.
	if not _RegAvailable():
		return None
	try:
		import _winreg
		key = _winreg.OpenKey(_winreg.HKEY_CURRENT_USER, _RegPath(), 0, _winreg.KEY_READ)
		try:
			(value, valueType) = _winreg.QueryValueEx(key, name)
		finally:
			_winreg.CloseKey(key)
		if isinstance(value, unicode):
			# hata parametresi verilmez: "mbcs" tek basina codec kaydi (encodings paketi) gerektirmez
			value = value.encode("mbcs")
		return str(value)
	except Exception:
		return None


def _RegSet(name, value):
	if not _RegAvailable():
		return
	try:
		constInfo.SetWinRegKeyValue(_RegPath(), name, str(value))
	except Exception:
		pass


def _RegDel(name):
	if not _RegAvailable():
		return
	try:
		constInfo.DelWinRegKeyValue(_RegPath(), name)
	except Exception:
		pass


def _FindFavorite(account, name):
	# hizli giris kayitlarinda hesap (+ varsa karakter adi) eslesen ilk kayit
	try:
		import quickcharacter
		data = quickcharacter.LoadAllEntries()
		for idx in xrange(quickcharacter.MAX_FAVORITES):
			entry = quickcharacter.LoadFavorite(idx, data)
			if not entry:
				continue
			if _Lower(entry.get("account")) != _Lower(account):
				continue
			if name and entry.get("name") != name:
				continue
			return entry
	except Exception:
		pass
	return None


def _ResolveLogin(account, name):
	# (hesap, sifre): hizli giris kaydi ya da kayitli hesaplar; bulunamazsa sifre bos doner
	try:
		import quickcharacter
		entry = _FindFavorite(account, name) or _FindFavorite(account, "")
		if entry:
			return quickcharacter.ResolveCredentials(entry.get("account"), entry.get("pwd"))
		return quickcharacter.ResolveCredentials(account, None)
	except Exception:
		return (account, "")


def GetState():
	global _state
	if _state is None:
		_state = SwitchState()
	return _state


class SwitchState(object):
	# Client calistigi surece yasar (oyun penceresi her isinlanmada yeniden kurulur, bu nesne kalir).

	def __init__(self):
		self.stream = None			# proxy(networkModule.MainStream)
		self.window = None			# proxy(CharSwitchWindow)
		self.sessions = {}			# hesap(kucuk harf) -> {"id","pwd","slot","key","name","empire"}
		self.partnerMap = {}		# karakter adi -> {"account","name","slot"} (o karakterin gecis hedefi)
		self.partnerLookups = {}	# registry'den bir kez sorulmus karakter adlari
		self.token = None			# (t1, t2): bekleyen karakterin esleme anahtari
		self.tokenExpire = 0.0
		self.linked = 0				# bu oturuma esli bekleyen karakter var (ayni core)
		self.ghostName = ""
		self.ghostExpire = 0.0
		self.goTime = 0.0			# "go" gonderildi, cevap bekleniyor
		self.inplace = None			# baglanti kopmadan gecis suruyor: {"session","empire","time","gameStart"}
		self.pendingLogin = None	# giris ekranina tasinan gecis: {"id","pwd","slot","name","channelKey","tries","time"}
		self.deferred = None		# (islem, zaman): paket isleme disinda (Tick) uygulanacak faz degisikligi
		self.channel = 0
		self.linkAt = 0.0
		self.linkTries = 0
		self.curName = ""

	# ------------------------------------------------------------------
	# yardimcilar
	# ------------------------------------------------------------------
	def __Stream(self):
		stream = self.stream
		if stream is None:
			return None
		try:
			stream.id
		except ReferenceError:
			self.stream = None
			return None
		except Exception:
			pass
		return stream

	def __Refresh(self):
		wnd = self.window
		if wnd is None:
			return
		try:
			wnd.Refresh()
		except ReferenceError:
			self.window = None
		except Exception:
			pass

	def BindWindow(self, wnd):
		self.window = proxy(wnd)

	def UnbindWindow(self, wnd):
		# yalniz bagli pencere kendisiyse birak (yeni oyun penceresinin butonu baglanmis olabilir)
		try:
			if self.window is not None and self.window.GetWindowHandle() == wnd.GetWindowHandle():
				self.window = None
		except ReferenceError:
			self.window = None

	def __RecordSession(self):
		# su an oynanan hesabin oturum bilgisi (geri donus ve isinlanma icin gerekli)
		stream = self.__Stream()
		if not stream:
			return None
		account = getattr(stream, "id", "")
		if not account:
			return None
		try:
			key = net.GetLoginKey()
		except Exception:
			key = 0
		record = {
			"id" : account,
			"pwd" : getattr(stream, "pwd", ""),
			"slot" : int(stream.GetCharacterSlot()),
			"key" : key,
			"name" : player.GetName(),
			"empire" : net.GetEmpireID(),
		}
		self.sessions[_Lower(account)] = record
		return record

	def __FindSessionByName(self, name):
		if not name:
			return None
		for record in self.sessions.values():
			if record.get("name") == name:
				return record
		return None

	def __ChannelKey(self):
		# serverinfo kanal anahtari (CH-1 = 0); ozel/ortak core'da (99) bilinmiyor = -1
		if 1 <= self.channel < 99:
			return self.channel - 1
		return -1

	# ------------------------------------------------------------------
	# kayitli gecis karakteri
	# ------------------------------------------------------------------
	def __LoadPartner(self, owner):
		if not owner:
			return None
		partner = self.partnerMap.get(owner)
		if partner:
			return partner
		# registry yalniz bir kez okunur (buton durumu yarim saniyede bir sorar)
		if owner in self.partnerLookups:
			return None
		self.partnerLookups[owner] = 1
		raw = _RegGet(REG_PARTNER_KEY % owner)
		if not raw:
			return None
		cols = raw.split("|")
		if len(cols) < 3 or not cols[0] or not cols[1]:
			return None
		try:
			slot = int(cols[2])
		except ValueError:
			return None
		partner = {"account" : cols[0], "name" : cols[1], "slot" : slot}
		self.partnerMap[owner] = partner
		return partner

	def __StorePartner(self, owner, account, name, slot):
		if not owner or not account or not name:
			return
		self.partnerMap[owner] = {"account" : account, "name" : name, "slot" : int(slot)}
		_RegSet(REG_PARTNER_KEY % owner, "%s|%s|%d" % (account, name, int(slot)))

	def GetPartner(self):
		return self.__LoadPartner(self.curName)

	def SetPartner(self, account, name, slot):
		# secim penceresinden: su anki karakterin gecis hedefi
		if not self.curName:
			return
		# baska bir karakter bekliyorsa oyundan cikar (buton hep bekleyen karaktere gider)
		if self.linked and self.ghostName and self.ghostName != name:
			self.DropGhost()
		self.__StorePartner(self.curName, account, name, slot)
		_Info(TEXT_SAVED % name)
		self.__Refresh()

	def ClearPartner(self):
		if self.curName:
			if self.curName in self.partnerMap:
				del self.partnerMap[self.curName]
			_RegDel(REG_PARTNER_KEY % self.curName)
		self.DropGhost()
		_Info(TEXT_CLEARED)
		self.__Refresh()

	def DropGhost(self):
		if self.linked:
			net.SendChatPacket("/charswitch drop")

	def ListCandidates(self):
		# secilebilir karakterler: baska hesaptaki, giris bilgisi bilinen karakterler
		out = []
		seen = {}
		stream = self.__Stream()
		curAccount = ""
		if stream:
			curAccount = _Lower(getattr(stream, "id", ""))

		# bu oturumda oynanmis diger hesap (sifresi bellekte)
		for record in self.sessions.values():
			account = _Lower(record.get("id"))
			if not account or account == curAccount or not record.get("pwd") or not record.get("name"):
				continue
			seen[(account, record["name"])] = 1
			out.append({"account" : record["id"], "name" : record["name"], "slot" : int(record["slot"])})

		# giris ekranindaki hizli giris kayitlari
		try:
			import quickcharacter
			data = quickcharacter.LoadAllEntries()
			for idx in xrange(quickcharacter.MAX_FAVORITES):
				entry = quickcharacter.LoadFavorite(idx, data)
				if not entry or not entry.get("name"):
					continue
				account = _Lower(entry.get("account"))
				if not account or account == curAccount:
					continue
				if (account, entry["name"]) in seen:
					continue
				if not quickcharacter.HasStoredLoginForEntry(entry):
					continue
				seen[(account, entry["name"])] = 1
				out.append({"account" : entry.get("account"), "name" : entry["name"], "slot" : int(entry["slot"])})
		except Exception:
			pass

		return out

	def __ResolveTarget(self):
		# gecilecek karakter: {"id","pwd","slot","name"} ya da None
		if self.linked and self.ghostName:
			record = self.__FindSessionByName(self.ghostName)
			if record:
				return {"id" : record["id"], "pwd" : record.get("pwd", ""), "slot" : record["slot"], "name" : record["name"]}

		partner = self.GetPartner()
		if not partner:
			return None

		record = self.sessions.get(_Lower(partner["account"]))
		if record and record.get("pwd"):
			return {"id" : record["id"], "pwd" : record["pwd"], "slot" : partner["slot"], "name" : partner["name"]}

		(account, pwd) = _ResolveLogin(partner["account"], partner["name"])
		return {"id" : account or partner["account"], "pwd" : pwd, "slot" : partner["slot"], "name" : partner["name"]}

	# ------------------------------------------------------------------
	# durum (buton icin)
	# ------------------------------------------------------------------
	def IsBusy(self):
		if self.inplace or self.pendingLogin or self.deferred:
			return True
		return bool(self.goTime and _Now() - self.goTime < GO_TIMEOUT)

	def GetStatusText(self):
		if self.IsBusy():
			return TEXT_STATUS_BUSY
		if self.linked and self.ghostName:
			left = int(self.ghostExpire - _Now())
			if left < 0:
				left = 0
			return TEXT_STATUS_WAITING % (self.ghostName, "%d:%02d" % (left / 60, left % 60))
		partner = self.GetPartner()
		if partner:
			return TEXT_STATUS_TARGET % partner["name"]
		return TEXT_STATUS_NONE

	# ------------------------------------------------------------------
	# oyuncu istegi
	# ------------------------------------------------------------------
	def RequestSwitch(self):
		# donus: True = once karakter secilmeli (secim penceresi acilsin)
		if self.IsBusy():
			return False

		target = self.__ResolveTarget()
		if not target:
			return True

		# baglanti kopmadan gecis sifre istemez; yeniden giris gerekiyorsa sifre sart
		if not target.get("pwd") and not self.linked:
			_Info(TEXT_NO_CRED)
			return True

		self.goTime = _Now()
		net.SendChatPacket("/charswitch go")
		self.__Refresh()
		return False

	# ------------------------------------------------------------------
	# sunucu cevaplari (game.py)
	# ------------------------------------------------------------------
	def OnOk(self, empire):
		self.goTime = 0.0
		record = self.__FindSessionByName(self.ghostName)
		stream = self.__Stream()
		if not record or not stream or not hasattr(stream, "SetCharSwitchLoadingPhase"):
			_Info(TEXT_SESSION_MISSING)
			self.__Refresh()
			return
		try:
			empire = int(empire)
		except ValueError:
			empire = 0
		self.__RecordSession()	# ayrilinan karakterin guncel bilgisi (geri donus icin)
		self.inplace = {"session" : dict(record), "empire" : empire, "time" : _Now(), "gameStart" : 0.0}
		self.deferred = ("inplace", _Now())
		self.__Refresh()

	def OnRelog(self, token1, token2):
		self.goTime = 0.0
		stream = self.__Stream()
		target = self.__ResolveTarget()
		if not stream or not target or not target.get("pwd"):
			_Info(TEXT_NO_CRED)
			self.__Refresh()
			return

		current = self.__RecordSession()

		self.token = (str(token1), str(token2))
		self.tokenExpire = _Now() + TOKEN_MAX_AGE
		self.linked = 0
		self.ghostName = ""
		self.ghostExpire = 0.0

		# geri donus yonu: gecilen karakterin gecis hedefi su anki karakterdir
		if current and current.get("name") and target.get("name"):
			self.__StorePartner(target["name"], current["id"], current["name"], current["slot"])

		self.pendingLogin = {
			"id" : target["id"],
			"pwd" : target["pwd"],
			"slot" : int(target["slot"]),
			"name" : target["name"],
			"channelKey" : self.__ChannelKey(),
			"tries" : 0,
			"time" : _Now(),
		}
		self.deferred = ("relog", _Now())
		self.__Refresh()

	def OnFail(self):
		self.goTime = 0.0
		self.__Refresh()

	def OnStateMsg(self, linked, name, ttl, token1, token2):
		self.linkAt = 0.0	# sunucu cevap verdi: "link" yeniden denenmez
		try:
			linked = int(linked)
			ttl = int(ttl)
		except ValueError:
			return

		if linked:
			self.linked = 1
			self.ghostName = name
			self.ghostExpire = _Now() + ttl
			self.token = (str(token1), str(token2))
			self.tokenExpire = self.ghostExpire + 5.0

			# kayit yoksa (ya da ad degismisse) bekleyen karakteri gecis hedefi olarak kaydet
			record = self.__FindSessionByName(name)
			partner = self.GetPartner()
			if record and self.curName and (not partner or partner.get("name") != name):
				self.__StorePartner(self.curName, record["id"], record["name"], record["slot"])
		else:
			if self.linked:
				# esliyken gelen "yok" bildirimi: bekleyen karakter oyundan cikti (sure doldu / cikarildi)
				self.token = None
				self.tokenExpire = 0.0
				_Info(TEXT_GHOST_GONE)
			# esli degilken gelen "yok": bekleyen karakter bu core'da degil; anahtar saklanir
			self.linked = 0
			self.ghostName = ""
			self.ghostExpire = 0.0

		self.__Refresh()

	def OnDone(self, swapped):
		info = self.inplace
		self.inplace = None
		try:
			swapped = int(swapped)
		except ValueError:
			swapped = 0

		stream = self.__Stream()
		name = player.GetName()

		if swapped and stream:
			record = None
			if info:
				record = info.get("session")
			if not record or record.get("name") != name:
				record = self.__FindSessionByName(name) or record

			if record:
				previous = self.sessions.get(_Lower(getattr(stream, "id", "")))
				empire = 0
				if info:
					empire = info.get("empire", 0)
				if not empire:
					empire = record.get("empire", 0)

				# Bundan sonraki isinlanmalar gecilen hesabin bilgisiyle giris yapar
				try:
					net.SetCharSwitchSession(record["id"], record["key"], int(record["slot"]), int(empire))
				except Exception:
					dbg.TraceError("uicharswitch: net.SetCharSwitchSession basarisiz")
				stream.id = record["id"]
				stream.pwd = record.get("pwd", "")
				stream.SetCharacterSlot(int(record["slot"]))

				# roller degisti: onceki karakter artik bu karakterin gecis hedefi
				if previous and previous.get("name") and previous["name"] != name:
					self.__StorePartner(name, previous["id"], previous["name"], previous["slot"])
			else:
				dbg.TraceError("uicharswitch: gecilen karakterin oturum kaydi yok (%s)" % name)

		self.curName = name
		self.__RecordSession()
		self.__Refresh()

	def OnChannel(self, channel):
		try:
			self.channel = int(channel)
		except ValueError:
			pass

	# ------------------------------------------------------------------
	# faz kancalari
	# ------------------------------------------------------------------
	def OnGameStart(self, stream):
		# game.py Open: her oyuna giriste (ilk giris, isinlanma, gecis sonrasi)
		self.stream = proxy(stream)
		now = _Now()

		self.goTime = 0.0
		self.deferred = None
		self.pendingLogin = None
		self.linked = 0			# sunucu durumu "charswitch_state" ile bildirir
		self.ghostName = ""
		self.ghostExpire = 0.0
		self.curName = player.GetName()

		if self.inplace:
			# baglanti kopmadan gecis: sonuc "charswitch_done" ile gelir, oturum kaydi orada guncellenir
			self.inplace["gameStart"] = now
		else:
			self.__RecordSession()

		if self.token and now < self.tokenExpire:
			self.linkAt = now + LINK_DELAY
			self.linkTries = 0
		else:
			self.token = None
			self.linkAt = 0.0

		self.__Refresh()

	def TakePendingLogin(self):
		# intrologin.py Open: giris ekrani acildi; varsa bekleyen gecis girisini teslim al
		self.inplace = None
		self.deferred = None
		self.goTime = 0.0
		pending = self.pendingLogin
		self.pendingLogin = None
		if not pending:
			return None
		if _Now() - pending.get("time", 0.0) > PENDING_LOGIN_MAX_AGE:
			return None
		return pending

	def Tick(self):
		# game.py OnUpdate: paket isleme dongusunun disinda calisir
		now = _Now()

		deferred = self.deferred
		if deferred:
			self.deferred = None
			(action, when) = deferred
			stream = self.__Stream()
			if stream and now - when <= DEFER_MAX_AGE:
				if action == "relog":
					# baglanti kesilir: sunucudaki karakter bekleyene donusur; giris ekrani diger hesaba girer
					stream.SetLoginPhase()
				elif action == "inplace":
					if not stream.SetCharSwitchLoadingPhase():
						self.inplace = None
			else:
				self.inplace = None
				self.pendingLogin = None
			return

		if self.goTime and now - self.goTime >= GO_TIMEOUT:
			self.goTime = 0.0
			self.__Refresh()

		info = self.inplace
		if info and info.get("gameStart") and now - info["gameStart"] > DONE_TIMEOUT:
			# sonuc gelmedi: gecis olmamis say
			self.inplace = None
			self.__RecordSession()
			self.__Refresh()

		if self.linkAt and now >= self.linkAt:
			if self.token and self.linkTries < LINK_MAX_TRIES:
				self.linkTries += 1
				self.linkAt = now + LINK_RETRY
				net.SendChatPacket("/charswitch link %s %s" % (self.token[0], self.token[1]))
			else:
				self.linkAt = 0.0


class CharSwitchSelectDialog(ui.BoardWithTitleBar):
	# Gecis karakteri secim penceresi (hizli giris kayitlarindan)

	WIDTH = 220
	ROW_STEP = 28
	MAX_ROWS = 10

	def __init__(self):
		ui.BoardWithTitleBar.__init__(self)
		self.AddFlag("movable")
		self.AddFlag("float")
		self.SetTitleName(TEXT_TITLE)
		self.SetCloseEvent(ui.__mem_func__(self.Close))
		self.__lines = []
		self.__buttons = []

	def __del__(self):
		ui.BoardWithTitleBar.__del__(self)

	def Destroy(self):
		self.__Clear()
		self.Hide()

	def __Clear(self):
		for wnd in self.__lines:
			wnd.Hide()
		for wnd in self.__buttons:
			wnd.Hide()
		self.__lines = []
		self.__buttons = []

	def __AddLine(self, text, y):
		line = ui.TextLine()
		line.SetParent(self)
		line.SetPosition(self.WIDTH / 2, y)
		line.SetHorizontalAlignCenter()
		line.SetText(text)
		line.Show()
		self.__lines.append(line)

	def __AddButton(self, visual, text, y):
		button = ui.Button()
		button.SetParent(self)
		button.SetUpVisual(BUTTON_PATH + visual + "_01.sub")
		button.SetOverVisual(BUTTON_PATH + visual + "_02.sub")
		button.SetDownVisual(BUTTON_PATH + visual + "_03.sub")
		button.SetPosition((self.WIDTH - button.GetWidth()) / 2, y)
		button.SetText(text)
		button.Show()
		self.__buttons.append(button)
		return button

	def __Rebuild(self):
		self.__Clear()

		state = GetState()
		candidates = state.ListCandidates()[:self.MAX_ROWS]
		partner = state.GetPartner()

		y = 36
		if candidates:
			self.__AddLine(TEXT_PICK_INFO, y)
			y += 20
			for candidate in candidates:
				label = candidate["name"]
				if partner and partner.get("name") == candidate["name"] and _Lower(partner.get("account")) == _Lower(candidate["account"]):
					label = "> %s <" % label
				button = self.__AddButton("xlarge_button", label, y)
				button.SetEvent(ui.__mem_func__(self.__OnPick), candidate["account"], candidate["name"], candidate["slot"])
				y += self.ROW_STEP
		else:
			for text in TEXT_PICK_EMPTY:
				self.__AddLine(text, y)
				y += 16
			y += 6

		y += 6
		if state.linked:
			button = self.__AddButton("xlarge_button", TEXT_BTN_DROP, y)
			button.SetEvent(ui.__mem_func__(self.__OnDrop))
			y += self.ROW_STEP
		if partner:
			button = self.__AddButton("xlarge_button", TEXT_BTN_CLEAR, y)
			button.SetEvent(ui.__mem_func__(self.__OnClear))
			y += self.ROW_STEP

		button = self.__AddButton("large_button", TEXT_BTN_CLOSE, y)
		button.SetEvent(ui.__mem_func__(self.Close))
		y += self.ROW_STEP

		self.SetSize(self.WIDTH, y + 12)

	def __OnPick(self, account, name, slot):
		GetState().SetPartner(account, name, slot)
		self.Close()

	def __OnDrop(self):
		GetState().DropGhost()
		self.Close()

	def __OnClear(self):
		GetState().ClearPartner()
		self.Close()

	def Open(self):
		self.__Rebuild()
		self.SetCenterPosition()
		self.SetTop()
		self.Show()

	def Close(self):
		self.Hide()

	def OnPressEscapeKey(self):
		self.Close()
		return True


class CharSwitchWindow(ui.ScriptWindow):
	# Ekrandaki gecis butonu: durum satiri + "Gecis Yap" + "Sec" (suruklenebilir, konumu hatirlanir)

	HEIGHT = 50
	MIN_WIDTH = 176
	MARGIN = 8
	REFRESH_SEC = 0.5

	def __init__(self):
		ui.ScriptWindow.__init__(self)
		self.board = None
		self.statusText = None
		self.switchButton = None
		self.selectButton = None
		self.selectDialog = None
		self.__width = self.MIN_WIDTH
		self.__posSet = 0
		self.__lastRefresh = 0.0
		self.__BuildWindow()
		GetState().BindWindow(self)

	def __del__(self):
		ui.ScriptWindow.__del__(self)

	def Destroy(self):
		self.__SavePosition()
		GetState().UnbindWindow(self)
		if self.selectDialog:
			self.selectDialog.Destroy()
			self.selectDialog = None
		self.ClearDictionary()
		self.statusText = None
		self.switchButton = None
		self.selectButton = None
		self.board = None
		self.Hide()

	def __MakeButton(self, visual, text, event):
		button = ui.Button()
		button.SetParent(self.board)
		button.SetUpVisual(BUTTON_PATH + visual + "_01.sub")
		button.SetOverVisual(BUTTON_PATH + visual + "_02.sub")
		button.SetDownVisual(BUTTON_PATH + visual + "_03.sub")
		button.SetText(text)
		button.SetEvent(event)
		button.Show()
		return button

	def __BuildWindow(self):
		# tasima bayraklari DIS pencerede; board "attach" ile tiklamalari dis pencerenin tasimasina baglar
		self.AddFlag("movable")
		self.AddFlag("float")

		self.board = ui.ThinBoard()
		self.board.SetParent(self)
		self.board.AddFlag("attach")
		self.board.SetPosition(0, 0)
		self.board.Show()

		self.switchButton = self.__MakeButton("large_button", TEXT_BTN_SWITCH, ui.__mem_func__(self.__OnClickSwitch))
		self.selectButton = self.__MakeButton("small_button", TEXT_BTN_SELECT, ui.__mem_func__(self.__OnClickSelect))

		# genislik: durum satiri ("<ad> bekliyor 14:59") sigacak kadar; butonlar ortalanir
		buttonsWidth = self.switchButton.GetWidth() + 4 + self.selectButton.GetWidth()
		width = max(self.MIN_WIDTH, buttonsWidth + self.MARGIN * 2)
		left = (width - buttonsWidth) / 2
		self.switchButton.SetPosition(left, 23)
		self.selectButton.SetPosition(left + self.switchButton.GetWidth() + 4, 23)
		self.__width = width

		self.SetSize(width, self.HEIGHT)
		self.board.SetSize(width, self.HEIGHT)

		self.statusText = ui.TextLine()
		self.statusText.SetParent(self.board)
		self.statusText.SetPosition(width / 2, 6)
		self.statusText.SetHorizontalAlignCenter()
		self.statusText.SetFontColor(1.0, 0.9, 0.6)
		self.statusText.SetText("")
		try:
			self.statusText.AddFlag("not_pick")	# yazi uzerinden de suruklenebilsin
		except RuntimeError:
			pass
		self.statusText.Show()

	def __DefaultPosition(self):
		# sag ust, mini haritanin alti
		return (wndMgr.GetScreenWidth() - self.__width - 6, 190)

	def __LoadPosition(self):
		global _windowPos
		pos = _windowPos
		if pos is None:
			raw = _RegGet(REG_POS_KEY)
			if raw:
				try:
					cols = raw.split(",")
					pos = (int(cols[0]), int(cols[1]))
				except (ValueError, IndexError):
					pos = None
		if pos is None:
			pos = self.__DefaultPosition()

		# ekran disinda kalmasin (cozunurluk degismis olabilir)
		x = max(0, min(pos[0], wndMgr.GetScreenWidth() - self.__width))
		y = max(0, min(pos[1], wndMgr.GetScreenHeight() - self.HEIGHT))
		_windowPos = (x, y)
		return (x, y)

	def __SavePosition(self):
		global _windowPos
		if not self.__posSet:
			return
		try:
			(x, y) = self.GetGlobalPosition()
		except Exception:
			return
		if _windowPos == (x, y):
			return
		_windowPos = (x, y)
		_RegSet(REG_POS_KEY, "%d,%d" % (x, y))

	def Open(self):
		if not self.__posSet:
			self.__posSet = 1
			(x, y) = self.__LoadPosition()
			self.SetPosition(x, y)
		self.Refresh()
		self.Show()

	def Refresh(self):
		if self.statusText:
			self.statusText.SetText(GetState().GetStatusText())

	def __OpenSelectDialog(self):
		if not self.selectDialog:
			self.selectDialog = CharSwitchSelectDialog()
		self.selectDialog.Open()

	def __OnClickSwitch(self):
		if GetState().RequestSwitch():
			self.__OpenSelectDialog()

	def __OnClickSelect(self):
		if self.selectDialog and self.selectDialog.IsShow():
			self.selectDialog.Close()
		else:
			self.__OpenSelectDialog()

	def OnUpdate(self):
		now = _Now()
		if now - self.__lastRefresh >= self.REFRESH_SEC:
			self.__lastRefresh = now
			self.Refresh()
