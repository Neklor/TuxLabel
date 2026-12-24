# SPDX-FileCopyrightText: 2026 Christoph Krogmann
# SPDX-License-Identifier: GPL-3.0-or-later
"""Zusätzliche Dialoge: Einstellungen, Barcode, Über, Tastenkürzel, Hilfe."""

from __future__ import annotations

from PyQt6.QtCore import Qt, QSettings
from PyQt6.QtGui import QFont
from PyQt6.QtWidgets import (
    QApplication,
    QCheckBox,
    QComboBox,
    QDialog,
    QDialogButtonBox,
    QDoubleSpinBox,
    QFontComboBox,
    QFormLayout,
    QHBoxLayout,
    QDateTimeEdit,
    QLabel,
    QLineEdit,
    QPlainTextEdit,
    QStackedWidget,
    QMessageBox,
    QPushButton,
    QTabWidget,
    QTextBrowser,
    QVBoxLayout,
    QWidget,
)

from . import __version__
from .i18n import (
    LANGUAGE_KEY,
    fmt_number,
    localize_buttons,
    LANGUAGE_PROMPT_KEY,
    available_languages,
    lang_dir_for_user,
    tr,
)
from .label_canvas import (
    TAPE_WIDTHS, MARGIN_SETTING_KEY, MARGIN_DEFAULT_MM, MARGIN_MAX_MM,
)
from .update_check import (
    UPDATE_CHECK_KEY, UPDATE_CHECK_DEFAULT,
)
from .theme import DARK_MODE_KEY, apply_theme
from . import barcode as _bc
from . import qr_payload as _qp


_FONT_SIZES = [6, 7, 8, 9, 10, 11, 12, 14, 16, 18, 20, 22, 24, 28, 32, 36, 48, 72]


