# SPDX-FileCopyrightText: 2026 Christoph Krogmann
# SPDX-License-Identifier: GPL-3.0-or-later
"""QR-Code-Element für die Etikett-Zeichenfläche.

Wie beim Barcode werden die Module als Rechtecke gezeichnet und nicht als
skaliertes Bild: Beim Umrechnen auf 180 dpi verschmieren sonst die Kanten,
und ein halb getroffenes Modul macht aus Schwarz ein Grau, das kein Scanner
mehr sicher zuordnet.

Zwei Dinge unterscheiden den QR-Code vom Barcode:

* Er bleibt **quadratisch**. Ein verzerrter QR-Code ist unlesbar, deshalb
  ändern alle Griffe Breite und Höhe gemeinsam.
* Die helle Randzone ist mit vier Modulen vorgeschrieben und gehört zur
  Elementgröße, damit kein Textfeld hineinragen kann.

Die Kodierung selbst macht ``python3-qrcode``. Reed-Solomon, Maskierung und
Versionswahl selbst zu schreiben wäre möglich, aber ein Fehler darin ergibt
Codes, die ein Lesegerät annimmt und das nächste verwirft — und das fällt
erst beim Nutzer auf.
"""

from __future__ import annotations

from PyQt6.QtWidgets import QGraphicsItem
from PyQt6.QtCore import Qt, QRectF, QPointF
from PyQt6.QtGui import QPainter, QPen, QColor, QBrush

from . import text_item as _ti
from . import qr_payload as _qp
from .text_item import (
    HANDLE_TL, HANDLE_T, HANDLE_TR, HANDLE_R,
    HANDLE_BR, HANDLE_B, HANDLE_BL, HANDLE_L,
    HANDLE_SIZE, HANDLE_HALF, HANDLE_CURSORS,
    COLOR_HANDLE_FILL, COLOR_HANDLE_BORDER,
    _border_pen,
)

MIN_SIZE = 20.0

#: Vorgeschriebene helle Randzone, in Modulen.
QUIET_ZONE = 4

#: Fehlerkorrekturstufe. M verträgt rund 15 % Verlust und ist der übliche
#: Kompromiss: L macht den Code kleiner, aber ein Kratzer auf dem Band
#: genügt dann schon; Q und H blähen ihn für ein Etikett unnötig auf.
_EC_LEVEL = "M"


def _ppmm() -> float:
    """Szenen-Pixel je Millimeter; spät geholt wegen des Zirkelbezugs."""
    from .label_canvas import PIXELS_PER_MM
    return PIXELS_PER_MM


def encode_matrix(daten: str) -> list[list[bool]]:
    """Modulmatrix für *daten*, ohne Randzone.

    Gibt eine leere Liste zurück, wenn die Bibliothek fehlt oder die Daten
    nicht hineinpassen — der Aufrufer zeigt dann eine Meldung statt zu
    stürzen."""
    if not daten:
        return []
    try:
        import qrcode
    except ImportError:
        return []
    try:
        q = qrcode.QRCode(
            error_correction=getattr(qrcode.constants,
                                     f"ERROR_CORRECT_{_EC_LEVEL}"),
            border=0,          # Randzone zeichnen wir selbst
            box_size=1,
        )
        q.add_data(daten)
        q.make(fit=True)
        return [[bool(z) for z in zeile] for zeile in q.get_matrix()]
    except Exception:
        # Zu viele Daten für die größte Version, oder die Bibliothek
        # stolpert über den Inhalt. Beides ist kein Grund abzustürzen.
        return []


def library_available() -> bool:
    """Ob python3-qrcode vorhanden ist."""
    try:
        import qrcode  # noqa: F401
        return True
    except ImportError:
        return False


