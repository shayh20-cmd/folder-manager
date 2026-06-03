import os
import sys

from PyQt6.QtGui import QIcon, QPixmap, QPainter, QColor, QPainterPath, QPen
from PyQt6.QtCore import Qt, QRectF, QPointF

try:
    from PyQt6.QtSvg import QSvgRenderer
    _SVG_OK = True
except ImportError:
    _SVG_OK = False

BRAND = '#4B7BEC'
DARK  = '#37352f'

# Graphic-only SVG — M badge + tree, viewBox cropped to just the graphic area
_LOGO_GRAPHIC_SVG = b"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="215 89 80 112">
  <rect x="220" y="94" width="72" height="72" rx="12" fill="#1A202C"/>
  <rect x="220" y="94" width="26" height="8" rx="4" fill="#2D3748"/>
  <text x="256" y="144" font-size="40" font-weight="500" text-anchor="middle"
        fill="#FFFFFF" font-family="system-ui,-apple-system,sans-serif">M</text>
  <line x1="256" y1="166" x2="256" y2="176" stroke="#1A202C" stroke-width="1.2" stroke-linecap="round"/>
  <line x1="232" y1="176" x2="280" y2="176" stroke="#1A202C" stroke-width="1.2" stroke-linecap="round"/>
  <line x1="232" y1="176" x2="232" y2="183" stroke="#1A202C" stroke-width="1.2" stroke-linecap="round"/>
  <line x1="256" y1="176" x2="256" y2="183" stroke="#1A202C" stroke-width="1.2" stroke-linecap="round"/>
  <line x1="280" y1="176" x2="280" y2="183" stroke="#1A202C" stroke-width="1.2" stroke-linecap="round"/>
  <rect x="222" y="183" width="20" height="12" rx="2" fill="none" stroke="#1A202C" stroke-width="1.1"/>
  <rect x="222" y="183" width="7"  height="3"  rx="1" fill="none" stroke="#1A202C" stroke-width="1.1"/>
  <rect x="246" y="183" width="20" height="12" rx="2" fill="none" stroke="#1A202C" stroke-width="1.1"/>
  <rect x="246" y="183" width="7"  height="3"  rx="1" fill="none" stroke="#1A202C" stroke-width="1.1"/>
  <rect x="270" y="183" width="20" height="12" rx="2" fill="none" stroke="#1A202C" stroke-width="1.1"/>
  <rect x="270" y="183" width="7"  height="3"  rx="1" fill="none" stroke="#1A202C" stroke-width="1.1"/>