class SettingsDialog(QDialog):
    """Programm-Einstellungen: Voreinstellungen + Darstellung + Sprache.

    Liest/schreibt dieselben QSettings-Schlüssel, die auch der
    »Standard«-Knopf in der Werkzeugleiste setzt — die beiden Wege bleiben
    damit konsistent. Der Reset-zu-Werksstandard ist hier eingebettet."""

    # Werkseinstellungen, die der »Auf Werksstandard zurücksetzen«-Knopf anwendet
    FACTORY = {
        "tape_width":     "12mm",
        "font_family":    "Noto Serif",
        "font_size":      12,
        "font_bold":      False,
        "font_italic":    False,
        "font_underline": False,
        "font_strikeout": False,
        "flag_print_middle_line": True,
        MARGIN_SETTING_KEY: MARGIN_DEFAULT_MM,
        UPDATE_CHECK_KEY:   UPDATE_CHECK_DEFAULT,
        DARK_MODE_KEY:    False,
        LANGUAGE_KEY:     "de",
    }

    def __init__(self, parent=None):
        super().__init__(parent)
        self.setWindowTitle(tr("settings.title"))
        self.setMinimumWidth(460)

        # Merkt sich, ob »Auf Werksstandard zurücksetzen« gedrückt wurde —
        # wird erst beim OK wirksam (Abbrechen verwirft auch das).
        self._factory_reset_requested = False

        layout = QVBoxLayout(self)
        tabs = QTabWidget(self)
        layout.addWidget(tabs)
        tabs.addTab(self._defaults_tab(), tr("settings.tab_defaults"))
        tabs.addTab(self._appearance_tab(), tr("settings.tab_appearance"))
        tabs.addTab(self._language_tab(), tr("settings.tab_language"))

        buttons = QDialogButtonBox(
            QDialogButtonBox.StandardButton.Ok |
            QDialogButtonBox.StandardButton.Cancel |
            QDialogButtonBox.StandardButton.RestoreDefaults,
        )
        localize_buttons(buttons)
        reset_btn = buttons.button(QDialogButtonBox.StandardButton.RestoreDefaults)
        reset_btn.setText(tr("settings.reset_button"))
        reset_btn.clicked.connect(self._reset_to_factory)
        buttons.accepted.connect(self._on_accept)
        buttons.rejected.connect(self.reject)
        layout.addWidget(buttons)

    def _defaults_tab(self) -> QWidget:
        w = QWidget()
        form = QFormLayout(w)
        s = QSettings()

        self._tape_combo = QComboBox()
        for label in TAPE_WIDTHS:
            self._tape_combo.addItem(label)
        current_tape = s.value("tape_width", self.FACTORY["tape_width"])
        if current_tape in TAPE_WIDTHS:
            self._tape_combo.setCurrentText(current_tape)
        form.addRow(tr("settings.default_tape"), self._tape_combo)

        self._font_combo = QFontComboBox()
        self._font_combo.setCurrentFont(
            QFont(s.value("font_family", self.FACTORY["font_family"]))
        )
        form.addRow(tr("settings.default_font"), self._font_combo)

        self._size_combo = QComboBox()
        for pt in _FONT_SIZES:
            self._size_combo.addItem(f"{pt} pt", pt)
        self._set_size_combo(s.value("font_size", self.FACTORY["font_size"], int))
        form.addRow(tr("settings.default_size"), self._size_combo)

        # --- Kontrollkästchen für Schriftstil ---
        fmt_widget = QWidget()
        fmt_row = QHBoxLayout(fmt_widget)
        fmt_row.setContentsMargins(0, 0, 0, 0)
        fmt_row.setSpacing(12)

        self._cb_bold = QCheckBox(tr("settings.bold"))
        bf = self._cb_bold.font(); bf.setBold(True); self._cb_bold.setFont(bf)
        self._cb_bold.setChecked(s.value("font_bold", self.FACTORY["font_bold"], bool))
        fmt_row.addWidget(self._cb_bold)

        self._cb_italic = QCheckBox(tr("settings.italic"))
        itf = self._cb_italic.font(); itf.setItalic(True); self._cb_italic.setFont(itf)
        self._cb_italic.setChecked(s.value("font_italic", self.FACTORY["font_italic"], bool))
        fmt_row.addWidget(self._cb_italic)

        self._cb_underline = QCheckBox(tr("settings.underline"))
        self._cb_underline.setStyleSheet("QCheckBox { text-decoration: underline; }")
        self._cb_underline.setChecked(
            s.value("font_underline", self.FACTORY["font_underline"], bool)
        )
        fmt_row.addWidget(self._cb_underline)

        self._cb_strikeout = QCheckBox(tr("settings.strikeout"))
        self._cb_strikeout.setChecked(
            s.value("font_strikeout", self.FACTORY["font_strikeout"], bool)
        )
        fmt_row.addWidget(self._cb_strikeout)
        fmt_row.addStretch(1)
        form.addRow(tr("settings.default_style"), fmt_widget)

        # --- Druckoptionen für Kabelfähnchen ---
        self._cb_flag_midline = QCheckBox(tr("settings.flag_midline"))
        self._cb_flag_midline.setChecked(
            s.value("flag_print_middle_line",
                    self.FACTORY["flag_print_middle_line"], bool)
        )
        form.addRow(tr("settings.flag_row"), self._cb_flag_midline)

        # --- Sicherheitsrand ---
        self._margin_spin = QDoubleSpinBox()
        self._margin_spin.setRange(0.0, MARGIN_MAX_MM)
        self._margin_spin.setSingleStep(0.5)
        self._margin_spin.setDecimals(1)
        self._margin_spin.setSuffix(tr("toolbar.mm_suffix"))
        self._margin_spin.setToolTip(tr("settings.margin_tip"))
        self._margin_spin.setValue(
            s.value(MARGIN_SETTING_KEY, MARGIN_DEFAULT_MM, float))
        form.addRow(tr("settings.margin_row"), self._margin_spin)

        # --- Update-Prüfung ---
        self._cb_update = QCheckBox(tr("settings.update_check"))
        self._cb_update.setToolTip(tr("settings.update_tip"))
        self._cb_update.setChecked(
            s.value(UPDATE_CHECK_KEY, UPDATE_CHECK_DEFAULT, bool))
        form.addRow(tr("settings.update_row"), self._cb_update)

        hint = QLabel(tr("settings.defaults_hint"))
        hint.setWordWrap(True)
        hint.setStyleSheet("QLabel { color: #888888; padding-top: 8px; }")
        form.addRow(hint)
        return w

    def _set_size_combo(self, pt: int) -> None:
        for i in range(self._size_combo.count()):
            if self._size_combo.itemData(i) == pt:
                self._size_combo.setCurrentIndex(i)
                return

    def _reset_to_factory(self) -> None:
        """Setzt jedes Feld des Dialogs auf die Werkseinstellungen zurück.
        Der Nutzer muss dennoch »OK« klicken, um sie tatsächlich zu
        speichern — »Abbrechen« macht sie rückgängig."""
        self._tape_combo.setCurrentText(self.FACTORY["tape_width"])
        self._font_combo.setCurrentFont(QFont(self.FACTORY["font_family"]))
        self._set_size_combo(self.FACTORY["font_size"])
        self._cb_bold.setChecked(self.FACTORY["font_bold"])
        self._cb_italic.setChecked(self.FACTORY["font_italic"])
        self._cb_underline.setChecked(self.FACTORY["font_underline"])
        self._cb_strikeout.setChecked(self.FACTORY["font_strikeout"])
        self._cb_flag_midline.setChecked(self.FACTORY["flag_print_middle_line"])
        self._margin_spin.setValue(self.FACTORY[MARGIN_SETTING_KEY])
        self._cb_update.setChecked(self.FACTORY[UPDATE_CHECK_KEY])
        self._cb_dark_mode.setChecked(self.FACTORY[DARK_MODE_KEY])
        self._lang_combo.setCurrentIndex(0)   # Deutsch (eingebaut)
        self._factory_reset_requested = True

    def _appearance_tab(self) -> QWidget:
        w = QWidget()
        form = QFormLayout(w)
        s = QSettings()

        self._cb_dark_mode = QCheckBox(tr("settings.dark_mode"))
        self._cb_dark_mode.setChecked(
            s.value(DARK_MODE_KEY, self.FACTORY[DARK_MODE_KEY], bool)
        )
        form.addRow(tr("settings.theme_row"), self._cb_dark_mode)

        info = QLabel(tr("settings.dark_hint"))
        info.setWordWrap(True)
        info.setStyleSheet("QLabel { color: #888888; padding-top: 8px; }")
        form.addRow(info)
        return w

    def _language_tab(self) -> QWidget:
        w = QWidget()
        form = QFormLayout(w)

        # Alle Sprachen: eingebautes Deutsch + jede JSON-Datei im Ordner »lang«.
        # Der Sprachcode liegt als itemData hinter dem Anzeigenamen.
        self._lang_combo = QComboBox()
        current = str(QSettings().value(LANGUAGE_KEY, "de"))
        for lang in available_languages():
            self._lang_combo.addItem(lang["name"], lang["code"])
            if lang["code"] == current:
                self._lang_combo.setCurrentIndex(self._lang_combo.count() - 1)

        btn_folder = QPushButton(tr("settings.open_lang_folder"))
        btn_folder.setToolTip(tr("settings.open_lang_folder_tip"))
        btn_folder.clicked.connect(self._open_lang_folder)

        row = QHBoxLayout()
        row.addWidget(self._lang_combo, 1)
        row.addWidget(btn_folder)
        form.addRow(tr("settings.language_row"), row)

        info = QLabel(tr("settings.language_hint"))
        info.setWordWrap(True)
        info.setStyleSheet("QLabel { color: #888888; padding-top: 8px; }")
        form.addRow(info)
        return w

    def _open_lang_folder(self) -> None:
        """Öffnet den Sprachordner im Dateimanager des Systems."""
        from PyQt6.QtCore import QUrl
        from PyQt6.QtGui import QDesktopServices
        QDesktopServices.openUrl(QUrl.fromLocalFile(str(lang_dir_for_user())))

    def _on_accept(self) -> None:
        s = QSettings()
        s.setValue("tape_width",     self._tape_combo.currentText())
        s.setValue("font_family",    self._font_combo.currentFont().family())
        s.setValue("font_size",      self._size_combo.currentData())
        s.setValue("font_bold",      self._cb_bold.isChecked())
        s.setValue("font_italic",    self._cb_italic.isChecked())
        s.setValue("font_underline", self._cb_underline.isChecked())
        s.setValue("font_strikeout", self._cb_strikeout.isChecked())
        s.setValue("flag_print_middle_line", self._cb_flag_midline.isChecked())
        s.setValue(MARGIN_SETTING_KEY, self._margin_spin.value())
        s.setValue(UPDATE_CHECK_KEY, self._cb_update.isChecked())

        # Sprache: alle Texte entstehen beim Aufbau der Fenster, daher wird die
        # neue Sprache erst beim nächsten Programmstart wirksam.
        new_lang = self._lang_combo.currentData() or "de"
        old_lang = str(s.value(LANGUAGE_KEY, "de"))
        s.setValue(LANGUAGE_KEY, new_lang)
        if self._factory_reset_requested:
            # Werksstandard: den automatischen Sprachvorschlag beim nächsten
            # Start wieder zulassen.
            s.remove(LANGUAGE_PROMPT_KEY)
        if new_lang != old_lang:
            QMessageBox.information(
                self,
                tr("settings.language_restart_title"),
                tr("settings.language_restart_body"),
            )

        dark = self._cb_dark_mode.isChecked()
        s.setValue(DARK_MODE_KEY, dark)
        app = QApplication.instance()
        if app is not None:
            apply_theme(app, dark)  # sofort auf alle Fenster anwenden
        # Selbstgezeichnete Icons + Zeichenflächen-Hintergrund nachziehen.
        # Den Wert explizit übergeben — die Palette aktualisiert sich erst
        # asynchron, ein sofortiges Auslesen wäre also noch der alte Zustand.
        parent = self.parent()
        if parent is not None and hasattr(parent, "refresh_theme"):
            parent.refresh_theme(dark)
        # Der Sicherheitsrand verändert Auto-Länge und Markierungen — die
        # Zeichenfläche muss ihn sofort übernehmen, nicht erst beim Neustart.
        if parent is not None and hasattr(parent, "refresh_margin"):
            parent.refresh_margin()
        # Beim Einschalten gleich einmal nachsehen, beim Ausschalten einen
        # offenen Hinweis entfernen.
        if parent is not None and hasattr(parent, "refresh_update_setting"):
            parent.refresh_update_setting()

        self.accept()