class QrBox(QGraphicsItem):
    """Ein QR-Code, verschiebbar und in der Größe änderbar.

    Immer quadratisch: Jeder Griff ändert beide Seiten gemeinsam."""

    def __init__(self, kind: str = _qp.TEXT, fields: dict | None = None,
                 parent=None):
        super().__init__(parent)
        self._kind = kind
        self._fields: dict = dict(fields or {})
        self._data = ""
        self._matrix: list[list[bool]] = []
        self._rect = QRectF(0, 0, 60.0, 60.0)

        self._handle_selected: int | None = None
        self._press_scene_pos: QPointF | None = None
        self._press_rect: QRectF | None = None
        self._press_item_pos: QPointF | None = None

        self.setFlag(QGraphicsItem.GraphicsItemFlag.ItemIsMovable)
        self.setFlag(QGraphicsItem.GraphicsItemFlag.ItemIsSelectable)
        self.setFlag(QGraphicsItem.GraphicsItemFlag.ItemSendsGeometryChanges)
        self.setAcceptHoverEvents(True)

        self.set_content(kind, self._fields)

    # ------------------------------------------------------------------
    # Inhalt
    # ------------------------------------------------------------------
    def set_content(self, kind: str, fields: dict) -> bool:
        """Setzt Art und Felder. False, wenn daraus kein Code entsteht."""
        try:
            daten = _qp.build(kind, fields)
        except _qp.PayloadError:
            return False
        matrix = encode_matrix(daten)
        if not matrix:
            return False
        self.prepareGeometryChange()
        self._kind = kind
        self._fields = dict(fields)
        self._data = daten
        self._matrix = matrix
        self.update()
        return True

    def get_kind(self) -> str:
        return self._kind

    def get_fields(self) -> dict:
        return dict(self._fields)

    def get_data(self) -> str:
        return self._data

    def module_count(self) -> int:
        """Module je Kante, Randzone eingerechnet."""
        return (len(self._matrix) + 2 * QUIET_ZONE) if self._matrix else 0

    def code_module_count(self) -> int:
        """Module je Kante ohne Randzone — der Code selbst."""
        return len(self._matrix) if self._matrix else 0

    def module_size(self) -> float:
        n = self.module_count()
        return self._rect.width() / n if n else 0.0

    def ink_rect(self) -> QRectF:
        """Der Code selbst, ohne die Randzone.

        Die Randzone muss nur *leer* sein, nicht gedruckt — unbedrucktes Band
        ist bereits weiß. Für die Frage, was der Druckbereich abschneidet,
        zählt deshalb nur dieser innere Bereich."""
        rand = QUIET_ZONE * self.module_size()
        return self._rect.adjusted(rand, rand, -rand, -rand)

    def set_size(self, kante: float, _unused: float | None = None) -> None:
        """Setzt die Kantenlänge. Der zweite Wert wird ignoriert — ein
        QR-Code ist quadratisch; die Signatur bleibt der von ImageBox
        ähnlich, damit das Laden einheitlich bleibt."""
        self.prepareGeometryChange()
        k = max(MIN_SIZE, float(kante))
        self._rect = QRectF(0, 0, k, k)
        self.update()

    def natural_size(self, module_px: float) -> float:
        """Kantenlänge, bei der ein Modul *module_px* misst."""
        return self.module_count() * module_px

    def dots_per_module(self, dpi: float = 180.0) -> float:
        """Druckpunkte je Modul bei der aktuellen Größe.

        Unter zwei Punkten wird das Lesen unzuverlässig: Die Module lassen
        sich dann nicht mehr sauber auf das Druckraster abbilden, einzelne
        kippen, und irgendwann reicht die Fehlerkorrektur nicht mehr.
        Nachgemessen — bis 2,0 Punkte kam die Matrix fehlerfrei zurück,
        darunter fielen je nach Größe 70 bis 400 von 841 Modulen falsch.

        Früher wurde die Kantenlänge deshalb auf ganze Punkte gerastet. Das
        ist seit dem Abschalten der Kantenglättung nicht mehr nötig und
        machte die Größenänderung nur grob stufig — ein Schritt war so breit
        wie die Modulzahl, also mehrere Millimeter."""
        n = self.module_count()
        if not n:
            return 0.0
        return (self._rect.width() / n) / ((25.4 / dpi) * _ppmm())

    # ------------------------------------------------------------------
    # Griffe
    # ------------------------------------------------------------------
    def _handle_rects(self) -> dict:
        r = self._rect
        s, hh = HANDLE_SIZE, HANDLE_HALF
        cx, cy = r.center().x(), r.center().y()
        pts = {
            HANDLE_TL: (r.left(),  r.top()),    HANDLE_T:  (cx,        r.top()),
            HANDLE_TR: (r.right(), r.top()),    HANDLE_R:  (r.right(), cy),
            HANDLE_BR: (r.right(), r.bottom()), HANDLE_B:  (cx,        r.bottom()),
            HANDLE_BL: (r.left(),  r.bottom()), HANDLE_L:  (r.left(),  cy),
        }
        return {k: QRectF(x - hh, y - hh, s, s) for k, (x, y) in pts.items()}

    def _handle_at(self, pos: QPointF) -> int | None:
        for handle_id, rect in self._handle_rects().items():
            if rect.contains(pos):
                return handle_id
        return None

    # ------------------------------------------------------------------
    # QGraphicsItem
    # ------------------------------------------------------------------
    def boundingRect(self) -> QRectF:
        return self._rect.adjusted(-HANDLE_SIZE, -HANDLE_SIZE,
                                   HANDLE_SIZE,  HANDLE_SIZE)

    def paint(self, painter: QPainter, option, widget=None) -> None:
        r = self._rect
        n = self.module_count()
        if n and self._matrix:
            mw = r.width() / n
            # Kantenglättung aus. Der Druck kennt nur Schwarz und Weiß;
            # ein grau geglätteter Modulrand wird beim Schwellwert zur
            # Münze geworfen. Nachgemessen: Mit Glättung kippten bei
            # 41x41 Modulen 319 Stück, ohne keines.
            geglaettet = painter.testRenderHint(
                QPainter.RenderHint.Antialiasing)
            painter.setRenderHint(QPainter.RenderHint.Antialiasing, False)
            painter.setPen(Qt.PenStyle.NoPen)
            painter.setBrush(QBrush(QColor("black")))
            # Waagerecht zusammenhängende Module als ein Rechteck zeichnen:
            # weniger Rechtecke, und vor allem keine Fugen dazwischen, die
            # beim Rastern als helle Linien stehen blieben.
            for y, zeile in enumerate(self._matrix):
                x = 0
                while x < len(zeile):
                    if zeile[x]:
                        x2 = x
                        while x2 < len(zeile) and zeile[x2]:
                            x2 += 1
                        painter.drawRect(QRectF(
                            (QUIET_ZONE + x) * mw, (QUIET_ZONE + y) * mw,
                            (x2 - x) * mw, mw))
                        x = x2
                    else:
                        x += 1
            painter.setRenderHint(QPainter.RenderHint.Antialiasing, geglaettet)

        if _ti._PRINTING:
            return

        selected = self.isSelected()
        painter.setPen(_border_pen(selected))
        painter.setBrush(Qt.BrushStyle.NoBrush)
        painter.drawRect(r)
        if selected:
            painter.setBrush(QBrush(COLOR_HANDLE_FILL))
            painter.setPen(QPen(COLOR_HANDLE_BORDER, 1))
            for rect in self._handle_rects().values():
                painter.drawRect(rect)

    # ------------------------------------------------------------------
    # Maus
    # ------------------------------------------------------------------
    def hoverMoveEvent(self, event) -> None:
        handle = self._handle_at(event.pos()) if self.isSelected() else None
        self.setCursor(HANDLE_CURSORS[handle] if handle is not None
                       else Qt.CursorShape.SizeAllCursor)
        super().hoverMoveEvent(event)

    def hoverLeaveEvent(self, event) -> None:
        self.setCursor(Qt.CursorShape.ArrowCursor)
        super().hoverLeaveEvent(event)

    def mousePressEvent(self, event) -> None:
        if event.button() == Qt.MouseButton.LeftButton and self.isSelected():
            handle = self._handle_at(event.pos())
            if handle is not None:
                self._handle_selected = handle
                self._press_scene_pos = event.scenePos()
                self._press_rect = QRectF(self._rect)
                self._press_item_pos = QPointF(self.pos())
                event.accept()
                return
        super().mousePressEvent(event)

    def mouseMoveEvent(self, event) -> None:
        if self._handle_selected is not None:
            self._do_resize(event.scenePos())
            event.accept()
            return
        super().mouseMoveEvent(event)

    def mouseReleaseEvent(self, event) -> None:
        if self._handle_selected is not None:
            self._handle_selected = None
            self._press_scene_pos = None
            self._press_rect = None
            self._press_item_pos = None
            event.accept()
            return
        super().mouseReleaseEvent(event)

    def _do_resize(self, scene_pos: QPointF) -> None:
        """Größenänderung, immer quadratisch.

        Welche Achse führt, hängt vom Griff ab: Seitengriffe geben ihre
        eigene Richtung vor, Eckgriffe die größere der beiden Bewegungen."""
        if self._press_rect is None or self._press_scene_pos is None:
            return
        d = scene_pos - self._press_scene_pos
        r = self._press_rect
        p = QPointF(self._press_item_pos)
        h = self._handle_selected

        links  = h in (HANDLE_TL, HANDLE_L, HANDLE_BL)
        rechts = h in (HANDLE_TR, HANDLE_R, HANDLE_BR)
        oben   = h in (HANDLE_TL, HANDLE_T, HANDLE_TR)
        unten  = h in (HANDLE_BL, HANDLE_B, HANDLE_BR)

        if h in (HANDLE_L, HANDLE_R):
            delta = d.x() if rechts else -d.x()
        elif h in (HANDLE_T, HANDLE_B):
            delta = d.y() if unten else -d.y()
        else:
            dx = d.x() if rechts else -d.x()
            dy = d.y() if unten else -d.y()
            delta = dx if abs(dx) >= abs(dy) else dy

        kante = max(MIN_SIZE, r.width() + delta)
        # Verankerung: Griffe oben/links lassen die gegenüberliegende Kante
        # stehen, sonst wandert das Element beim Ziehen davon.
        if links:
            p.setX(p.x() + (r.width() - kante))
        if oben:
            p.setY(p.y() + (r.height() - kante))
        if h in (HANDLE_T, HANDLE_B):
            p.setX(p.x() + (r.width() - kante) / 2.0)
        if h in (HANDLE_L, HANDLE_R):
            p.setY(p.y() + (r.height() - kante) / 2.0)

        self.prepareGeometryChange()
        self._rect = QRectF(0, 0, kante, kante)
        self.setPos(p)
        self.update()
