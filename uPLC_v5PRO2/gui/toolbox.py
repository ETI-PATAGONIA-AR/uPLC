#==================================================================
# uPLC_v5PRO2/gui/toolbox.py - ETI Patagonia - prof.martintorres@educ.ar
#==================================================================

import os
from PyQt5.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel, QPushButton,
    QScrollArea, QGroupBox, QFrame,
)
from PyQt5.QtGui import QIcon, QFont, QPainter, QColor, QPen, QBrush, QPainterPath
from PyQt5.QtCore import Qt, QSize, pyqtSignal, QRect

from config.constants import (
    TOOLBOX_CATEGORIES, TOOL_LABELS, TOOL_ICONS, TOOLS_WITH_PNG,
    CONDITION_TOOLS, OUTPUT_TOOLS,
    NO, NC, NO_MSTR, NC_MSTR, NO_INT, NC_INT, COIL, COIL_NC, ADC, CMP_GT, CMP_LT, CMP_EQ,
    OR_JCT, AND_JCT, OR_A, OR_B, AND_A, AND_B,
    PWM, SET_VAR, CTR, CTU, CTD,
    TON, TOFF, DELAY, PAP,
    ADD, SUB, MUL, DIV, INC, DEC,
    PID, MAP, SERVO_PWM,
    MASTER,
    MB_SLAVE, MB_READ, MB_WRITE,
    DISPLAY_LCD_STD, DISPLAY_LCD_CUSTOM,
    SERIAL_TX, SERIAL_RX,
    DASHBOARD,
    RS485_ADDR, RS485_TX, RS485_RX,
    SIGNAL_LAMP,
    C_NO_BORDER, C_NC_BORDER, C_TON_BG, C_TON_BD,
    C_TOFF_BG, C_TOFF_BD, C_CTU_BG, C_CTU_BD,
    C_CTD_BG, C_CTD_BD, C_CTR_BG, C_CTR_BD,
    C_PWM_BG, C_PWM_BD, C_VAR_BG, C_VAR_BD,
    C_MB_BG, C_MB_BD, C_MATH_BG, C_MATH_BD,
    C_PID_BG, C_PID_BD, C_MAP_BG, C_MAP_BD,
    C_SERVO_BG, C_SERVO_BD, C_DISPLAY_BG, C_DISPLAY_BD,
    C_DELAY_BG, C_DELAY_BD, C_PAP_BG, C_PAP_BD, C_INT_BD, C_INT_BG,
    C_COIL_BG, C_COIL_BD,
    C_SERIAL_TX_BG, C_SERIAL_TX_BD,
    C_SERIAL_RX_BG, C_SERIAL_RX_BD,
    C_DASHBOARD_BG, C_DASHBOARD_BD,
    C_RS485_ADDR_BG, C_RS485_ADDR_BD,
    C_RS485_TX_BG, C_RS485_TX_BD,
    C_RS485_RX_BG, C_RS485_RX_BD,
    C_SIGNAL_BG, C_SIGNAL_BD,
    C_MASTER_BG, C_MASTER_BD,
)

ICONS_DIR = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "assets", "icons")
BTN_H = 44
BTN_ICON = QSize(32, 32)
PREVIEW_SIZE = 36


def _qc(rgb):
    return QColor(*rgb)


def _pen(rgb, w=2):
    return QPen(_qc(rgb), w)