class AboutDialog(QDialog):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setWindowTitle(tr("about.title"))
        self.setMinimumWidth(360)

        layout = QVBoxLayout(self)

        title = QLabel("<h2>TuxLabel</h2>")
        title.setTextFormat(Qt.TextFormat.RichText)
        layout.addWidget(title)

        # Version aus tuxlabel/__init__.py — die einzige Quelle der Wahrheit.
        version = QLabel(tr("about.version", version=__version__))
        version.setTextFormat(Qt.TextFormat.RichText)
        layout.addWidget(version)

        body = QLabel(tr("about.body"))
        body.setTextFormat(Qt.TextFormat.RichText)
        body.setWordWrap(True)
        layout.addWidget(body)

        legal = QLabel(tr("about.legal"))
        legal.setTextFormat(Qt.TextFormat.RichText)
        legal.setWordWrap(True)
        legal.setOpenExternalLinks(True)   # Projektseite im Browser öffnen
        layout.addWidget(legal)

        buttons = QDialogButtonBox(QDialogButtonBox.StandardButton.Ok)
        localize_buttons(buttons)
        buttons.accepted.connect(self.accept)
        layout.addWidget(buttons)


class ShortcutsDialog(QDialog):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setWindowTitle(tr("shortcuts.title"))
        self.setMinimumSize(440, 500)

        layout = QVBoxLayout(self)
        browser = QTextBrowser(self)
        browser.setHtml(self._html())
        layout.addWidget(browser)

        buttons = QDialogButtonBox(QDialogButtonBox.StandardButton.Close)
        localize_buttons(buttons)
        buttons.rejected.connect(self.reject)
        buttons.accepted.connect(self.accept)
        layout.addWidget(buttons)

    def _html(self) -> str:
        # Die Abschnitte kommen aus der Sprachdatei als
        # [Titel, [[Kürzel, Beschreibung], …]] — auch die Kürzel selbst sind
        # übersetzbar (»Strg« ↔ »Ctrl«).
        sections = tr("shortcuts.sections")
        parts = ["<html><body style='font-family: sans-serif;'>"]
        for section, rows in sections:
            parts.append(f"<h3>{section}</h3>")
            parts.append("<table cellpadding='4' cellspacing='0'>")
            for shortcut, action in rows:
                parts.append(
                    "<tr>"
                    f"<td style='padding-right: 24px; font-family: monospace;'>"
                    f"<b>{shortcut}</b></td>"
                    f"<td>{action}</td>"
                    "</tr>"
                )
            parts.append("</table>")
        parts.append("</body></html>")
        return "".join(parts)


