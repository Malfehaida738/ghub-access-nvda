# -*- coding: utf-8 -*-
# G HUB Access: makes Logitech G HUB usable with NVDA.
# Step 2: a global command that reports the headset battery.

import threading

import globalPluginHandler
import languageHandler
import ui
import wx
from logHandler import log
from scriptHandler import script

from .ghubClient import (
	GHubClient, GHubError, GHubNotRunning, getBatteryDevices, deviceName,
)

# Messages (proper gettext translations come in the packaging step).
MESSAGES = {
	"ar": {
		"battery": "{name}: البطارية {pct} بالمئة",
		"full": "مشحونة بالكامل",
		"charging": "تشحن",
		"notCharging": "لا تشحن",
		"remainingHM": "متبقٍ حوالي {h} ساعة و{m} دقيقة",
		"remainingH": "متبقٍ حوالي {h} ساعة",
		"remainingM": "متبقٍ حوالي {m} دقيقة",
		"critical": "البطارية منخفضة جدًا",
		"chargeError": "يوجد خطأ في الشحن",
		"notRunning": "تعذّر الاتصال ببرنامج G HUB. تأكد أنه يعمل.",
		"noDevice": "لم أجد سماعة متصلة في G HUB.",
		"noBattery": "{name}: تعذّرت قراءة البطارية.",
		"error": "حدث خطأ أثناء قراءة البطارية من G HUB.",
		"description": "ينطق نسبة بطارية سماعة Logitech وحالة الشحن",
		"category": "G HUB",
	},
	"en": {
		"battery": "{name}: battery {pct} percent",
		"full": "fully charged",
		"charging": "charging",
		"notCharging": "not charging",
		"remainingHM": "about {h} hours {m} minutes left",
		"remainingH": "about {h} hours left",
		"remainingM": "about {m} minutes left",
		"critical": "battery critically low",
		"chargeError": "charging error",
		"notRunning": "Could not connect to G HUB. Make sure it is running.",
		"noDevice": "No connected headset found in G HUB.",
		"noBattery": "{name}: could not read the battery.",
		"error": "An error occurred while reading the battery from G HUB.",
		"description": "Reports the Logitech headset battery level and charging state",
		"category": "G HUB",
	},
}


def msg(key, **kw):
	lang = (languageHandler.getLanguage() or "en").split("_")[0]
	table = MESSAGES.get(lang, MESSAGES["en"])
	return table.get(key, MESSAGES["en"][key]).format(**kw)


def describeBattery(dev, b):
	parts = [msg("battery", name=deviceName(dev), pct=int(b.get("percentage", 0)))]
	if b.get("fullyCharged"):
		parts.append(msg("full"))
	elif b.get("charging"):
		parts.append(msg("charging"))
	else:
		parts.append(msg("notCharging"))
		hours = float(b.get("mileage") or 0)
		if hours > 0:
			total = int(round(hours * 60))
			h, m = divmod(total, 60)
			if h and m:
				parts.append(msg("remainingHM", h=h, m=m))
			elif h:
				parts.append(msg("remainingH", h=h))
			else:
				parts.append(msg("remainingM", m=m))
	if b.get("criticalLevel"):
		parts.append(msg("critical"))
	if b.get("chargingError"):
		parts.append(msg("chargeError"))
	sep = "، " if (languageHandler.getLanguage() or "").startswith("ar") else ", "
	return sep.join(parts)


def readBatteryReport():
	try:
		with GHubClient() as client:
			devs = getBatteryDevices(client)
			if not devs:
				return msg("noDevice")
			lines = []
			for dev in devs:
				try:
					b = client.get("/battery/%s/state" % dev["id"])
					lines.append(describeBattery(dev, b))
				except GHubError as e:
					log.debugWarning("G HUB battery read failed for %s: %s" % (dev.get("id"), e))
					lines.append(msg("noBattery", name=deviceName(dev)))
			return ". ".join(lines)
	except GHubNotRunning as e:
		log.debugWarning("G HUB not reachable: %s" % e)
		return msg("notRunning")
	except Exception:
		log.error("G HUB Access: battery report failed", exc_info=True)
		return msg("error")


class GlobalPlugin(globalPluginHandler.GlobalPlugin):
	scriptCategory = "G HUB"

	def __init__(self):
		super().__init__()
		self._busy = threading.Lock()

	def _worker(self):
		try:
			text = readBatteryReport()
			wx.CallAfter(ui.message, text)
		finally:
			self._busy.release()

	@script(
		description=msg("description"),
		gesture="kb:NVDA+shift+g",
	)
	def script_reportHeadsetBattery(self, gesture):
		if not self._busy.acquire(blocking=False):
			return
		threading.Thread(target=self._worker, name="ghubAccessBattery", daemon=True).start()
