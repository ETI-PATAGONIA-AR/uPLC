#==================================================================
# uPLC_v5PRO2/gui/dashboard.py - ETI Patagonia - prof.martintorres@educ.ar
#==================================================================

import threading
import time
from typing import Optional, List

from PyQt5.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel,
    QPushButton, QComboBox, QFrame, QSlider, QMenu,
    QProgressBar, QMessageBox, QInputDialog,
)
from PyQt5.QtCore import Qt, QPoint, QMimeData, pyqtSignal, QMetaObject
from PyQt5.QtGui import QDrag, QPixmap


try:
    import serial as pyserial
except ImportError:
    pyserial = None


BG_COLOR = "#1e1e1e"
PANEL_COLOR = "#252525"
TEXT_COLOR = "#e0e0e0"
ACCENT_COLOR = "#3498db"
LED_ON = "#00ff00"
LED_OFF = "#333333"
LCD_BG = "#1a3a1a"
LCD_FG = "#33ff33"


class DashboardWidget(QFrame):
    toggled = pyqtSignal(str, int)
    value_changed = pyqtSignal(str, int)
    state_update = pyqtSignal(int)

    def __init__(self, widget_type: str, parent=None):
        super().__init__(parent)
        self.widget_type = widget_type
        self._deleted = False
        self._panel_ref = None
        self._lcd_lines = ["", "", "", ""]
        
        if widget_type == "INPUT":
            self.port_id = "I1"
        elif widget_type == "OUTPUT":
            self.port_id = "Q1"
        elif widget_type == "ADC":
            self.port_id = "A0"
        elif widget_type == "PWM":
            self.port_id = "Q1"
        else:
            self.port_id = ""
        self._last_port = self.port_id
            
        self.custom_name = self.port_id if self.port_id else "TEXTO"
        self.msg_text = "TEXTO"
        self.msg_size = 14
        self.msg_color = "#3498db"
        self._value = 0
        self._drag_pos = QPoint()
        self._is_dragging = False
        
        self.setMouseTracking(True)
        self.setCursor(Qt.PointingHandCursor)
        self.setContextMenuPolicy(Qt.CustomContextMenu)
        self.customContextMenuRequested.connect(self._show_menu)
        self._build_ui()

    def _build_ui(self):
        if self.widget_type == "TEXT":
            self.setFixedSize(200, 40)
            self.setStyleSheet("QFrame { background-color: transparent; border: none; }")
            layout = QVBoxLayout(self)
            layout.setContentsMargins(0, 0, 0, 0)
            self._txt = QLabel(self.msg_text)
            self._txt.setStyleSheet(f"color: {self.msg_color}; font-weight: bold; font-size: {self.msg_size}px; background: transparent; border: none;")
            self._txt.setAlignment(Qt.AlignCenter)
            self._txt.setWordWrap(True)
            layout.addWidget(self._txt)
        elif self.widget_type == "LCD":
            self.setFixedSize(210, 90)
            self.setStyleSheet(f"QFrame {{ background-color: {LCD_BG}; border: 2px solid #0a5a0a; border-radius: 4px; }}")
            layout = QVBoxLayout(self)
            layout.setContentsMargins(4, 4, 4, 4)
            layout.setSpacing(1)
            self._lcd_labels = []
            for i in range(4):
                lbl = QLabel(self._lcd_lines[i] if self._lcd_lines[i] else " ")
                lbl.setStyleSheet(f"color: {LCD_FG}; font-size: 11px; font-family: 'Courier New', monospace; background: transparent; border: none;")
                lbl.setAlignment(Qt.AlignLeft)
                layout.addWidget(lbl)
                self._lcd_labels.append(lbl)
        else:
            self.setFixedSize(110, 65)
            self.setStyleSheet(f"""
                QFrame {{ background-color: {PANEL_COLOR}; border: 2px solid #444; border-radius: 4px; }}
                QFrame:hover {{ border: 2px solid {ACCENT_COLOR}; }}
            """)
            layout = QVBoxLayout(self)
            layout.setContentsMargins(3, 3, 3, 3)
            layout.setSpacing(0)

            self._name_label = QLabel(self.custom_name)
            self._name_label.setStyleSheet("color: #fff; font-weight: bold; font-size: 10px;")
            self._name_label.setAlignment(Qt.AlignCenter)
            layout.addWidget(self._name_label)

            port_text = f"[{self.port_id}]" if self.widget_type != "TEXT" else ""
            self._port_label = QLabel(port_text)
            self._port_label.setStyleSheet("color: #666; font-size: 7px;")
            self._port_label.setAlignment(Qt.AlignCenter)
            layout.addWidget(self._port_label)

            self._led = QFrame()
            self._led.setFixedSize(12, 12)
            self._led.setStyleSheet(f"QFrame {{ background-color: {LED_OFF}; border: 2px solid #555; border-radius: 6px; }}")
            layout.addWidget(self._led, alignment=Qt.AlignCenter)

            if self.widget_type == "OUTPUT":
                self._btn = QPushButton("⏻")
                self._btn.setFixedHeight(14)
                self._btn.setStyleSheet("""
                    QPushButton { background-color: #27ae60; color: #fff; border: none; border-radius: 2px; font-size: 8px; }
                    QPushButton:hover { background-color: #1e8449; }
                """)
                self._btn.clicked.connect(self._toggle)
                layout.addWidget(self._btn)
            elif self.widget_type == "PWM":
                self._slider = QSlider(Qt.Horizontal)
                self._slider.setMaximum(255)
                self._slider.valueChanged.connect(self._on_slider_pwm)
                layout.addWidget(self._slider)
                self._lbl = QLabel("0%")
                self._lbl.setStyleSheet("color: #3498db; font-size: 8px;")
                self._lbl.setAlignment(Qt.AlignCenter)
                layout.addWidget(self._lbl)
            elif self.widget_type == "ADC":
                self._bar = QProgressBar()
                self._bar.setMaximum(100)
                self._bar.setStyleSheet("QProgressBar { border: none; background: #222; height: 8px; } QProgressBar::chunk { background: #3498db; }")
                layout.addWidget(self._bar)
                self._lbl = QLabel("0%")
                self._lbl.setStyleSheet("color: #3498db; font-size: 8px;")
                self._lbl.setAlignment(Qt.AlignCenter)
                layout.addWidget(self._lbl)

    def mousePressEvent(self, event):
        if event.button() == Qt.LeftButton:
            self._drag_pos = event.pos()
            self._is_dragging = False
        super().mousePressEvent(event)

    def mouseMoveEvent(self, event):
        if event.buttons() & Qt.LeftButton:
            if not self._is_dragging and (event.pos() - self._drag_pos).manhattanLength() > 5:
                self._is_dragging = True
                self._do_drag()
        super().mouseMoveEvent(event)

    def mouseReleaseEvent(self, event):
        if not self._is_dragging:
            if event.button() == Qt.LeftButton:
                if self.widget_type != "OUTPUT":
                    self._toggle()
            elif event.button() == Qt.RightButton:
                self._show_menu(QPoint(self.width()//2, self.height()//2))
        self._is_dragging = False
        super().mouseReleaseEvent(event)

    def _do_drag(self):
        drag = QDrag(self)
        mime = QMimeData()
        mime.setText(f"MOVE:{id(self)}")
        drag.setMimeData(mime)
        pix = QPixmap(self.size())
        self.render(pix)
        drag.setPixmap(pix)
        drag.setHotSpot(self.rect().center())
        drag.exec_(Qt.MoveAction)

    def _show_menu(self, pos):
        menu = QMenu(self)
        menu.setStyleSheet(f"QMenu {{ background-color: {PANEL_COLOR}; color: {TEXT_COLOR}; }}")
        
        if self.widget_type == "INPUT":
            menu.addAction("--- Físicas ---")
            for p in [f"I{i}" for i in range(1, 7)]:
                menu.addAction(p).triggered.connect(lambda checked, x=p: self._set_port(x))
            menu.addAction("--- Virtuales (desde ladder) ---")
            for p in [f"VI{i}" for i in range(1, 7)]:
                menu.addAction(p).triggered.connect(lambda checked, x=p: self._set_port(x))
        elif self.widget_type == "OUTPUT":
            for p in [f"Q{i}" for i in range(1, 8)]:
                menu.addAction(p).triggered.connect(lambda checked, x=p: self._set_port(x))
        elif self.widget_type == "ADC":
            for p in ["A0", "A1"]:
                menu.addAction(p).triggered.connect(lambda checked, x=p: self._set_port(x))
        elif self.widget_type == "PWM":
            for p in ["Q1", "Q3", "Q4", "Q7"]:
                menu.addAction(p).triggered.connect(lambda checked, x=p: self._set_port(x))
        
        if self.widget_type != "TEXT":
            menu.addSeparator()
            menu.addAction("Editar nombre...").triggered.connect(self._edit_name)
        
        if self.widget_type == "TEXT":
            menu.addAction("Texto grande (24px)").triggered.connect(lambda: self._set_size(24))
            menu.addAction("Texto mediano (18px)").triggered.connect(lambda: self._set_size(18))
            menu.addAction("Texto chico (14px)").triggered.connect(lambda: self._set_size(14))
            menu.addSeparator()
            menu.addAction("Color azul").triggered.connect(lambda: self._set_color("#3498db"))
            menu.addAction("Color verde").triggered.connect(lambda: self._set_color("#27ae60"))
            menu.addAction("Color rojo").triggered.connect(lambda: self._set_color("#e74c3c"))
            menu.addAction("Color amarillo").triggered.connect(lambda: self._set_color("#f39c12"))
            menu.addAction("Color blanco").triggered.connect(lambda: self._set_color("#ffffff"))
            menu.addSeparator()
            menu.addAction("Cambiar texto...").triggered.connect(self._edit_msg)
        
        menu.addSeparator()
        menu.addAction("Eliminar").triggered.connect(self._delete)
        
        menu.exec_(self.mapToGlobal(pos))

    def _set_port(self, p):
        self._last_port = self.port_id
        self.port_id = p
        if self.custom_name == self._last_port or self.custom_name == self.port_id or not self.custom_name:
            self.custom_name = p
        self._update_labels()

    def _set_size(self, s):
        self.msg_size = s
        self._update_text()

    def _set_color(self, c):
        self.msg_color = c
        self._update_text()

    def _edit_name(self):
        text, ok = QInputDialog.getText(self, "Nombre", "Nombre del componente:", text=self.custom_name)
        if ok and text:
            self.custom_name = text
            self._update_labels()

    def _update_labels(self):
        if hasattr(self, '_name_label'):
            self._name_label.setText(self.custom_name)
        if hasattr(self, '_port_label'):
            self._port_label.setText(f"[{self.port_id}]")

    def _edit_msg(self):
        text, ok = QInputDialog.getText(self, "Mensaje", "Texto a mostrar:", text=self.msg_text)
        if ok and text:
            self.msg_text = text
            self._update_text()

    def _rebuild(self):
        old_layout = self.layout()
        if old_layout:
            old_layout.setParent(None)
            old_layout.deleteLater()
        for w in self.children():
            w.setParent(None)
            w.deleteLater()
        self._build_ui()

    def _update_text(self):
        if self.widget_type == "TEXT" and hasattr(self, '_txt'):
            self._txt.setText(self.msg_text)
            self._txt.setStyleSheet(f"color: {self.msg_color}; font-weight: bold; font-size: {self.msg_size}px; background: transparent; border: none;")

    def _toggle(self):
        if not hasattr(self, '_led'):
            return  # TEXT widgets don't have _led
        self._value = 1 - self._value
        color = LED_ON if self._value else LED_OFF
        self._led.setStyleSheet(f"QFrame {{ background-color: {color}; border: 2px solid #555; border-radius: 6px; }}")
        self.toggled.emit(self.port_id, self._value)

    def _on_pwm(self, v):
        self._value = v
        pct = int((v / 255.0) * 100)
        if hasattr(self, '_lbl'):
            self._lbl.setText(f"{pct}%")
        self.value_changed.emit(self.port_id, v)

    def _on_slider_pwm(self, v):
        self._value = v
        pct = int((v / 255.0) * 100)
        if hasattr(self, '_lbl'):
            self._lbl.setText(f"{pct}%")
        self.value_changed.emit(self.port_id, v)

    def set_state(self, v):
        self._value = v
        self.state_update.emit(v)

    def set_lcd_lines(self, lines):
        self._lcd_lines = lines[:4] if lines else ["", "", "", ""]
        self._update_lcd()

    def _on_state_update(self, v):
        if self.widget_type in ("INPUT", "OUTPUT"):
            color = LED_ON if v else LED_OFF
            self._led.setStyleSheet(f"QFrame {{ background-color: {color}; border: 2px solid #555; border-radius: 6px; }}")
        elif self.widget_type == "ADC":
            if hasattr(self, '_bar'):
                self._bar.setValue(v)
            if hasattr(self, '_lbl'):
                self._lbl.setText(f"{v}%")
        elif self.widget_type == "PWM":
            if hasattr(self, '_slider'):
                self._slider.setValue(v)
            pct = int((v / 255.0) * 100)
            if hasattr(self, '_lbl'):
                self._lbl.setText(f"{pct}%")
        elif self.widget_type == "LCD":
            self._update_lcd()

    def _update_lcd(self):
        if self.widget_type == "LCD" and hasattr(self, '_lcd_labels'):
            for i, lbl in enumerate(self._lcd_labels):
                text = self._lcd_lines[i] if i < len(self._lcd_lines) and self._lcd_lines[i] else " "
                lbl.setText(text)

    def _delete(self):
        self._deleted = True
        if self._panel_ref:
            self._panel_ref._remove_widget(self)
        self.setParent(None)
        self.deleteLater()

    def to_dict(self):
        return {
            "type": self.widget_type,
            "port": self.port_id,
            "name": self.custom_name,
            "msg": self.msg_text,
            "size": self.msg_size,
            "color": self.msg_color,
            "value": self._value,
            "x": self.x(),
            "y": self.y(),
            "lcd_lines": self._lcd_lines,
        }

    @classmethod
    def from_dict(cls, d):
        w_type = d.get("type", "INPUT")
        w = cls(w_type)
        w.port_id = d.get("port", "")
        w.custom_name = d.get("name", w.port_id)
        w.msg_text = d.get("msg", "TEXTO")
        w.msg_size = d.get("size", 14)
        w.msg_color = d.get("color", "#3498db")
        w._value = d.get("value", 0)
        w._lcd_lines = d.get("lcd_lines", ["", "", "", ""])
        w._last_port = w.port_id
        w._update_labels()
        if w.widget_type == "TEXT":
            w._update_text()
        if w.widget_type == "LCD":
            w._update_lcd()
        w.set_state(w._value)
        return w


class SerialReader:
    def __init__(self):
        self._ser = None
        self._running = False
        self._thread = None
        self.data_ready = None

    def connect(self, port, baudrate=9600):
        if pyserial:
            try:
                self._ser = pyserial.Serial(port, baudrate, timeout=0.1)
                self._running = True
                self._thread = threading.Thread(target=self._read_loop, daemon=True)
                self._thread.start()
                return True
            except:
                pass
        return False

    def disconnect(self):
        self._running = False
        if self._ser:
            self._ser.close()
        self._ser = None

    def is_connected(self):
        return self._ser and self._ser.is_open

    def send(self, cmd):
        if self._ser and self._ser.is_open:
            try:
                self._ser.write((cmd + "\n").encode())
            except:
                pass

    def _read_loop(self):
        buf = ""
        while self._running:
            try:
                if self._ser and self._ser.is_open and self._ser.in_waiting:
                    data = self._ser.read(30).decode('utf-8', errors='ignore')
                    buf += data
                    while '\n' in buf:
                        pos = buf.find('\n')
                        line = buf[:pos]
                        buf = buf[pos+1:]
                        if line.strip():
                            self._parse(line.strip())
                time.sleep(0.01)
            except Exception:
                time.sleep(0.1)

    def _parse(self, line):
        if not self.data_ready:
            return
        d = {"IN": {}, "OUT": {}, "ANA": {}, "PWM": {}, "LCD": {}}
        try:
            for sec in line.split('|'):
                if sec.startswith('IN:'):
                    for p in sec[3:].split(','):
                        if '=' in p:
                            try:
                                k,v = p.split('=')
                                d['IN'][k] = int(v)
                            except:
                                pass
                elif sec.startswith('OUT:'):
                    for p in sec[4:].split(','):
                        if '=' in p:
                            try:
                                k,v = p.split('=')
                                d['OUT'][k] = int(v)
                            except:
                                pass
                elif sec.startswith('ANA:'):
                    for p in sec[4:].split(','):
                        if '=' in p:
                            try:
                                k,v = p.split('=')
                                d['ANA'][k] = int(v)
                            except:
                                pass
                elif sec.startswith('PWM:'):
                    for p in sec[4:].split(','):
                        if '=' in p:
                            try:
                                k,v = p.split('=')
                                d['PWM'][k] = int(v)
                            except:
                                pass
                elif sec.startswith('LCD:'):
                    for p in sec[4:].split(','):
                        if '=' in p:
                            try:
                                k,v = p.split('=',1)
                                d['LCD'][k] = v
                            except:
                                pass
            if any(d.values()) and any(any(v.values()) for v in d.values()):
                self.data_ready(d)
        except:
            pass


class DashboardPanel(QWidget):
    def __init__(self, parent=None):
        super().__init__(parent)
        self._reader: Optional[SerialReader] = None
        self._widgets: List[DashboardWidget] = []
        self._build_ui()

    def _build_ui(self):
        self.setStyleSheet(f"QWidget {{ background-color: {BG_COLOR}; }}")

        main = QVBoxLayout(self)
        main.setContentsMargins(5, 5, 5, 5)
        main.setSpacing(5)

        conn_bar = QFrame()
        conn_bar.setFixedHeight(40)
        conn_bar.setStyleSheet(f"QFrame {{ background-color: {PANEL_COLOR}; border-radius: 4px; }}")
        c_layout = QHBoxLayout(conn_bar)
        c_layout.setSpacing(8)

        c_layout.addWidget(QLabel("Puerto:"))
        self._port = QComboBox()
        self._port.setMinimumWidth(90)
        c_layout.addWidget(self._port)

        refresh_btn = QPushButton("↻")
        refresh_btn.setFixedWidth(25)
        refresh_btn.setStyleSheet("QPushButton { background: #333; color: #888; border: none; border-radius: 3px; }")
        refresh_btn.clicked.connect(self._list_ports)
        c_layout.addWidget(refresh_btn)

        self._conn_btn = QPushButton("CONECTAR")
        self._conn_btn.setFixedWidth(80)
        self._conn_btn.setStyleSheet("QPushButton { background: #e74c3c; color: #fff; border: none; border-radius: 3px; font-size: 10px; }")
        self._conn_btn.clicked.connect(self._toggle_conn)
        c_layout.addWidget(self._conn_btn)

        self._status = QLabel("Desconectado")
        self._status.setStyleSheet("color: #666; font-size: 9px;")
        c_layout.addWidget(self._status)
        c_layout.addStretch()
        
        main.addWidget(conn_bar)

        tools_bar = QFrame()
        tools_bar.setFixedHeight(35)
        tools_bar.setStyleSheet(f"QFrame {{ background-color: {PANEL_COLOR}; border-radius: 4px; }}")
        t_layout = QHBoxLayout(tools_bar)
        t_layout.setSpacing(6)

        lbl = QLabel("AGREGAR:")
        lbl.setStyleSheet("color: #888; font-size: 9px;")
        t_layout.addWidget(lbl)

        for t, label in [("INPUT", "I"), ("OUTPUT", "Q"), ("ADC", "A"), ("PWM", "PWM"), ("TEXT", "TXT"), ("LCD", "LCD")]:
            btn = QPushButton(f"+{label}")
            btn.setFixedWidth(45)
            btn.setFixedHeight(24)
            btn.setStyleSheet("""
                QPushButton { background: #333; color: #ccc; border: 1px solid #444; border-radius: 3px; font-size: 9px; }
                QPushButton:hover { background: #444; border-color: #3498db; }
            """)
            btn.clicked.connect(lambda checked, x=t: self._add_widget(x))
            t_layout.addWidget(btn)

        t_layout.addStretch()
        main.addWidget(tools_bar)

        self._canvas = QWidget()
        self._canvas.setAcceptDrops(True)
        self._canvas.setStyleSheet(f"""
            QWidget {{
                background-color: {BG_COLOR};
                border: 2px dashed #333;
                border-radius: 6px;
            }}
        """)
        
        canvas_layout = QVBoxLayout(self._canvas)
        canvas_layout.setContentsMargins(10, 10, 10, 10)
        
        hint = QLabel("Clic derecho para configurar. Arrastrar para mover.")
        hint.setStyleSheet("color: #444; font-size: 9px;")
        canvas_layout.addWidget(hint)
        canvas_layout.addStretch()
        
        main.addWidget(self._canvas)

        self._canvas.dragEnterEvent = self._drag_enter
        self._canvas.dropEvent = self._drop

        self._list_ports()

    def _drag_enter(self, event):
        if event.mimeData().hasText():
            event.acceptProposedAction()

    def _drop(self, event):
        text = event.mimeData().text()
        
        if text.startswith("MOVE:"):
            widget_id = int(text.split(":")[1])
            for w in self._widgets:
                if id(w) == widget_id:
                    w.move(event.pos().x() - w.width()//2, event.pos().y() - w.height()//2)
                    break
        else:
            widget_type = text
            w = DashboardWidget(widget_type)
            w.toggled.connect(self._on_toggle)
            w.value_changed.connect(self._on_pwm)
            w.state_update.connect(w._on_state_update)
            w._panel_ref = self
            w.setParent(self._canvas)
            w.move(event.pos().x() - w.width()//2, event.pos().y() - w.height()//2)
            w.show()
            self._widgets.append(w)
        
        event.acceptProposedAction()

    def _list_ports(self):
        self._port.clear()
        if pyserial:
            import serial.tools.list_ports
            self._port.addItems([p.device for p in serial.tools.list_ports.comports()])
        if self._port.count() == 0:
            [self._port.addItem(f"COM{i+1}") for i in range(20)]

    def _add_widget(self, widget_type):
        w = DashboardWidget(widget_type)
        w.toggled.connect(self._on_toggle)
        w.value_changed.connect(self._on_pwm)
        w.state_update.connect(w._on_state_update)
        w._panel_ref = self
        
        x = 20 + (len(self._widgets) % 5) * 120
        y = 30 + (len(self._widgets) // 5) * 75
        
        w.setParent(self._canvas)
        w.move(x, y)
        w.show()
        
        self._widgets.append(w)

    def _remove_widget(self, w):
        if w in self._widgets:
            self._widgets.remove(w)

    def _toggle_conn(self):
        if self._reader and self._reader.is_connected():
            self._reader.disconnect()
            self._reader = None
            self._conn_btn.setText("CONECTAR")
            self._conn_btn.setStyleSheet("QPushButton { background: #e74c3c; color: #fff; border: none; border-radius: 3px; font-size: 10px; }")
            self._status.setText("Desconectado")
        else:
            port = self._port.currentText()
            self._reader = SerialReader()
            if self._reader.connect(port):
                self._reader.data_ready = self._update_data
                self._conn_btn.setText("DESCONECTAR")
                self._conn_btn.setStyleSheet("QPushButton { background: #27ae60; color: #fff; border: none; border-radius: 3px; font-size: 10px; }")
                self._status.setText(f"Conectado: {port}")
            else:
                QMessageBox.warning(self, "Error", f"No conectado a {port}")

    def _update_data(self, d):
        try:
            with open("dashboard_debug.txt", "a") as f:
                f.write(f"DATA: {d}\n")
        except:
            pass
        
        in_data = d.get("IN", {})
        mapped_in = {}
        for k, v in [("D0", "I1"), ("D1", "I2"), ("D2", "I3"), ("D3", "I4"), ("D4", "I5"), ("D5", "I6")]:
            if k in in_data:
                mapped_in[v] = in_data[k]
        
        out_data = d.get("OUT", {})
        ana_data = d.get("ANA", {})
        pwm_data = d.get("PWM", {})
        
        for w in self._widgets:
            if not w.port_id:
                continue
            if w.widget_type == "INPUT" and w.port_id in mapped_in:
                val = mapped_in[w.port_id]
                w.set_state(val)
            elif w.widget_type == "OUTPUT" and w.port_id in out_data:
                val = out_data[w.port_id]
                w.set_state(val)
            elif w.widget_type == "ADC" and w.port_id in ana_data:
                pct = int(ana_data[w.port_id] / 1023 * 100)
                w.set_state(pct)
            elif w.widget_type == "PWM":
                pmap = {"Q1": "P0", "Q3": "P1", "Q4": "P2", "Q7": "P3"}
                if w.port_id in pmap and pmap[w.port_id] in pwm_data:
                    w.set_state(pwm_data[pmap[w.port_id]])
            elif w.widget_type == "LCD":
                lcd_data = d.get("LCD", {})
                lines = {}
                for k, v in lcd_data.items():
                    try:
                        lines[int(k)] = str(v)
                    except:
                        pass
                if lines:
                    w._lcd_lines = [lines.get(i, "") for i in range(4)]
                    w._update_lcd()

    def _on_toggle(self, port, val):
        if self._reader and self._reader.is_connected():
            if port.startswith("VI"):
                idx = port[2:]
                cmd = f"FORCE:I{idx}={val}"
            else:
                cmd = f"SET:{port}={val}"
            self._reader.send(cmd)
            try:
                with open("dashboard_debug.txt", "a") as f:
                    f.write(f"ENVIADO: {cmd} (port={port}, val={val})\n")
            except:
                pass
        else:
            try:
                with open("dashboard_debug.txt", "a") as f:
                    f.write(f"ERROR: reader no conectado\n")
            except:
                pass

    def _on_pwm(self, port, val):
        if self._reader and self._reader.is_connected():
            pmap = {"Q1": 0, "Q3": 1, "Q4": 2, "Q7": 3}
            ch = pmap.get(port, 0)
            self._reader.send(f"PWM:{ch}={val}")

    def closeConnection(self):
        if self._reader:
            self._reader.disconnect()

    def get_config(self):
        valid_widgets = []
        for w in self._widgets:
            try:
                if hasattr(w, '_deleted') and w._deleted:
                    continue
                if w.widget_type in ("TEXT", "LCD") or w.port_id:
                    valid_widgets.append(w.to_dict())
            except RuntimeError:
                continue
        return {"widgets": valid_widgets}

    def set_config(self, cfg):
        if cfg is None:
            return
        for w in self._widgets[:]:
            w.setParent(None)
            try:
                w.deleteLater()
            except:
                pass
        self._widgets.clear()
        
        for wd in cfg.get("widgets", []):
            w_type = wd.get("type", "INPUT")
            if w_type == "TEXT":
                w = DashboardWidget("TEXT")
                w.setParent(self._canvas)
                w.move(wd.get("x", 20), wd.get("y", 30))
                w.custom_name = wd.get("name", "TEXTO")
                w.msg_text = wd.get("msg", "TEXTO")
                w.msg_size = wd.get("size", 14)
                w.msg_color = wd.get("color", "#3498db")
                w.port_id = wd.get("port", "")
                w._update_labels()
                w._update_text()
            elif w_type == "LCD":
                w = DashboardWidget("LCD")
                w.setParent(self._canvas)
                w.move(wd.get("x", 20), wd.get("y", 30))
                w.port_id = wd.get("port", "")
                w._lcd_lines = wd.get("lcd_lines", ["", "", "", ""])
                w._update_lcd()
            else:
                w = DashboardWidget(w_type)
                w.setParent(self._canvas)
                w.move(wd.get("x", 20), wd.get("y", 30))
                w.port_id = wd.get("port", "")
                w.custom_name = wd.get("name", w.port_id)
                w._update_labels()
                w.set_state(wd.get("value", 0))
            w.toggled.connect(self._on_toggle)
            w.value_changed.connect(self._on_pwm)
            w.state_update.connect(w._on_state_update)
            w._panel_ref = self
            w.show()
            self._widgets.append(w)