class _ToolPreview(QFrame):
    """Widget que dibuja el preview del bloque en canvas."""
    def __init__(self, tool_id, parent=None):
        super().__init__(parent)
        self.tool_id = tool_id
        self.setFixedSize(PREVIEW_SIZE, PREVIEW_SIZE)
        self.setFrameStyle(QFrame.StyledPanel | QFrame.Raised)
        self.setLineWidth(1)

    def paintEvent(self, event):
        p = QPainter(self)
        p.setRenderHint(p.Antialiasing)
        self._draw_tool(p)

    def _draw_tool(self, p):
        w = self.width()
        h = self.height()
        mid_w = w // 2
        mid_h = h // 2

        tool = self.tool_id

        # Contactos (NO/NC) - geometría ladder
        if tool in (NO, NC, NO_MSTR, NC_MSTR):
            if tool in (NO_MSTR, NC_MSTR):
                color = C_MASTER_BD
            else:
                color = C_NO_BORDER if tool == NO else C_NC_BORDER
            p.setPen(_pen(color, 2))
            p.setBrush(Qt.NoBrush)
            left_x = mid_w - 6
            right_x = mid_w + 6
            top_y = mid_h - 8
            bot_y = mid_h + 8
            p.drawLine(4, mid_h, left_x, mid_h)
            p.drawLine(right_x, mid_h, w - 4, mid_h)
            p.setPen(_pen(color, 2))
            p.drawLine(left_x, top_y, left_x, bot_y)
            p.drawLine(right_x, top_y, right_x, bot_y)
            if tool == NO:
                pass
            elif tool in (NC, NC_MSTR):
                p.setPen(_pen(color, 2))
                p.drawLine(left_x - 3, bot_y + 1, right_x + 3, top_y - 1)

            if tool in (NO_MSTR, NC_MSTR):
                p.setFont(QFont("Arial", 6, QFont.Bold))
                p.setPen(_qc(color))
                p.drawText(QRect(4, h - 14, w - 8, 12), Qt.AlignCenter, "RM")

        # Bobinas (COIL/COIL_NC) - elipse como en canvas
        elif tool in (COIL, COIL_NC):
            r = 9
            p.setPen(_pen(C_COIL_BD, 2))
            p.setBrush(QBrush(_qc(C_COIL_BG)))
            p.drawEllipse(mid_w - r, mid_h - r, r * 2, r * 2)
            if tool == COIL_NC:
                p.setPen(_pen(C_COIL_BD, 2))
                p.drawLine(mid_w - 6, mid_h + 6, mid_w + 6, mid_h - 6)

        # Contactos con interrupcion (NO_INT/NC_INT)
        elif tool == NO_INT:
            p.setPen(_pen(C_INT_BD, 2))
            p.setBrush(QBrush(_qc(C_INT_BG)))
            rect = QRect(2, 2, w - 4, h - 4)
            p.drawRect(rect)
            p.drawLine(8, mid_h, mid_w - 4, mid_h)
            p.drawLine(mid_w + 4, mid_h, w - 8, mid_h)
            p.setPen(_pen(C_INT_BD, 2))
            p.drawLine(mid_w - 4, mid_h - 6, mid_w - 4, mid_h + 6)
            p.drawLine(mid_w + 4, mid_h - 6, mid_w + 4, mid_h + 6)
            p.setFont(QFont("Arial", 5))
            p.setPen(QColor(180, 0, 0))
            p.drawText(QRect(2, h - 10, w - 4, 10), Qt.AlignCenter, "INT!")

        elif tool == NC_INT:
            p.setPen(_pen(C_INT_BD, 2))
            p.setBrush(QBrush(_qc(C_INT_BG)))
            rect = QRect(2, 2, w - 4, h - 4)
            p.drawRect(rect)
            p.drawLine(8, mid_h, mid_w - 4, mid_h)
            p.drawLine(mid_w + 4, mid_h, w - 8, mid_h)
            p.setPen(_pen(C_INT_BD, 2))
            p.drawLine(mid_w - 4, mid_h - 6, mid_w - 4, mid_h + 6)
            p.drawLine(mid_w + 4, mid_h - 6, mid_w + 4, mid_h + 6)
            p.setPen(_pen(C_INT_BD, 2))
            p.drawLine(mid_w - 7, mid_h + 7, mid_w + 7, mid_h - 7)
            p.setFont(QFont("Arial", 5))
            p.setPen(QColor(180, 0, 0))
            p.drawText(QRect(2, h - 10, w - 4, 10), Qt.AlignCenter, "INT!")

        # Temporizadores
        elif tool == TON:
            p.setPen(_pen(C_TON_BD, 2))
            p.setBrush(QBrush(_qc(C_TON_BG)))
            rect = QRect(4, 6, w - 8, h - 12)
            p.drawRect(rect)
            p.setFont(QFont("Arial", 6, QFont.Bold))
            p.setPen(_qc(C_TON_BD))
            p.drawText(QRect(4, 8, w - 8, 10), Qt.AlignCenter, "TON")

        elif tool == TOFF:
            p.setPen(_pen(C_TOFF_BD, 2))
            p.setBrush(QBrush(_qc(C_TOFF_BG)))
            rect = QRect(4, 6, w - 8, h - 12)
            p.drawRect(rect)
            p.setFont(QFont("Arial", 6, QFont.Bold))
            p.setPen(_qc(C_TOFF_BD))
            p.drawText(QRect(4, 8, w - 8, 10), Qt.AlignCenter, "TOFF")

        elif tool == DELAY:
            p.setPen(_pen(C_DELAY_BD, 2))
            p.setBrush(QBrush(_qc(C_DELAY_BG)))
            rect = QRect(4, 6, w - 8, h - 12)
            p.drawRect(rect)
            p.setFont(QFont("Arial", 6, QFont.Bold))
            p.setPen(_qc(C_DELAY_BD))
            p.drawText(QRect(4, 8, w - 8, 10), Qt.AlignCenter, "DLY")

        elif tool == PAP:
            p.setPen(_pen(C_PAP_BD, 2))
            p.setBrush(QBrush(_qc(C_PAP_BG)))
            rect = QRect(4, 6, w - 8, h - 12)
            p.drawRect(rect)
            p.setFont(QFont("Arial", 6, QFont.Bold))
            p.setPen(_qc(C_PAP_BD))
            p.drawText(QRect(4, 8, w - 8, 10), Qt.AlignCenter, "PAP")

        elif tool == SERIAL_TX:
            p.setPen(_pen(C_SERIAL_TX_BD, 2))
            p.setBrush(QBrush(_qc(C_SERIAL_TX_BG)))
            rect = QRect(4, 6, w - 8, h - 12)
            p.drawRect(rect)
            p.setFont(QFont("Arial", 5, QFont.Bold))
            p.setPen(_qc(C_SERIAL_TX_BD))
            p.drawText(QRect(4, 6, w - 8, 10), Qt.AlignCenter, "SERIAL")
            p.setFont(QFont("Arial", 6, QFont.Bold))
            p.drawText(QRect(4, 16, w - 8, 10), Qt.AlignCenter, "TX")

        elif tool == SERIAL_RX:
            p.setPen(_pen(C_SERIAL_RX_BD, 2))
            p.setBrush(QBrush(_qc(C_SERIAL_RX_BG)))
            rect = QRect(4, 6, w - 8, h - 12)
            p.drawRect(rect)
            p.setFont(QFont("Arial", 5, QFont.Bold))
            p.setPen(_qc(C_SERIAL_RX_BD))
            p.drawText(QRect(4, 6, w - 8, 10), Qt.AlignCenter, "SERIAL")
            p.setFont(QFont("Arial", 6, QFont.Bold))
            p.drawText(QRect(4, 16, w - 8, 10), Qt.AlignCenter, "RX")

        elif tool == DASHBOARD:
            p.setPen(_pen(C_DASHBOARD_BD, 2))
            p.setBrush(QBrush(_qc(C_DASHBOARD_BG)))
            rect = QRect(4, 6, w - 8, h - 12)
            p.drawRect(rect)
            p.setFont(QFont("Arial", 5, QFont.Bold))
            p.setPen(_qc(C_DASHBOARD_BD))
            p.drawText(QRect(4, 6, w - 8, 10), Qt.AlignCenter, "SCADA")
            p.setFont(QFont("Arial", 6, QFont.Bold))
            p.drawText(QRect(4, 16, w - 8, 10), Qt.AlignCenter, "DASH")

        elif tool == MASTER:
            p.setPen(_pen(C_MASTER_BD, 2))
            p.setBrush(QBrush(_qc(C_MASTER_BG)))
            rect = QRect(4, 6, w - 8, h - 12)
            p.drawRect(rect)
            p.setFont(QFont("Arial", 5, QFont.Bold))
            p.setPen(_qc(C_MASTER_BD))
            p.drawText(QRect(4, 6, w - 8, 10), Qt.AlignCenter, "MASTER")
            p.setFont(QFont("Arial", 6, QFont.Bold))
            p.drawText(QRect(4, 16, w - 8, 10), Qt.AlignCenter, "RLY")

        elif tool == RS485_ADDR:
            p.setPen(_pen(C_RS485_ADDR_BD, 2))
            p.setBrush(QBrush(_qc(C_RS485_ADDR_BG)))
            rect = QRect(4, 6, w - 8, h - 12)
            p.drawRect(rect)
            p.setFont(QFont("Arial", 5, QFont.Bold))
            p.setPen(_qc(C_RS485_ADDR_BD))
            p.drawText(QRect(4, 6, w - 8, 10), Qt.AlignCenter, "DIR")
            p.setFont(QFont("Arial", 6, QFont.Bold))
            p.drawText(QRect(4, 16, w - 8, 10), Qt.AlignCenter, "RS485")

        elif tool == RS485_TX:
            p.setPen(_pen(C_RS485_TX_BD, 2))
            p.setBrush(QBrush(_qc(C_RS485_TX_BG)))
            rect = QRect(4, 6, w - 8, h - 12)
            p.drawRect(rect)
            p.setFont(QFont("Arial", 5, QFont.Bold))
            p.setPen(_qc(C_RS485_TX_BD))
            p.drawText(QRect(4, 6, w - 8, 10), Qt.AlignCenter, "RS485")
            p.setFont(QFont("Arial", 6, QFont.Bold))
            p.drawText(QRect(4, 16, w - 8, 10), Qt.AlignCenter, "TX")

        elif tool == RS485_RX:
            p.setPen(_pen(C_RS485_RX_BD, 2))
            p.setBrush(QBrush(_qc(C_RS485_RX_BG)))
            rect = QRect(4, 6, w - 8, h - 12)
            p.drawRect(rect)
            p.setFont(QFont("Arial", 5, QFont.Bold))
            p.setPen(_qc(C_RS485_RX_BD))
            p.drawText(QRect(4, 6, w - 8, 10), Qt.AlignCenter, "RS485")
            p.setFont(QFont("Arial", 6, QFont.Bold))
            p.drawText(QRect(4, 16, w - 8, 10), Qt.AlignCenter, "RX")

        elif tool == SIGNAL_LAMP:
            p.setPen(_pen(C_SIGNAL_BD, 2))
            p.setBrush(QBrush(_qc(C_SIGNAL_BG)))
            rect = QRect(4, 6, w - 8, h - 12)
            p.drawRect(rect)
            p.setFont(QFont("Arial", 5, QFont.Bold))
            p.setPen(_qc(C_SIGNAL_BD))
            p.drawText(QRect(4, 8, w - 8, 10), Qt.AlignCenter, "SEÑAL")

        # Contadores
        elif tool == CTU:
            p.setPen(_pen(C_CTU_BD, 2))
            p.setBrush(QBrush(_qc(C_CTU_BG)))
            rect = QRect(4, 6, w - 8, h - 12)
            p.drawRect(rect)
            p.setFont(QFont("Arial", 6, QFont.Bold))
            p.setPen(_qc(C_CTU_BD))
            p.drawText(QRect(4, 8, w - 8, 10), Qt.AlignCenter, "CTU")

        elif tool == CTD:
            p.setPen(_pen(C_CTD_BD, 2))
            p.setBrush(QBrush(_qc(C_CTD_BG)))
            rect = QRect(4, 6, w - 8, h - 12)
            p.drawRect(rect)
            p.setFont(QFont("Arial", 6, QFont.Bold))
            p.setPen(_qc(C_CTD_BD))
            p.drawText(QRect(4, 8, w - 8, 10), Qt.AlignCenter, "CTD")

        elif tool == CTR:
            p.setPen(_pen(C_CTR_BD, 2))
            p.setBrush(QBrush(_qc(C_CTR_BG)))
            rect = QRect(4, 6, w - 8, h - 12)
            p.drawRect(rect)
            p.setFont(QFont("Arial", 6, QFont.Bold))
            p.setPen(_qc(C_CTR_BD))
            p.drawText(QRect(4, 8, w - 8, 10), Qt.AlignCenter, "RST")

        # PWM
        elif tool == PWM:
            p.setPen(_pen(C_PWM_BD, 2))
            p.setBrush(QBrush(_qc(C_PWM_BG)))
            rect = QRect(4, 6, w - 8, h - 12)
            p.drawRect(rect)
            p.setFont(QFont("Arial", 6, QFont.Bold))
            p.setPen(_qc(C_PWM_BD))
            p.drawText(QRect(4, 8, w - 8, 10), Qt.AlignCenter, "PWM")

        # Variables / SET_VAR
        elif tool == SET_VAR:
            p.setPen(_pen(C_VAR_BD, 2))
            p.setBrush(QBrush(_qc(C_VAR_BG)))
            rect = QRect(4, 6, w - 8, h - 12)
            p.drawRect(rect)
            p.setFont(QFont("Arial", 6, QFont.Bold))
            p.setPen(_qc(C_VAR_BD))
            p.drawText(QRect(4, 8, w - 8, 10), Qt.AlignCenter, "=")

        # Modbus
        elif tool in (MB_SLAVE, MB_READ, MB_WRITE):
            p.setPen(_pen(C_MB_BD, 2))
            p.setBrush(QBrush(_qc(C_MB_BG)))
            rect = QRect(4, 6, w - 8, h - 12)
            p.drawRect(rect)
            p.setFont(QFont("Arial", 5, QFont.Bold))
            p.setPen(_qc(C_MB_BD))
            p.drawText(QRect(4, 8, w - 8, 10), Qt.AlignCenter, "MB")

        # Matemáticas
        elif tool in (ADD, SUB, MUL, DIV):
            ops = {ADD: "+", SUB: "-", MUL: "*", DIV: "/"}
            p.setPen(_pen(C_MATH_BD, 2))
            p.setBrush(QBrush(_qc(C_MATH_BG)))
            rect = QRect(4, 6, w - 8, h - 12)
            p.drawRect(rect)
            p.setFont(QFont("Arial", 8, QFont.Bold))
            p.setPen(_qc(C_MATH_BD))
            p.drawText(rect, Qt.AlignCenter, ops.get(tool, "?"))

        elif tool in (INC, DEC):
            p.setPen(_pen(C_MATH_BD, 2))
            p.setBrush(QBrush(_qc(C_MATH_BG)))
            rect = QRect(4, 6, w - 8, h - 12)
            p.drawRect(rect)
            p.setFont(QFont("Arial", 6, QFont.Bold))
            p.setPen(_qc(C_MATH_BD))
            p.drawText(QRect(4, 8, w - 8, 10), Qt.AlignCenter, "++" if tool == INC else "--")

        # PID
        elif tool == PID:
            p.setPen(_pen(C_PID_BD, 2))
            p.setBrush(QBrush(_qc(C_PID_BG)))
            rect = QRect(4, 6, w - 8, h - 12)
            p.drawRect(rect)
            p.setFont(QFont("Arial", 6, QFont.Bold))
            p.setPen(_qc(C_PID_BD))
            p.drawText(QRect(4, 8, w - 8, 10), Qt.AlignCenter, "PID")

        # MAP
        elif tool == MAP:
            p.setPen(_pen(C_MAP_BD, 2))
            p.setBrush(QBrush(_qc(C_MAP_BG)))
            rect = QRect(4, 6, w - 8, h - 12)
            p.drawRect(rect)
            p.setFont(QFont("Arial", 5, QFont.Bold))
            p.setPen(_qc(C_MAP_BD))
            p.drawText(QRect(4, 8, w - 8, 10), Qt.AlignCenter, "MAP")

        # Servo
        elif tool == SERVO_PWM:
            p.setPen(_pen(C_SERVO_BD, 2))
            p.setBrush(QBrush(_qc(C_SERVO_BG)))
            rect = QRect(4, 6, w - 8, h - 12)
            p.drawRect(rect)
            p.setFont(QFont("Arial", 5, QFont.Bold))
            p.setPen(_qc(C_SERVO_BD))
            p.drawText(QRect(4, 8, w - 8, 10), Qt.AlignCenter, "SRV")

        # LCD
        elif tool in (DISPLAY_LCD_STD, DISPLAY_LCD_CUSTOM):
            p.setPen(_pen(C_DISPLAY_BD, 2))
            p.setBrush(QBrush(_qc(C_DISPLAY_BG)))
            rect = QRect(4, 6, w - 8, h - 12)
            p.drawRect(rect)
            p.setFont(QFont("Arial", 5, QFont.Bold))
            p.setPen(_qc(C_DISPLAY_BD))
            p.drawText(QRect(4, 8, w - 8, 10), Qt.AlignCenter, "LCD")

        # Comparadores / ADC
        elif tool == ADC:
            p.setPen(_pen((0, 120, 0), 2))
            p.setBrush(QBrush(_qc((200, 255, 200))))
            rect = QRect(4, 6, w - 8, h - 12)
            p.drawRect(rect)
            p.setFont(QFont("Arial", 6))
            p.setPen(_qc((0, 100, 0)))
            p.drawText(rect, Qt.AlignCenter, "ADC")

        elif tool in (CMP_GT, CMP_LT, CMP_EQ):
            ops = {CMP_GT: ">", CMP_LT: "<", CMP_EQ: "="}
            p.setPen(_pen((160, 80, 0), 2))
            p.setBrush(QBrush(_qc((255, 240, 200))))
            rect = QRect(4, 6, w - 8, h - 12)
            p.drawRect(rect)
            p.setFont(QFont("Arial", 8, QFont.Bold))
            p.setPen(_qc((160, 80, 0)))
            p.drawText(rect, Qt.AlignCenter, ops.get(tool, "?"))

        # Junction (OR/AND)
        elif tool in (OR_JCT, AND_JCT, OR_A, OR_B, AND_A, AND_B):
            p.setPen(_pen((80, 80, 80), 2))
            p.setBrush(QBrush(_qc((220, 220, 220))))
            rect = QRect(4, 6, w - 8, h - 12)
            p.drawRect(rect)
            p.setFont(QFont("Arial", 6, QFont.Bold))
            p.setPen(_qc((80, 80, 80)))
            p.drawText(rect, Qt.AlignCenter, "OR" if "OR" in tool else "AND")