class HelpDialog(QDialog):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setWindowTitle(tr("help.title"))
        self.setMinimumSize(580, 560)

        layout = QVBoxLayout(self)
        browser = QTextBrowser(self)
        browser.setHtml(str(tr("help.html")))
        layout.addWidget(browser)

        buttons = QDialogButtonBox(QDialogButtonBox.StandardButton.Close)
        localize_buttons(buttons)
        buttons.rejected.connect(self.reject)
        buttons.accepted.connect(self.accept)
        layout.addWidget(buttons)


#: Unterhalb dieser druckbaren Höhe wird das Lesen unzuverlässig. Erfahrungs-
#: wert, keine Norm: Scanner brauchen ein Stück Balken, um die Zeile zu
#: finden. Auf 6-mm-Band sind nur 3 mm bedruckbar.
BARCODE_HEIGHT_HINT_MM = 8.0


class BarcodeDialog(QDialog):
    """Nummer eingeben, Art wählen, Klarschrift an oder aus.

    Derselbe Dialog legt einen Barcode an und ändert einen vorhandenen —
    deshalb nimmt er die Startwerte entgegen und gibt sie über ``values()``
    zurück, statt selbst ein Element anzufassen."""

    def __init__(self, parent=None, data: str = "",
                 symbology: str = _bc.CODE128, show_text: bool = True,
                 printable_mm: float | None = None):
        super().__init__(parent)
        self.setWindowTitle(str(tr("barcode.title")))
        self.setMinimumWidth(420)

        layout = QVBoxLayout(self)
        form = QFormLayout()
        layout.addLayout(form)

        self._kind = QComboBox()
        self._kind.addItem(str(tr("barcode.kind_code128")), _bc.CODE128)
        self._kind.addItem(str(tr("barcode.kind_ean13")),   _bc.EAN13)
        i = self._kind.findData(symbology)
        self._kind.setCurrentIndex(max(0, i))
        form.addRow(tr("barcode.kind_row"), self._kind)

        self._input = QLineEdit(data)
        form.addRow(tr("barcode.data_row"), self._input)

        self._cb_text = QCheckBox(tr("barcode.show_text"))
        self._cb_text.setChecked(show_text)
        form.addRow("", self._cb_text)

        # Rückmeldung zur Eingabe. Steht immer da, damit der Dialog beim
        # Tippen nicht springt.
        self._info = QLabel()
        self._info.setWordWrap(True)
        layout.addWidget(self._info)

        if printable_mm is not None and printable_mm < BARCODE_HEIGHT_HINT_MM:
            # fmt_number statt roher Formatierung: Sonst steht im Deutschen,
            # Spanischen und Französischen ein Punkt, wo ein Komma hingehört.
            warn = QLabel(tr("barcode.narrow_tape",
                             mm=fmt_number(printable_mm, 1)))
            warn.setWordWrap(True)
            warn.setStyleSheet(
                "QLabel { background: #FFF3CD; color: #856404;"
                " border: 1px solid #FFEAA7; border-radius: 4px; padding: 6px; }")
            layout.addWidget(warn)

        self._buttons = QDialogButtonBox(
            QDialogButtonBox.StandardButton.Ok
            | QDialogButtonBox.StandardButton.Cancel)
        localize_buttons(self._buttons)
        self._buttons.accepted.connect(self.accept)
        self._buttons.rejected.connect(self.reject)
        layout.addWidget(self._buttons)

        self._input.textChanged.connect(self._revalidate)
        self._kind.currentIndexChanged.connect(self._revalidate)
        self._revalidate()
        self._input.setFocus()

    def _revalidate(self) -> None:
        """Hält OK und den Hinweistext am Stand der Eingabe.

        Die Prüfung läuft durch denselben Kodierer wie der Druck — was hier
        angenommen wird, lässt sich auch erzeugen."""
        text = self._input.text().strip()
        sym  = self._kind.currentData()
        if not text:
            self._info.setText(str(tr("barcode.hint_" + ("ean13" if sym == _bc.EAN13
                                                         else "code128"))))
            self._info.setStyleSheet("QLabel { color: #888888; }")
            ok = False
        else:
            fehler = _bc.check_input(text, sym)
            if fehler is not None:
                schluessel, params = fehler
            if fehler is None:
                voll = _bc.normalize(text, sym)
                if sym == _bc.EAN13 and voll != text:
                    # Prüfziffer ergänzt — das soll der Nutzer sehen.
                    self._info.setText(str(tr("barcode.check_added", code=voll)))
                else:
                    self._info.setText(str(tr("barcode.ok", code=voll)))
                self._info.setStyleSheet("QLabel { color: #2E7D32; }")
                ok = True
            else:
                self._info.setText(str(tr(schluessel, **params)))
                self._info.setStyleSheet("QLabel { color: #C62828; }")
                ok = False
        self._buttons.button(QDialogButtonBox.StandardButton.Ok).setEnabled(ok)

    def values(self) -> tuple[str, str, bool]:
        """(Nummer, Barcode-Art, Klarschrift anzeigen)."""
        return (self._input.text().strip(),
                self._kind.currentData(),
                self._cb_text.isChecked())


