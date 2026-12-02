################################################################################
# CAST BAR - root/uicastbar.py   (NEW FILE - copy the whole file into root)
#
# Boss "cast" loading bar in the upper middle of the screen.
# Server -> client command (ChatPacket COMMAND, e.g. cmdchat_in_map0):
#   cast_bar <seconds> <LOCALE_KEY>     show and fill the bar in <seconds>
#   cast_bar 0                          hide the bar (protected / boss died)
#
# Title text = localeInfo.CAST_BAR_<LOCALE_KEY>  (e.g. CAST_BAR_FROST_SHOT)
# Images (pack that serves "d:/ymir work/"):
#   ymir work/ui/pattern/froststate/frost_shot_frame.tga   223 x 28
#   ymir work/ui/pattern/froststate/frost_shot_fill.tga    190 x 12
################################################################################

import ui
import app
import wndMgr
import localeInfo

class CastBar(ui.Window):

	IMAGE_FRAME = "d:/ymir work/ui/pattern/froststate/frost_shot_frame.tga"
	IMAGE_FILL = "d:/ymir work/ui/pattern/froststate/frost_shot_fill.tga"

	FILL_X = 28
	FILL_Y = 8
	POS_Y = 240 # distance from the top of the screen (below the big notice)

	def __init__(self):
		ui.Window.__init__(self)

		self.castTime = 0.0
		self.startTime = 0.0

		self.frame = None
		self.fill = None
		self.titleText = None
		self.timeText = None

		self.__CreateWindow()
		self.Hide()

	def __del__(self):
		ui.Window.__del__(self)

	def __CreateWindow(self):
		self.SetSize(223, 28 + 18)
		self.AddFlag("not_pick")

		self.titleText = ui.TextLine()
		self.titleText.SetParent(self)
		self.titleText.SetPosition(0, 0)
		self.titleText.SetWindowHorizontalAlignCenter()
		self.titleText.SetHorizontalAlignCenter()
		self.titleText.SetOutline()
		self.titleText.SetPackedFontColor(0xff9fd8ff)
		self.titleText.Show()

		self.frame = ui.ImageBox()
		self.frame.SetParent(self)
		self.frame.AddFlag("not_pick")
		self.frame.SetPosition(0, 18)
		self.frame.LoadImage(self.IMAGE_FRAME)
		self.frame.Show()

		self.fill = ui.ExpandedImageBox()
		self.fill.SetParent(self.frame)
		self.fill.AddFlag("not_pick")
		self.fill.SetPosition(self.FILL_X, self.FILL_Y)
		self.fill.LoadImage(self.IMAGE_FILL)
		self.fill.SetRenderingRect(0.0, 0.0, -1.0, 0.0)
		self.fill.Show()

		self.timeText = ui.TextLine()
		self.timeText.SetParent(self.frame)
		self.timeText.SetPosition(self.FILL_X + 95, self.FILL_Y - 1)
		self.timeText.SetHorizontalAlignCenter()
		self.timeText.SetOutline()
		self.timeText.Show()

	def Destroy(self):
		self.Hide()
		self.frame = None
		self.fill = None
		self.titleText = None
		self.timeText = None

	def Start(self, seconds, key):
		if seconds <= 0.0:
			self.Stop()
			return

		self.castTime = seconds
		self.startTime = app.GetTime()

		self.titleText.SetText(getattr(localeInfo, "CAST_BAR_%s" % key, key.replace("_", " ")))
		self.fill.SetRenderingRect(0.0, 0.0, -1.0, 0.0)
		self.timeText.SetText("%.1f" % seconds)

		self.SetPosition((wndMgr.GetScreenWidth() - self.GetWidth()) / 2, self.POS_Y)
		self.Show()
		self.SetTop()

	def Stop(self):
		self.castTime = 0.0
		self.Hide()

	def OnUpdate(self):
		if self.castTime <= 0.0:
			return

		elapsed = app.GetTime() - self.startTime
		if elapsed >= self.castTime + 1.0:
			# fallback: the server result should hide it, but never leave the bar on screen
			self.Stop()
			return

		pct = min(1.0, max(0.0, elapsed / self.castTime))
		self.fill.SetRenderingRect(0.0, 0.0, -1.0 + pct, 0.0)
		self.timeText.SetText("%.1f" % max(0.0, self.castTime - elapsed))