class Toolbox(QWidget):
    """
    Panel lateral izquierdo con las herramientas Ladder organizadas por categoría.
    Emite la señal tool_selected(str) cuando el usuario selecciona una herramienta.
    """
    tool_selected = pyqtSignal(str)

    def __init__(self, parent=None):
        super().__init__(parent)
        self.setFixedWidth(200)
        self._active_tool = None
        self._buttons = {}

        root_layout = QVBoxLayout(self)
        root_layout.setContentsMargins(0, 0, 0, 0)
        root_layout.setSpacing(0)

        # ── Título ─────────────────────────────────────────────────
        title = QLabel("  Funciones")
        title.setFixedHeight(32)
        title.setStyleSheet(
            "background:#1a3a6b; color:white; font-weight:bold; font-size:13px;"
        )
        root_layout.addWidget(title)

        # ── Scroll con categorías ──────────────────────────────────
        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setFrameShape(QScrollArea.NoFrame)

        content = QWidget()
        content_layout = QVBoxLayout(content)
        content_layout.setContentsMargins(4, 4, 4, 4)
        content_layout.setSpacing(4)

        for cat_name, tools in TOOLBOX_CATEGORIES:
            grp = QGroupBox(cat_name)
            grp.setStyleSheet("QGroupBox { font-weight: bold; }")
            grp_layout = QVBoxLayout(grp)
            grp_layout.setContentsMargins(4, 8, 4, 4)
            grp_layout.setSpacing(2)

            for tool_id in tools:
                # Layout horizontal: preview/PNG a la izquierda, texto a la derecha
                row_layout = QVBoxLayout()
                row_layout.setContentsMargins(0, 0, 0, 0)
                row_layout.setSpacing(0)

                # Contenedor horizontal para icono + texto
                h_layout = QHBoxLayout()
                h_layout.setContentsMargins(0, 0, 0, 0)
                h_layout.setSpacing(4)

                # Preview canvas para todos los bloques
                preview = _ToolPreview(tool_id)
                h_layout.addWidget(preview)

                # Botón de texto
                btn = QPushButton(TOOL_LABELS.get(tool_id, tool_id))
                btn.setFixedHeight(28)
                btn.setCheckable(True)
                btn.setFont(QFont("Arial", 9))

                #color de borde según tipo
                if tool_id in CONDITION_TOOLS:
                    border_color = "#1e5799"
                else:
                    border_color = "#7a1a1a"

                btn.setStyleSheet(
                    f"QPushButton {{ text-align:left; padding-left:4px; "
                    f"border-left: 3px solid {border_color}; border-radius:2px; }}"
                    f"QPushButton:checked {{ background:#dce8ff; border-left:3px solid #2962ff; }}"
                )

                h_layout.addWidget(btn, 1)

                row_layout.addLayout(h_layout)
                row_layout.addSpacing(2)

                btn.clicked.connect(lambda checked, t=tool_id, b=btn: self._on_tool_click(t, b))
                grp_layout.addLayout(row_layout)
                self._buttons[tool_id] = btn

            content_layout.addWidget(grp)

        content_layout.addStretch()
        scroll.setWidget(content)
        root_layout.addWidget(scroll)

        # ── Botón cursor / limpiar selección ──────────────────────
        self._cursor_btn = QPushButton("✖  Cancelar herramienta")
        self._cursor_btn.setFixedHeight(34)
        self._cursor_btn.setStyleSheet(
            "background:#e0e0e0; font-weight:bold; border-top:1px solid #bbb;"
        )
        self._cursor_btn.clicked.connect(self._clear_tool)
        root_layout.addWidget(self._cursor_btn)

        # ── Etiqueta de herramienta activa ──────────────────────────
        self._active_label = QLabel("  Sin herramienta")
        self._active_label.setFixedHeight(24)
        self._active_label.setStyleSheet(
            "background:#f0f4ff; color:#555; font-style:italic; font-size:11px;"
        )
        root_layout.addWidget(self._active_label)

    # ─── Slots ─────────────────────────────────────────────────────
    def _on_tool_click(self, tool_id: str, btn: QPushButton):
        # desmarcar todos
        for b in self._buttons.values():
            b.setChecked(False)
        if self._active_tool == tool_id:
            # segundo click = deseleccionar
            self._active_tool = None
            self._active_label.setText("  Sin herramienta")
            self.tool_selected.emit("")
        else:
            self._active_tool = tool_id
            btn.setChecked(True)
            self._active_label.setText(f"  ► {TOOL_LABELS.get(tool_id, tool_id)}")
            self.tool_selected.emit(tool_id)

    def _clear_tool(self):
        for b in self._buttons.values():
            b.setChecked(False)
        self._active_tool = None
        self._active_label.setText("  Sin herramienta")
        self.tool_selected.emit("")

    def current_tool(self) -> str:
        return self._active_tool or ""