#: Ab so vielen Druckpunkten je Modul ist ein QR-Code verlässlich lesbar.
#: Zwei Punkte sind die Untergrenze, drei der übliche Wert — darunter
#: verschluckt der Thermodruck einzelne Module, und die Fehlerkorrektur
#: kann das nur begrenzt auffangen.
QR_DOTS_GOOD = 3.0
QR_DOTS_MIN  = 2.0


def _zeile(form: QFormLayout, label_key: str, widget):
    form.addRow(tr(label_key), widget)
    return widget


class QrDialog(QDialog):
    """QR-Code anlegen oder ändern.

    Die Art bestimmt, welche Felder erscheinen; dahinter liegt ein
    QStackedWidget mit einer Seite je Art. Die Prüfung läuft durch denselben
    Erzeuger wie der Druck, und der Hinweis zur Lesbarkeit rechnet mit der
    tatsächlichen Modulzahl — eine lange Visitenkarte ergibt viel mehr
    Module als eine kurze Adresse und wird auf demselben Band unlesbar."""

    def __init__(self, parent=None, kind: str = _qp.URL,
                 fields: dict | None = None, printable_mm: float | None = None):
        super().__init__(parent)
        self.setWindowTitle(str(tr("qr.title")))
        self.setMinimumWidth(460)
        self._printable_mm = printable_mm
        felder = dict(fields or {})

        layout = QVBoxLayout(self)
        kopf = QFormLayout()
        layout.addLayout(kopf)

        self._kind = QComboBox()
        for k, key in ((_qp.URL,   "qr.kind_url"),
                       (_qp.TEXT,  "qr.kind_text"),
                       (_qp.WIFI,  "qr.kind_wifi"),
                       (_qp.VCARD, "qr.kind_vcard"),
                       (_qp.EVENT, "qr.kind_event"),
                       (_qp.GEO,   "qr.kind_geo")):
            self._kind.addItem(str(tr(key)), k)
        i = self._kind.findData(kind)
        self._kind.setCurrentIndex(max(0, i))
        kopf.addRow(tr("qr.kind_row"), self._kind)

        self._seiten = QStackedWidget()
        layout.addWidget(self._seiten)
        self._w: dict[str, dict] = {}
        self._index: dict[str, int] = {}
        for k, bauen in ((_qp.URL,   self._seite_url),
                         (_qp.TEXT,  self._seite_text),
                         (_qp.WIFI,  self._seite_wifi),
                         (_qp.VCARD, self._seite_vcard),
                         (_qp.EVENT, self._seite_event),
                         (_qp.GEO,   self._seite_geo)):
            self._index[k] = self._seiten.addWidget(bauen(felder))
        self._seiten.setCurrentIndex(self._index[self._kind.currentData()])

        self._info = QLabel()
        self._info.setWordWrap(True)
        layout.addWidget(self._info)

        self._warn = QLabel()
        self._warn.setWordWrap(True)
        self._warn.setStyleSheet(
            "QLabel { background: #FFF3CD; color: #856404;"
            " border: 1px solid #FFEAA7; border-radius: 4px; padding: 6px; }")
        self._warn.hide()
        layout.addWidget(self._warn)

        self._buttons = QDialogButtonBox(
            QDialogButtonBox.StandardButton.Ok
            | QDialogButtonBox.StandardButton.Cancel)
        localize_buttons(self._buttons)
        self._buttons.accepted.connect(self.accept)
        self._buttons.rejected.connect(self.reject)
        layout.addWidget(self._buttons)

        self._kind.currentIndexChanged.connect(self._auf_art_gewechselt)
        for seite in self._w.values():
            for widget in seite.values():
                for signal in ("textChanged", "currentIndexChanged",
                               "stateChanged", "dateTimeChanged"):
                    if hasattr(widget, signal):
                        getattr(widget, signal).connect(self._pruefen)
                        break
        self._pruefen()

    # --- die einzelnen Seiten -----------------------------------------
    def _neue_seite(self, kind: str):
        w = QWidget(); form = QFormLayout(w)
        form.setContentsMargins(0, 0, 0, 0)
        self._w[kind] = {}
        return w, form

    def _seite_url(self, f):
        w, form = self._neue_seite(_qp.URL)
        e = QLineEdit(f.get("url", "")); e.setPlaceholderText("github.com/Neklor/TuxLabel")
        self._w[_qp.URL]["url"] = _zeile(form, "qr.field_url", e)
        return w

    def _seite_text(self, f):
        w, form = self._neue_seite(_qp.TEXT)
        e = QPlainTextEdit(f.get("text", "")); e.setFixedHeight(90)
        self._w[_qp.TEXT]["text"] = _zeile(form, "qr.field_text", e)
        return w

    def _seite_wifi(self, f):
        w, form = self._neue_seite(_qp.WIFI)
        d = self._w[_qp.WIFI]
        d["ssid"] = _zeile(form, "qr.field_ssid", QLineEdit(f.get("ssid", "")))
        d["password"] = _zeile(form, "qr.field_password",
                               QLineEdit(f.get("password", "")))
        art = QComboBox()
        art.addItem("WPA / WPA2 / WPA3", _qp.WIFI_WPA)
        art.addItem("WEP", _qp.WIFI_WEP)
        art.addItem(str(tr("qr.wifi_open")), _qp.WIFI_OPEN)
        i = art.findData(f.get("security", _qp.WIFI_WPA))
        art.setCurrentIndex(max(0, i))
        d["security"] = _zeile(form, "qr.field_security", art)
        cb = QCheckBox(tr("qr.field_hidden")); cb.setChecked(bool(f.get("hidden")))
        d["hidden"] = cb
        form.addRow("", cb)
        hinweis = QLabel(tr("qr.wifi_privacy"))
        hinweis.setWordWrap(True)
        hinweis.setStyleSheet("QLabel { color: #888888; padding-top: 6px; }")
        form.addRow(hinweis)
        return w

    def _seite_vcard(self, f):
        w, form = self._neue_seite(_qp.VCARD)
        d = self._w[_qp.VCARD]
        for schluessel, key in (("first_name", "qr.field_first_name"),
                                ("last_name",  "qr.field_last_name"),
                                ("org",        "qr.field_org"),
                                ("title",      "qr.field_title"),
                                ("phone",      "qr.field_phone"),
                                ("email",      "qr.field_email"),
                                ("url",        "qr.field_homepage"),
                                ("street",     "qr.field_street"),
                                ("zip",        "qr.field_zip"),
                                ("city",       "qr.field_city"),
                                ("country",    "qr.field_country")):
            d[schluessel] = _zeile(form, key, QLineEdit(f.get(schluessel, "")))
        return w

    def _seite_event(self, f):
        from PyQt6.QtCore import QDateTime
        w, form = self._neue_seite(_qp.EVENT)
        d = self._w[_qp.EVENT]
        d["summary"]  = _zeile(form, "qr.field_summary", QLineEdit(f.get("summary", "")))
        d["location"] = _zeile(form, "qr.field_location", QLineEdit(f.get("location", "")))
        jetzt = QDateTime.currentDateTime()
        for schluessel, key, vorgabe in (("start", "qr.field_start", jetzt),
                                         ("end",   "qr.field_end",
                                          jetzt.addSecs(3600))):
            de = QDateTimeEdit()
            de.setCalendarPopup(True)
            de.setDisplayFormat(str(tr("qr.datetime_format")))
            gespeichert = f.get(schluessel)
            if gespeichert:
                de.setDateTime(QDateTime.fromString(gespeichert, "yyyyMMddTHHmmss"))
            else:
                de.setDateTime(vorgabe)
            d[schluessel] = _zeile(form, key, de)
        return w

    def _seite_geo(self, f):
        w, form = self._neue_seite(_qp.GEO)
        d = self._w[_qp.GEO]
        for schluessel, key, platzhalter in (("lat", "qr.field_lat", "50,9375"),
                                             ("lon", "qr.field_lon", "6,9603")):
            e = QLineEdit(str(f.get(schluessel, "")))
            e.setPlaceholderText(platzhalter)
            d[schluessel] = _zeile(form, key, e)
        return w

    # --- Zustand -------------------------------------------------------
    def _auf_art_gewechselt(self) -> None:
        self._seiten.setCurrentIndex(self._index[self._kind.currentData()])
        self._pruefen()

    def _felder(self) -> dict:
        kind = self._kind.currentData()
        aus = {}
        for name, widget in self._w[kind].items():
            if isinstance(widget, QPlainTextEdit):
                aus[name] = widget.toPlainText()
            elif isinstance(widget, QComboBox):
                aus[name] = widget.currentData()
            elif isinstance(widget, QCheckBox):
                aus[name] = widget.isChecked()
            elif isinstance(widget, QDateTimeEdit):
                aus[name] = _qp.ical_timestamp(widget.dateTime())
            else:
                aus[name] = widget.text()
        return aus

    def _pruefen(self) -> None:
        """Hält OK, Meldung und Lesbarkeitshinweis am Stand der Eingabe."""
        from .qr_item import encode_matrix, QUIET_ZONE, library_available

        kind = self._kind.currentData()
        felder = self._felder()
        fehler = _qp.check(kind, felder)
        self._warn.hide()

        if not library_available():
            self._info.setText(str(tr("qr.err_no_library")))
            self._info.setStyleSheet("QLabel { color: #C62828; }")
            self._buttons.button(QDialogButtonBox.StandardButton.Ok).setEnabled(False)
            return

        if fehler is not None:
            schluessel, params = fehler
            self._info.setText(str(tr(schluessel, **params)))
            self._info.setStyleSheet("QLabel { color: #888888; }"
                                     if schluessel == "qr.err_empty"
                                     else "QLabel { color: #C62828; }")
            self._buttons.button(QDialogButtonBox.StandardButton.Ok).setEnabled(False)
            return

        daten = _qp.build(kind, felder)
        matrix = encode_matrix(daten)
        if not matrix:
            self._info.setText(str(tr("qr.err_too_much")))
            self._info.setStyleSheet("QLabel { color: #C62828; }")
            self._buttons.button(QDialogButtonBox.StandardButton.Ok).setEnabled(False)
            return

        module = len(matrix) + 2 * QUIET_ZONE
        self._info.setText(str(tr("qr.ok", chars=len(daten), modules=module)))
        self._info.setStyleSheet("QLabel { color: #2E7D32; }")
        self._buttons.button(QDialogButtonBox.StandardButton.Ok).setEnabled(True)

        # Lesbarkeit: Wie viele Druckpunkte bleiben je Modul, wenn der Code
        # die druckbare Höhe ausfüllt? Gerechnet wird ohne die Randzone — die
        # muss nur leer sein, und dafür reicht das unbedruckte Band neben dem
        # Druckbereich.
        if self._printable_mm:
            punkte = (self._printable_mm / len(matrix)) / (25.4 / 180.0)
            if punkte < QR_DOTS_MIN:
                self._warn.setText(str(tr("qr.warn_too_small",
                                          dots=fmt_number(punkte, 1))))
                self._warn.show()
            elif punkte < QR_DOTS_GOOD:
                self._warn.setText(str(tr("qr.warn_tight",
                                          dots=fmt_number(punkte, 1))))
                self._warn.show()

    def values(self) -> tuple[str, dict]:
        """(Art, Felder)."""
        return self._kind.currentData(), self._felder()
