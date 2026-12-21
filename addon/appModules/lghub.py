# -*- coding: utf-8 -*-
# G HUB Access: app module for Logitech G HUB (lghub.exe).
# Step 3: gives names to unnamed buttons, radio buttons, sliders and menus,
# and starts G HUB in focus mode so Tab/arrow keys move between controls.

import appModuleHandler
import controlTypes
import languageHandler
from logHandler import log
from NVDAObjects.IAccessible import IAccessible

Role = controlTypes.Role
State = controlTypes.State

STRINGS = {
	"en": {
		"search": "Search presets",
		"community": "Community presets",
		"add": "Add preset",
		"logi_g_presets-chevron": "Show or hide curated presets",
		"custom_presets-chevron": "Show or hide custom presets",
		"preset-edit": "Rename preset",
		"preset-reset": "Reset preset",
		"preset-share": "Share preset",
		"preset-duplicate": "Duplicate preset",
		"preset-delete": "Delete preset",
		"mute": "Mute {0}",
		"level": "{0} level",
		"levelValue": "{0} level {1}",
		"menu": "{0}: {1}",
		"curPreset": "current preset",
		"balanceValue": "Game {0}%, Voice {1}%",
		"selected": "{0} selected",
		"notChanged": "{0} was not selected",
	},
	"ar": {
		"search": "البحث في الإعدادات المسبقة",
		"community": "إعدادات المجتمع",
		"add": "إضافة إعداد مسبق",
		"logi_g_presets-chevron": "إظهار أو إخفاء الإعدادات الجاهزة",
		"custom_presets-chevron": "إظهار أو إخفاء الإعدادات المخصصة",
		"preset-edit": "إعادة تسمية الإعداد",
		"preset-reset": "إعادة ضبط الإعداد",
		"preset-share": "مشاركة الإعداد",
		"preset-duplicate": "نسخ الإعداد",
		"preset-delete": "حذف الإعداد",
		"mute": "كتم {0}",
		"level": "مستوى {0}",
		"levelValue": "مستوى {0} {1}",
		"menu": "{0}: {1}",
		"curPreset": "الإعداد الحالي",
		"balanceValue": "اللعبة {0}٪، الصوت {1}٪",
		"selected": "تم اختيار {0}",
		"notChanged": "لم يتم اختيار {0}",
	},
}


def tr(key, *args):
	lang = (languageHandler.getLanguage() or "en").split("_")[0]
	text = STRINGS.get(lang, STRINGS["en"]).get(key) or STRINGS["en"][key]
	return text.format(*args) if args else text


def attrs(obj):
	try:
		return obj.IA2Attributes or {}
	except Exception:
		return {}


ID_NAMES = (
	"search", "community", "add", "logi_g_presets-chevron", "custom_presets-chevron",
	"preset-edit", "preset-reset", "preset-share", "preset-duplicate", "preset-delete",
)


def rawName(obj):
	"""The name G HUB itself gives, without our additions (avoids recursion)."""
	try:
		if isinstance(obj, GHubElement):
			return super(GHubElement, obj)._get_name() or ""
		return obj.name or ""
	except Exception:
		return ""


def textOf(obj, depth=0):
	"""Visible text inside obj (names of static text descendants)."""
	if obj is None or depth > 4:
		return ""
	try:
		if obj.role == Role.STATICTEXT:
			return rawName(obj).strip()
		parts = []
		child = obj.firstChild
		n = 0
		while child is not None and n < 20:
			t = textOf(child, depth + 1)
			if t:
				parts.append(t)
			child = child.next
			n += 1
		return " ".join(parts)
	except Exception:
		return ""


def prevLabel(obj, limit=6):
	"""Text of the nearest previous sibling that has visible text."""
	sib = obj.previous
	n = 0
	while sib is not None and n < limit:
		if "info-tooltip" not in attrs(sib).get("class", ""):
			t = textOf(sib)
			if t:
				return t
		sib = sib.previous
		n += 1
	return ""


def sectionTitle(obj, levels=5, limit=14):
	"""Routing page: the h1 heading (Stream Port, Game...) before obj's block."""
	node = obj
	for _ in range(levels):
		if node is None:
			break
		sib = node.previous
		n = 0
		while sib is not None and n < limit:
			if attrs(sib).get("tag") == "h1":
				return textOf(sib)
			sib = sib.previous
			n += 1
		node = node.parent
	return ""


def niceLabel(text):
	"""'SLEEP AFTER' -> 'Sleep after'."""
	text = text.strip()
	if text.isupper():
		text = text[:1] + text[1:].lower()
	return text


