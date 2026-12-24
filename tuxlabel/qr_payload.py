# SPDX-FileCopyrightText: 2026 Christoph Krogmann
# SPDX-License-Identifier: GPL-3.0-or-later
"""Nutzdaten für QR-Codes: Link, Text, WLAN, Kontakt, Termin, Position.

Was in einem QR-Code steht, ist einfacher Text — aber damit ein Telefon ihn
als WLAN-Zugang oder Kontakt erkennt, muss dieser Text einer festen Form
folgen. Dieses Modul baut diese Formen und kümmert sich vor allem um das
Maskieren von Sonderzeichen: Ein Semikolon im WLAN-Passwort beendet sonst
das Feld, und der Scanner liest Unsinn.

Die eigentliche QR-Kodierung macht ``python3-qrcode``; hier geht es nur um
den Inhalt. Beides ist getrennt, damit sich die Formen ohne Oberfläche und
ohne Bibliothek prüfen lassen.
"""

from __future__ import annotations

#: Kennungen, wie sie in der ``.ptle`` stehen.
URL      = "url"
TEXT     = "text"
WIFI     = "wifi"
VCARD    = "vcard"
EVENT    = "event"
GEO      = "geo"
KINDS = (URL, TEXT, WIFI, VCARD, EVENT, GEO)

#: Verschlüsselungsarten für WLAN.
WIFI_WPA  = "WPA"
WIFI_WEP  = "WEP"
WIFI_OPEN = "nopass"


class PayloadError(ValueError):
    """Die Eingabe ergibt keine gültigen Nutzdaten.

    Trägt einen Übersetzungsschlüssel, keinen fertigen Satz — die Meldung
    landet im Dialog und muss in allen Sprachen erscheinen."""

    def __init__(self, key: str, **params):
        super().__init__(key)
        self.key = key
        self.params = params


# ---------------------------------------------------------------------------
# Maskierung
# ---------------------------------------------------------------------------
def _escape_wifi(text: str) -> str:
    r"""Maskiert ``\ ; , : "`` für das WIFI-Format.

    Ohne das beendet ein Semikolon im Passwort das Feld, und der Scanner
    liest den Rest als nächsten Eintrag."""
    out = []
    for ch in text:
        if ch in '\\;,:"':
            out.append("\\")
        out.append(ch)
    return "".join(out)


def _escape_ical(text: str) -> str:
    r"""Maskiert ``\ ; ,`` und Zeilenumbrüche für vCard und iCalendar.

    Beide Formate trennen Felder mit Semikolon und Werte mit Komma; ein
    Zeilenumbruch im Text würde den Datensatz zerreißen."""
    out = []
    for ch in text:
        if ch in "\\;,":
            out.append("\\")
            out.append(ch)
        elif ch == "\n":
            out.append("\\n")
        elif ch == "\r":
            pass
        else:
            out.append(ch)
    return "".join(out)


# ---------------------------------------------------------------------------
# Die einzelnen Formen
# ---------------------------------------------------------------------------
def _url(felder: dict) -> str:
    adresse = (felder.get("url") or "").strip()
    if not adresse:
        raise PayloadError("qr.err_empty")
    # Ohne Schema behandeln viele Scanner die Eingabe als Text statt als
    # Adresse. »www.« ist das verbreitetste Versehen, deshalb ergänzen.
    if "://" not in adresse and not adresse.lower().startswith("mailto:"):
        adresse = "https://" + adresse.lstrip("/")
    return adresse


def _text(felder: dict) -> str:
    inhalt = felder.get("text") or ""
    if not inhalt.strip():
        raise PayloadError("qr.err_empty")
    return inhalt


def _wifi(felder: dict) -> str:
    ssid = (felder.get("ssid") or "").strip()
    if not ssid:
        raise PayloadError("qr.err_no_ssid")
    art = felder.get("security") or WIFI_WPA
    if art not in (WIFI_WPA, WIFI_WEP, WIFI_OPEN):
        art = WIFI_WPA
    passwort = felder.get("password") or ""
    if art != WIFI_OPEN and not passwort:
        raise PayloadError("qr.err_no_password")

    teile = [f"T:{art}", f"S:{_escape_wifi(ssid)}"]
    if art != WIFI_OPEN:
        teile.append(f"P:{_escape_wifi(passwort)}")
    if felder.get("hidden"):
        teile.append("H:true")
    return "WIFI:" + ";".join(teile) + ";;"