</svg>"""


# ── Resource path ──────────────────────────────────────────────

def _res(filename: str) -> str:
    if hasattr(sys, '_MEIPASS'):
        return os.path.join(sys._MEIPASS, 'assets', filename)
    root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    return os.path.join(root, 'assets', filename)


# ── App window icon ────────────────────────────────────────────

def make_app_icon() -> QIcon:
    path = _res('logo.ico')
    if os.path.exists(path):
        return QIcon(path)
    icon = QIcon()
    for size in (16, 32, 48, 64, 128, 256):
        icon.addPixmap(_draw_folder(size))
    return icon


# ── Full logo for sidebar ──────────────────────────────────────

def load_logo_sidebar_pixmap(width: int) -> QPixmap:
    """Render the full SVG logo (M + text) scaled to the given pixel width."""
    path = _res('logo.svg')
    if _SVG_OK and os.path.exists(path):
        height = int(width * 114 / 272)
        renderer = QSvgRenderer(path)
        pix = QPixmap(width, height)
        pix.fill(Qt.GlobalColor.transparent)
        p = QPainter(pix)
        p.setRenderHint(QPainter.RenderHint.Antialiasing)
        renderer.render(p)
        p.end()
        return pix
    return _draw_folder(40)


# ── Graphic-only logo (halftone) for welcome screen ───────────

def load_logo_graphic_muted(height: int, opacity: float = 0.12) -> QPixmap:
    """Render M-badge + folder-tree only, large and muted (watermark effect)."""
    if _SVG_OK:
        renderer = QSvgRenderer(_LOGO_GRAPHIC_SVG)
        width = int(height * 80 / 112)   # viewBox ratio 80:112
        pix = QPixmap(width, height)
        pix.fill(Qt.GlobalColor.transparent)
        p = QPainter(pix)
        p.setRenderHint(QPainter.RenderHint.Antialiasing)
        p.setOpacity(opacity)
        renderer.render(p)
        p.end()
        return pix
    return _draw_folder(height)


# ── Small sidebar mark (fallback) ─────────────────────────────

def make_logo_pixmap(size: int = 22) -> QPixmap:
    return _draw_folder(size)


# ── Action card icons ──────────────────────────────────────────

def draw_action_icon(kind: str, size: int = 22) -> QPixmap:
    pix = QPixmap(size, size)
    pix.fill(Qt.GlobalColor.transparent)
    p = QPainter(pix)
    p.setRenderHint(QPainter.RenderHint.Antialiasing)
    lw = max(1.5, size / 13.0)
    pen = QPen(QColor(DARK), lw)
    pen.setCapStyle(Qt.PenCapStyle.RoundCap)
    pen.setJoinStyle(Qt.PenJoinStyle.RoundJoin)
    p.setPen(pen)
    p.setBrush(Qt.BrushStyle.NoBrush)
    if kind == 'receive':
        _icon_receive(p, size)
    elif kind == 'publish':
        _icon_publish(p, size)
    else:
        _icon_template(p, size)
    p.end()
    return pix


def _icon_receive(p: QPainter, s: float):
    cx = s * 0.5
    p.drawLine(QPointF(cx, s * 0.08), QPointF(cx, s * 0.52))
    aw = s * 0.22
    p.drawLine(QPointF(cx - aw, s * 0.36), QPointF(cx, s * 0.52))
    p.drawLine(QPointF(cx + aw, s * 0.36), QPointF(cx, s * 0.52))
    ty = s * 0.64
    p.drawLine(QPointF(s*0.12, ty),        QPointF(s*0.12, s*0.88))
    p.drawLine(QPointF(s*0.12, s*0.88),    QPointF(s*0.88, s*0.88))
    p.drawLine(QPointF(s*0.88, s*0.88),    QPointF(s*0.88, ty))


def _icon_publish(p: QPainter, s: float):
    cx = s * 0.5
    p.drawLine(QPointF(cx, s * 0.52), QPointF(cx, s * 0.08))
    aw = s * 0.22
    p.drawLine(QPointF(cx - aw, s * 0.24), QPointF(cx, s * 0.08))
    p.drawLine(QPointF(cx + aw, s * 0.24), QPointF(cx, s * 0.08))
    ty = s * 0.64
    p.drawLine(QPointF(s*0.12, ty),        QPointF(s*0.12, s*0.88))
    p.drawLine(QPointF(s*0.12, s*0.88),    QPointF(s*0.88, s*0.88))
    p.drawLine(QPointF(s*0.88, s*0.88),    QPointF(s*0.88, ty))


def _icon_template(p: QPainter, s: float):
    ns = s * 0.18
    cx, lx, rx = s*0.50, s*0.20, s*0.80
    ry = s * 0.07
    p.drawRoundedRect(QRectF(cx-ns/2, ry, ns, ns), ns*0.25, ns*0.25)
    stem = s * 0.46
    p.drawLine(QPointF(cx, ry+ns), QPointF(cx, stem))
    p.drawLine(QPointF(lx, stem), QPointF(rx, stem))
    cy2 = stem + s * 0.13
    p.drawLine(QPointF(lx, stem), QPointF(lx, cy2))
    p.drawRoundedRect(QRectF(lx-ns/2, cy2, ns, ns), ns*0.25, ns*0.25)
    p.drawLine(QPointF(rx, stem), QPointF(rx, cy2))
    p.drawRoundedRect(QRectF(rx-ns/2, cy2, ns, ns), ns*0.25, ns*0.25)


# ── Programmatic folder icon ───────────────────────────────────

def _draw_folder(size: int) -> QPixmap:
    pix = QPixmap(size, size)
    pix.fill(Qt.GlobalColor.transparent)
    painter = QPainter(pix)
    painter.setRenderHint(QPainter.RenderHint.Antialiasing)
    pad = size / 10.0
    body_y = size * 0.28
    tab_w, tab_h, r = size*0.42, size*0.15, size*0.10
    path = QPainterPath()
    path.addRoundedRect(QRectF(pad, body_y-tab_h, tab_w, tab_h+size*0.04), r*0.5, r*0.5)
    path.addRoundedRect(QRectF(pad, body_y, size-2*pad, size-body_y-pad), r, r)
    painter.fillPath(path, QColor(DARK))
    painter.fillRect(QRectF(pad, size*0.55, size-2*pad, max(1.0, size*0.055)), QColor(BRAND))
    painter.end()
    return pix