class GHubElement(IAccessible):
	"""Overlay for every web element in G HUB: fills in missing names."""

	def _get_name(self):
		name = rawName(self)
		try:
			better = self._betterName(name)
		except Exception:
			log.debugWarning("G HUB Access: naming failed", exc_info=True)
			better = None
		return better if better else name

	def _betterName(self, name):
		a = attrs(self)
		elId = a.get("id", "")
		cls = a.get("class", "")
		role = self.role
		if elId in ID_NAMES and not name.strip():
			return tr(elId)
		# Routing: mute buttons for each channel.
		if role == Role.BUTTON and elId.endswith("-button-mute") and not name.strip():
			return tr("mute", sectionTitle(self) or "?")
		# Routing: the % number field next to each slider.
		if role == Role.SPINBUTTON and name.strip() in ("%", ""):
			title = sectionTitle(self)
			if title:
				return tr("level", title)
		# Routing: slider thumbs whose name is only the number.
		if "dls-slider-Thumb" in cls and name.strip().isdigit():
			title = sectionTitle(self)
			if title:
				return tr("levelValue", title, name.strip() + "%")
		# Device Settings: sliders labelled by the text before them.
		if role == Role.SLIDER and not name.strip():
			label = prevLabel(self)
			if label:
				return niceLabel(label)
		# Device Settings: Sleep After / Tones menus.
		if elId == "dropdown":
			label = prevLabel(self)
			if label:
				return tr("menu", niceLabel(label), name.strip())
		# Noise gate radio buttons: label is in the next sibling of the parent.
		if role == Role.RADIOBUTTON and not name.strip():
			parent = self.parent
			if parent is not None and parent.next is not None:
				label = textOf(parent.next)
				if label:
					return label
		return None

	def _get_description(self):
		desc = super()._get_description() or ""
		try:
			if self.role == Role.RADIOBUTTON and not desc:
				parent = self.parent
				lab = parent.next if parent is not None else None
				extra = []
				sib = lab.next if lab is not None else None
				while sib is not None and len(extra) < 2:
					c = attrs(sib).get("class", "")
					if "radiobutton-item-description" in c or "radiobutton-item-warning" in c:
						extra.append(textOf(sib))
						sib = sib.next
					else:
						break
				if extra:
					return " ".join(extra)
			if self._isPresetItem() and "selected" in attrs(self.parent).get("class", "").split():
				return tr("curPreset")
		except Exception:
			log.debugWarning("G HUB Access: description failed", exc_info=True)
		return desc

	def _isPresetItem(self):
		if self.role != Role.BUTTON:
			return False
		parent = self.parent
		return parent is not None and "PresetListItem" in attrs(parent).get("class", "")


# Device Settings sliders. G HUB reports aria-valuenow as 100 x its real value,
# so NVDA hears "10000" for 100%. kind says how to turn it back into words.
SLIDERS = {
	"settings-sidetone": "times100",
	"settings-basestation-brightness": "times100",
	"settings-device-volume": "percent",
	"settings-balance": "balance",
}

VK_UP = 0x26
KEYEVENTF_EXTENDEDKEY = 0x1
KEYEVENTF_KEYUP = 0x2


def ariaMax(obj):
	"""aria-valuemax through IAccessibleValue, or None."""
	try:
		from comInterfaces.IAccessible2Lib import IAccessibleValue
		val = obj.IAccessibleObject.QueryInterface(IAccessibleValue)
		return float(val.maximumValue)
	except Exception:
		return None


class GHubSlider(GHubElement):
	"""A Device Settings slider: speaks real values and makes
	Page Up/Down and Home/End actually save the new value."""

	def _get_value(self):
		raw = super()._get_value()
		try:
			v = float(raw)
		except (TypeError, ValueError):
			return raw
		kind = SLIDERS.get(attrs(self).get("id", ""))
		if kind == "times100":
			return "%d%%" % round(v / 100)
		if kind == "percent":
			return "%d%%" % round(v)
		if kind == "balance":
			top = ariaMax(self) or 1200.0
			if top <= 0:
				return raw
			voice = int(round(100 * v / top))
			return tr("balanceValue", 100 - voice, voice)
		return raw

	def script_jumpAndCommit(self, gesture):
		# G HUB only saves a slider value on an arrow key-up. Page Up/Down and
		# Home/End move the slider but would never be saved, so after them we
		# send a lone Up Arrow key-up: it changes nothing but makes G HUB save.
		gesture.send()
		import core
		core.callLater(60, self._sendArrowKeyUp)

	@staticmethod
	def _sendArrowKeyUp():
		import winUser
		winUser.keybd_event(VK_UP, 0x48, KEYEVENTF_EXTENDEDKEY | KEYEVENTF_KEYUP, 0)

	__gestures = {
		"kb:pageUp": "jumpAndCommit",
		"kb:pageDown": "jumpAndCommit",
		"kb:home": "jumpAndCommit",
		"kb:end": "jumpAndCommit",
	}


def _later(ms, func, *args):
	import core
	core.callLater(ms, func, *args)


def _say(text):
	import ui
	ui.message(text)


RADIO_CONTAINER = "_parent_container"