def _vcard(felder: dict) -> str:
    vorname  = (felder.get("first_name") or "").strip()
    nachname = (felder.get("last_name") or "").strip()
    if not (vorname or nachname or (felder.get("org") or "").strip()):
        raise PayloadError("qr.err_no_name")

    voll = " ".join(t for t in (vorname, nachname) if t)
    zeilen = ["BEGIN:VCARD", "VERSION:3.0",
              f"N:{_escape_ical(nachname)};{_escape_ical(vorname)};;;"]
    if voll:
        zeilen.append(f"FN:{_escape_ical(voll)}")
    for schluessel, kennung in (("org", "ORG"), ("title", "TITLE"),
                                ("phone", "TEL"), ("email", "EMAIL"),
                                ("url", "URL")):
        wert = (felder.get(schluessel) or "").strip()
        if wert:
            zeilen.append(f"{kennung}:{_escape_ical(wert)}")
    strasse = (felder.get("street") or "").strip()
    ort     = (felder.get("city") or "").strip()
    plz     = (felder.get("zip") or "").strip()
    land    = (felder.get("country") or "").strip()
    if strasse or ort or plz or land:
        zeilen.append(
            "ADR:;;" + ";".join(_escape_ical(x) for x in
                                (strasse, ort, "", plz, land)))
    zeilen.append("END:VCARD")
    return "\n".join(zeilen)


def _event(felder: dict) -> str:
    titel = (felder.get("summary") or "").strip()
    if not titel:
        raise PayloadError("qr.err_no_summary")
    beginn = (felder.get("start") or "").strip()
    ende   = (felder.get("end") or "").strip()
    if not beginn:
        raise PayloadError("qr.err_no_start")
    if ende and ende < beginn:
        raise PayloadError("qr.err_end_before_start")

    zeilen = ["BEGIN:VEVENT", f"SUMMARY:{_escape_ical(titel)}"]
    ort = (felder.get("location") or "").strip()
    if ort:
        zeilen.append(f"LOCATION:{_escape_ical(ort)}")
    zeilen.append(f"DTSTART:{beginn}")
    if ende:
        zeilen.append(f"DTEND:{ende}")
    zeilen.append("END:VEVENT")
    return "\n".join(zeilen)


def _geo(felder: dict) -> str:
    try:
        breite = float(str(felder.get("lat", "")).replace(",", "."))
        laenge = float(str(felder.get("lon", "")).replace(",", "."))
    except (TypeError, ValueError):
        raise PayloadError("qr.err_geo_number") from None
    if not (-90.0 <= breite <= 90.0):
        raise PayloadError("qr.err_geo_lat")
    if not (-180.0 <= laenge <= 180.0):
        raise PayloadError("qr.err_geo_lon")
    # Punkt als Dezimaltrenner, unabhängig von der Oberflächensprache —
    # das Format ist festgelegt, nicht länderabhängig.
    return f"geo:{breite:.6f},{laenge:.6f}".replace(",", ",")


_BAUER = {
    URL:   _url,
    TEXT:  _text,
    WIFI:  _wifi,
    VCARD: _vcard,
    EVENT: _event,
    GEO:   _geo,
}


# ---------------------------------------------------------------------------
# Öffentlich
# ---------------------------------------------------------------------------
def build(kind: str, felder: dict) -> str:
    """Nutzdaten für *kind* aus den Eingabefeldern.

    Wirft ``PayloadError`` mit einem Übersetzungsschlüssel, wenn Pflichtfelder
    fehlen oder Werte nicht passen."""
    bauer = _BAUER.get(kind)
    if bauer is None:
        raise PayloadError("qr.err_kind")
    return bauer(felder or {})


def check(kind: str, felder: dict):
    """None, wenn *felder* gültig sind, sonst (Schlüssel, Parameter)."""
    try:
        build(kind, felder)
        return None
    except PayloadError as e:
        return e.key, e.params


def ical_timestamp(qdatetime) -> str:
    """QDateTime in die Form ``20261224T100000``.

    Ohne Zeitzonenangabe — das bedeutet in iCalendar »Ortszeit«, und genau
    das will man bei einem Etikett, das vor Ort hängt."""
    return qdatetime.toString("yyyyMMddTHHmmss")