class GHubRadioContainer(GHubElement):
	"""The focusable box around each Noise Gate radio button:
	NVDA treats focus here as focus on the radio itself."""

	def _get_focusRedirect(self):
		child = self.firstChild
		if child is not None and child.role == Role.RADIOBUTTON:
			return child
		return None


class GHubRadio(GHubElement):
	"""A Noise Gate option. Up/Down arrows choose the previous/next option,
	Space or Enter chooses this one; NVDA then says the chosen option."""

	def _group(self):
		box = self.parent
		holder = box.parent if box is not None else None
		radios = []
		child = holder.firstChild if holder is not None else None
		n = 0
		while child is not None and n < 60:
			if attrs(child).get("id", "").endswith(RADIO_CONTAINER):
				r = child.firstChild
				if r is not None and r.role == Role.RADIOBUTTON:
					radios.append(r)
			child = child.next
			n += 1
		return radios

	def _indexIn(self, radios):
		myId = attrs(self).get("id", "")
		for i, r in enumerate(radios):
			if attrs(r).get("id", "") == myId:
				return i
		return -1

	def _choose(self, target):
		name = target.name
		try:
			target.doAction()
		except Exception:
			log.debugWarning("G HUB Access: radio click failed", exc_info=True)
		try:
			target.setFocus()
		except Exception:
			pass
		_later(500, self._confirm, target, name)

	@staticmethod
	def _confirm(target, name):
		try:
			checked = State.CHECKED in target.states
		except Exception:
			return
		_say(tr("selected", name) if checked else tr("notChanged", name))

	def _move(self, step, gesture):
		radios = self._group()
		i = self._indexIn(radios)
		if i < 0:
			gesture.send()
			return
		j = i + step
		if 0 <= j < len(radios):
			self._choose(radios[j])
		else:
			self._choose(radios[i])

	def script_prevOption(self, gesture):
		self._move(-1, gesture)

	def script_nextOption(self, gesture):
		self._move(1, gesture)

	def script_chooseThis(self, gesture):
		self._choose(self)

	__gestures = {
		"kb:upArrow": "prevOption",
		"kb:leftArrow": "prevOption",
		"kb:downArrow": "nextOption",
		"kb:rightArrow": "nextOption",
		"kb:space": "chooseThis",
		"kb:enter": "chooseThis",
	}


class GHubPreset(GHubElement):
	"""A preset in the Mic EQ (or Headphones EQ) list. Up/Down arrows move
	between presets, Enter or Space chooses one and NVDA says it was chosen."""

	def _presets(self):
		item = self.parent
		lst = item.parent if item is not None else None
		buttons = []
		child = lst.firstChild if lst is not None else None
		n = 0
		while child is not None and n < 100:
			if "PresetListItem" in attrs(child).get("class", ""):
				b = child.firstChild
				if b is not None and b.role == Role.BUTTON:
					buttons.append(b)
			child = child.next
			n += 1
		return buttons

	def _move(self, step, gesture):
		buttons = self._presets()
		myId = attrs(self).get("id", "")
		ids = [attrs(b).get("id", "") for b in buttons]
		if myId not in ids:
			gesture.send()
			return
		j = ids.index(myId) + step
		if 0 <= j < len(buttons):
			buttons[j].setFocus()

	def script_prevPreset(self, gesture):
		self._move(-1, gesture)

	def script_nextPreset(self, gesture):
		self._move(1, gesture)

	def script_choosePreset(self, gesture):
		gesture.send()
		_later(700, self._confirm, self, self.name)

	@staticmethod
	def _confirm(button, name):
		try:
			chosen = "selected" in attrs(button.parent).get("class", "").split()
		except Exception:
			return
		_say(tr("selected", name) if chosen else tr("notChanged", name))

	__gestures = {
		"kb:upArrow": "prevPreset",
		"kb:downArrow": "nextPreset",
		"kb:enter": "choosePreset",
		"kb:space": "choosePreset",
	}


class AppModule(appModuleHandler.AppModule):
	# G HUB is an application, not a web page: start in focus mode.
	disableBrowseModeByDefault = True

	def chooseNVDAObjectOverlayClasses(self, obj, clsList):
		if not (isinstance(obj, IAccessible) and obj.windowClassName.startswith("Chrome_")):
			return
		cls = GHubElement
		try:
			role = obj.role
			elId = attrs(obj).get("id", "")
			if role == Role.SLIDER and elId in SLIDERS:
				cls = GHubSlider
			elif role == Role.RADIOBUTTON:
				cls = GHubRadio
			elif elId.endswith(RADIO_CONTAINER):
				cls = GHubRadioContainer
			elif role == Role.BUTTON:
				parent = obj.parent
				if parent is not None and "PresetListItem" in attrs(parent).get("class", ""):
					cls = GHubPreset
		except Exception:
			log.debugWarning("G HUB Access: overlay choice failed", exc_info=True)
		clsList.insert(0, cls)
