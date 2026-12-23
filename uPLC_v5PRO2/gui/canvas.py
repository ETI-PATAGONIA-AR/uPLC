#==================================================================
# uPLC_v5PRO2/gui/canvas.py - ETI Patagonia - prof.martintorres@educ.ar
#==================================================================

from PyQt5.QtWidgets import (
    QWidget, QScrollArea, QMenu, QInputDialog,
    QDialog, QFormLayout, QComboBox, QSpinBox,
    QDialogButtonBox, QLineEdit, QLabel, QCheckBox,
    QVBoxLayout, QGridLayout,
)
from PyQt5.QtGui import (
    QPainter, QPen, QBrush, QColor, QFont,
)
from PyQt5.QtCore import Qt, QRect, QSize, pyqtSignal

from config.constants import (
    NO, NC, NO_MSTR, NC_MSTR, ADC, CMP_GT, CMP_LT, CMP_EQ,
    COIL, COIL_NC, PWM, TON, TOFF, SET_VAR,
    MASTER,
    MB_READ, MB_WRITE, MB_SLAVE,
    OR_JCT, AND_JCT,
    OR_A, OR_B, AND_A, AND_B,
    CTU, CTD, CTR,
    TON, TOFF,
    ADD, SUB, MUL, DIV, INC, DEC,
    PID, MAP,
    SERVO_PWM,
    DISPLAY_LCD_STD, DISPLAY_LCD_CUSTOM,
    DELAY, PAP,
    SERIAL_TX, SERIAL_RX,
    DASHBOARD,
    RS485_ADDR, RS485_TX, RS485_RX,
    SIGNAL_LAMP,
    FUNCTION_BLOCKS,
    CONDITION_TOOLS, OUTPUT_TOOLS,
    USER_PLACEABLE_COND,
    JUNCTION_TOOLS,
    VALID_REFS, VALUE_OPTIONS,
    CELL_W, CELL_H, MAX_COND, COMMENT_H,
    RAIL_X, LEFT_MARGIN, OUTPUT_X_OFF, OUTPUT_W,
    TOP_MARGIN, RUNG_GAP, ADD_BTN_H,
    RIGHT_RAIL_X, CANVAS_W,
    C_RAIL, C_WIRE, C_GRID, C_SELECTED,
    C_COMMENT, C_EMPTY_CELL, C_ADDBTN_BG,
    C_NO_BORDER, C_NC_BORDER, C_ADC_BORDER, C_CMP_BORDER,
    C_COIL_BG, C_COIL_BD, C_TON_BG, C_TON_BD,
    C_TOFF_BG, C_TOFF_BD, C_PWM_BG, C_PWM_BD,
    C_VAR_BG, C_VAR_BD, C_MB_BG, C_MB_BD,
    C_CTU_BG, C_CTU_BD, C_CTD_BG, C_CTD_BD,
    C_CTR_BG, C_CTR_BD, C_MATH_BG, C_MATH_BD,
    C_PID_BG, C_PID_BD, C_MAP_BG, C_MAP_BD,
    C_SERIAL_TX_BG, C_SERIAL_TX_BD,
    C_SERIAL_RX_BG, C_SERIAL_RX_BD,
    C_DASHBOARD_BG, C_DASHBOARD_BD,
    C_MASTER_BG, C_MASTER_BD,
    C_RS485_ADDR_BG, C_RS485_ADDR_BD,
    C_RS485_TX_BG, C_RS485_TX_BD,
    C_RS485_RX_BG, C_RS485_RX_BD,
    C_SIGNAL_BG, C_SIGNAL_BD,
    C_MOTOR_BG, C_MOTOR_BD,
    C_SERVO_BG, C_SERVO_BD,
    C_DISPLAY_BG, C_DISPLAY_BD,
    C_MAP_BG, C_MAP_BD,
    C_DELAY_BG, C_DELAY_BD,
    C_PAP_BG, C_PAP_BD,
)
from core.model import LadderModel, CellData


def _qc(rgb):
    return QColor(*rgb)

def _pen(rgb, w=2, s=Qt.SolidLine):
    return QPen(_qc(rgb), w, s)


class _TimerDialog(QDialog):
    """Configurar TON / TOFF en condición: ref T0..T9 y tiempo libre."""
    _TIMERS = [f"T{i}" for i in range(10)]
    _VARS = [f"V{i}" for i in range(10)]

    def __init__(self, tool, cell, parent=None):
        super().__init__(parent)
        lbl = "Timer ON-Delay (TON)" if tool == TON else "Timer OFF-Delay (TOFF)"
        self.setWindowTitle(f"Configurar {lbl}")
        layout = QFormLayout(self)

        self._ref = QComboBox()
        self._ref.addItems(self._TIMERS)
        if cell.ref:
            i = self._ref.findText(cell.ref)
            if i >= 0: self._ref.setCurrentIndex(i)
        layout.addRow("Timer (T0-T9):", self._ref)

        is_var = cell.value in self._VARS if cell.value else False

        self._type = QComboBox()
        self._type.addItems(["Constante", "Variable"])
        self._type.currentIndexChanged.connect(self._on_type_changed)
        layout.addRow("Tipo de valor:", self._type)

        self._ms = QLineEdit(cell.value if cell.value and not is_var else "1000")
        self._ms.setPlaceholderText("Ej: 1000  (milisegundos)")
        layout.addRow("Tiempo (ms):", self._ms)

        self._ms_var = QComboBox()
        self._ms_var.addItems(self._VARS)
        if is_var and cell.value:
            idx = self._ms_var.findText(cell.value)
            if idx >= 0: self._ms_var.setCurrentIndex(idx)
        layout.addRow("Variable (V0-V9):", self._ms_var)

        layout.addRow(QLabel("Rango: 1 ms a 3600000 ms (1 hora)"))

        self._on_type_changed(0 if not is_var else 1)

        btns = QDialogButtonBox(QDialogButtonBox.Ok | QDialogButtonBox.Cancel)
        btns.accepted.connect(self.accept)
        btns.rejected.connect(self.reject)
        layout.addRow(btns)

    def _on_type_changed(self, idx):
        self._ms.setEnabled(idx == 0)
        self._ms_var.setEnabled(idx == 1)

    @property
    def ref(self): return self._ref.currentText()
    @property
    def value(self):
        if self._type.currentIndex() == 1:
            return self._ms_var.currentText()
        v = self._ms.text().strip()
        return v if v.isdigit() and 1 <= int(v) <= 3600000 else "1000"


# ─── Diálogos para FUNCTION_BLOCKS (contadores) ─────────────────

class _CounterDialog(QDialog):
    _VARS = [f"V{i}" for i in range(10)]

    def __init__(self, tool, cell, parent=None):
        super().__init__(parent)
        lbl = "Count Up (CTU)" if tool == CTU else "Count Down (CTD)"
        self.setWindowTitle(f"Configurar {lbl}")
        layout = QFormLayout(self)

        # Combo C0..C9
        self._ref = QComboBox()
        self._ref.addItems([f"C{i}" for i in range(10)])
        if cell.ref:
            i = self._ref.findText(cell.ref)
            if i >= 0: self._ref.setCurrentIndex(i)
        layout.addRow("Contador (C0-C9):", self._ref)

        # Parsear value actual: formato "N" o "N,TRUE" o "N,FALSE" o "V0,TRUE"
        preset_val = "100"
        out_val    = "TRUE"
        is_var = False
        if cell.value:
            parts = cell.value.split(",")
            preset_val = parts[0].strip()
            if preset_val in self._VARS:
                is_var = True
            if len(parts) > 1:
                out_val = parts[1].strip().upper()

        # Tipo de valor: constante o variable
        self._type = QComboBox()
        self._type.addItems(["Constante", "Variable"])
        self._type.currentIndexChanged.connect(self._on_type_changed)
        layout.addRow("Tipo de valor:", self._type)

        # Campo libre para preset (constante)
        if tool == CTU:
            desc = "Contar desde 0 hasta:"
        else:
            desc = "Contar desde N hasta 0 — N:"
        self._preset = QLineEdit(preset_val if not is_var else "")
        self._preset.setPlaceholderText("Ej: 10")
        layout.addRow(desc, self._preset)

        # Combo para variable V0-V9
        self._preset_var = QComboBox()
        self._preset_var.addItems(self._VARS)
        if is_var:
            idx = self._preset_var.findText(preset_val)
            if idx >= 0: self._preset_var.setCurrentIndex(idx)
        layout.addRow("Variable (V0-V9):", self._preset_var)

        # Selector salida TRUE/FALSE cuando llega al preset
        self._out_state = QComboBox()
        self._out_state.addItems(["TRUE", "FALSE"])
        idx = 0 if out_val == "TRUE" else 1
        self._out_state.setCurrentIndex(idx)
        layout.addRow("Salida del bloque al llegar al preset:", self._out_state)

        info = QLabel("El contador se congela al llegar al preset.\nSolo el bloque CTR lo reinicia.")
        info.setStyleSheet("color: #555; font-size: 10px;")
        layout.addRow(info)

        self._on_type_changed(0 if not is_var else 1)

        btns = QDialogButtonBox(QDialogButtonBox.Ok | QDialogButtonBox.Cancel)
        btns.accepted.connect(self.accept)
        btns.rejected.connect(self.reject)
        layout.addRow(btns)

    def _on_type_changed(self, idx):
        self._preset.setEnabled(idx == 0)
        self._preset_var.setEnabled(idx == 1)

    @property
    def ref(self): return self._ref.currentText()

    @property
    def value(self):
        if self._type.currentIndex() == 1:
            preset = self._preset_var.currentText()
        else:
            v = self._preset.text().strip()
            if not v.isdigit() or int(v) <= 0:
                v = "100"
            preset = v
        state = self._out_state.currentText()
        return f"{preset},{state}"


class _ResetDialog(QDialog):
    def __init__(self, cell, parent=None):
        super().__init__(parent)
        self.setWindowTitle("Configurar CTR — Reset Contador")
        layout = QFormLayout(self)
        self._ref = QComboBox()
        self._ref.addItems([f"C{i}" for i in range(10)])
        if cell.ref:
            i = self._ref.findText(cell.ref)
            if i >= 0: self._ref.setCurrentIndex(i)
        layout.addRow("Contador a resetear (C0-C9):", self._ref)
        btns = QDialogButtonBox(QDialogButtonBox.Ok | QDialogButtonBox.Cancel)
        btns.accepted.connect(self.accept)
        btns.rejected.connect(self.reject)
        layout.addRow(btns)
    @property
    def ref(self):   return self._ref.currentText()
    @property
    def value(self): return ""


# ─── Diálogos para bloques de salida matemáticos ────────────────

class _MathDialog(QDialog):
    _OPS  = {ADD:"+", SUB:"-", MUL:"*", DIV:"/"}
    _VARS = [f"V{i}" for i in range(10)]

    def __init__(self, tool, cell, parent=None):
        super().__init__(parent)
        names = {ADD:"Suma",SUB:"Resta",MUL:"Multiplicación",DIV:"División"}
        self.setWindowTitle(f"Configurar {names[tool]}")
        self._op = self._OPS[tool]
        layout = QFormLayout(self)

        self._dest = QComboBox(); self._dest.addItems(self._VARS)
        if cell.ref:
            i = self._dest.findText(cell.ref)
            if i >= 0: self._dest.setCurrentIndex(i)
        layout.addRow("Variable destino:", self._dest)

        # Operando A — campo libre (V0..V9, A0, A1, MB0..MB9, o constante)
        opA_default = ""
        opB_default = ""
        if cell.value:
            for sep in ["+","-","*","/"]:
                if sep in cell.value:
                    parts = cell.value.split(sep,1)
                    opA_default = parts[0].strip()
                    opB_default = parts[1].strip()
                    break
        self._opA = QLineEdit(opA_default)
        self._opA.setPlaceholderText("Ej: A0  V1  MB0  500")
        layout.addRow("Operando A:", self._opA)

        self._opB = QLineEdit(opB_default)
        self._opB.setPlaceholderText("Ej: 255  V2  A1")
        layout.addRow("Operando B:", self._opB)

        layout.addRow(QLabel(f"Resultado: destino = A {self._op} B"))
        layout.addRow(QLabel("Variables: V0-V9, A0, A1, MB0-MB9, o constante numérica"))

        btns = QDialogButtonBox(QDialogButtonBox.Ok | QDialogButtonBox.Cancel)
        btns.accepted.connect(self.accept)
        btns.rejected.connect(self.reject)
        layout.addRow(btns)

    @property
    def ref(self):   return self._dest.currentText()
    @property
    def value(self):
        a = self._opA.text().strip() or "0"
        b = self._opB.text().strip() or "0"
        return f"{a}{self._op}{b}"


class _IncDecDialog(QDialog):
    _VARS = [f"V{i}" for i in range(10)]
    def __init__(self, tool, cell, parent=None):
        super().__init__(parent)
        self.setWindowTitle("Configurar " + ("INC" if tool==INC else "DEC"))
        layout = QFormLayout(self)
        self._ref = QComboBox(); self._ref.addItems(self._VARS)
        if cell.ref:
            i = self._ref.findText(cell.ref)
            if i >= 0: self._ref.setCurrentIndex(i)
        layout.addRow("Variable:", self._ref)
        self._step = QLineEdit(cell.value if cell.value else "1")
        self._step.setPlaceholderText("Ej: 1  10  V0  500")
        layout.addRow("Paso (constante o variable):", self._step)
        btns = QDialogButtonBox(QDialogButtonBox.Ok | QDialogButtonBox.Cancel)
        btns.accepted.connect(self.accept)
        btns.rejected.connect(self.reject)
        layout.addRow(btns)
    @property
    def ref(self):   return self._ref.currentText()
    @property
    def value(self): return self._step.text().strip() or "1"


class _PIDDialog(QDialog):
    _VARS = [f"V{i}" for i in range(10)]
    _PVS  = ["A0","A1"] + [f"V{i}" for i in range(10)]
    def __init__(self, cell, parent=None):
        super().__init__(parent)
        self.setWindowTitle("Configurar PID Control")
        layout = QFormLayout(self)
        params = {}
        if cell.value:
            for p in cell.value.split(","):
                if "=" in p:
                    k,v = p.split("=",1)
                    params[k.strip()] = v.strip()
        self._dest = QComboBox(); self._dest.addItems(self._VARS)
        if cell.ref:
            i = self._dest.findText(cell.ref)
            if i >= 0: self._dest.setCurrentIndex(i)
        layout.addRow("Variable de salida (0-255):", self._dest)
        self._sp = QSpinBox(); self._sp.setRange(0,65535)
        try: self._sp.setValue(int(params.get("SP","128")))
        except: self._sp.setValue(128)
        layout.addRow("Setpoint (SP):", self._sp)
        self._pv = QComboBox(); self._pv.addItems(self._PVS)
        idx = self._pv.findText(params.get("PV","A0"))
        if idx >= 0: self._pv.setCurrentIndex(idx)
        layout.addRow("Process Variable (PV):", self._pv)
        self._kp = QLineEdit(params.get("Kp","2.0"))
        self._ki = QLineEdit(params.get("Ki","0.5"))
        self._kd = QLineEdit(params.get("Kd","0.1"))
        layout.addRow("Kp (Proporcional):", self._kp)
        layout.addRow("Ki (Integral):",     self._ki)
        layout.addRow("Kd (Derivativo):",   self._kd)
        btns = QDialogButtonBox(QDialogButtonBox.Ok | QDialogButtonBox.Cancel)
        btns.accepted.connect(self.accept)
        btns.rejected.connect(self.reject)
        layout.addRow(btns)
    @property
    def ref(self): return self._dest.currentText()
    @property
    def value(self):
        return (f"SP={self._sp.value()},PV={self._pv.currentText()},"
                f"Kp={self._kp.text()},Ki={self._ki.text()},Kd={self._kd.text()}")


# ─── Diálogos para MAP ───────────────────────────────────────────

class _MapDialog(QDialog):
    _VARS = [f"V{i}" for i in range(10)]
    _INPUTS = ["A0", "A1"] + [f"V{i}" for i in range(10)] + [f"M{i}" for i in range(10)]

    def __init__(self, cell, parent=None):
        super().__init__(parent)
        self.setWindowTitle("Configurar Función MAP")
        layout = QFormLayout(self)

        params = {}
        if cell.value:
            for p in cell.value.split(","):
                if "=" in p:
                    k, v = p.split("=", 1)
                    params[k.strip()] = v.strip()

        self._dest = QComboBox(); self._dest.addItems(self._VARS)
        if cell.ref:
            i = self._dest.findText(cell.ref)
            if i >= 0: self._dest.setCurrentIndex(i)
        layout.addRow("Variable destino (resultado):", self._dest)

        self._in_min = QLineEdit(params.get("in_min", "0"))
        self._in_max = QLineEdit(params.get("in_max", "255"))
        self._out_min = QLineEdit(params.get("out_min", "0"))
        self._out_max = QLineEdit(params.get("out_max", "180"))
        layout.addRow("Valor entrada mínimo (in_min):", self._in_min)
        layout.addRow("Valor entrada máximo (in_max):", self._in_max)
        layout.addRow("Valor salida mínimo (out_min):", self._out_min)
        layout.addRow("Valor salida máximo (out_max):", self._out_max)

        self._source = QComboBox(); self._source.addItems(self._INPUTS)
        src_val = params.get("src", "A0")
        i = self._source.findText(src_val)
        if i >= 0: self._source.setCurrentIndex(i)
        layout.addRow("Fuente (valor a mapear):", self._source)

        info = QLabel("Ejemplo: map(V0, 0, 255, 0, 180)\nMapea valor de entrada (0-255) a grados (0-180)")
        info.setStyleSheet("color: #555; font-size: 10px;")
        layout.addRow(info)

        btns = QDialogButtonBox(QDialogButtonBox.Ok | QDialogButtonBox.Cancel)
        btns.accepted.connect(self.accept)
        btns.rejected.connect(self.reject)
        layout.addRow(btns)

    @property
    def ref(self): return self._dest.currentText()
    @property
    def value(self):
        return (f"src={self._source.currentText()},"
                f"in_min={self._in_min.text()},in_max={self._in_max.text()},"
                f"out_min={self._out_min.text()},out_max={self._out_max.text()}")


# ─── Diálogos para Motor PAP ────────────────────────────────────

# ─── Diálogos para Servo PWM ─────────────────────────────────────

class _ServoDialog(QDialog):
    _VARS = [f"V{i}" for i in range(10)]
    _ANALOGS = ["A0", "A1"]
    _SOURCES = _ANALOGS + _VARS
    _PWM_PINS = ["Q1", "Q3", "Q4", "Q7"]

    def __init__(self, cell, parent=None):
        super().__init__(parent)
        self.setWindowTitle("Configurar Control Servo PWM")
        layout = QFormLayout(self)

        self._output = QComboBox()
        self._output.addItems(self._PWM_PINS)
        
        self._min_deg = QLineEdit("0")
        self._max_deg = QLineEdit("180")
        
        self._source = QComboBox()
        self._source.addItems(self._SOURCES)
        
        self._auto_map = QCheckBox("Mapear automáticamente (0-255 → 0-180°)")
        self._auto_map.setChecked(True)

        layout.addRow("Pin PWM de salida:", self._output)
        layout.addRow("Ángulo mínimo (grados):", self._min_deg)
        layout.addRow("Ángulo máximo (grados):", self._max_deg)
        layout.addRow("Fuente (valor 0-255):", self._source)
        layout.addRow(self._auto_map)
        
        info = QLabel(
            "Pines PWM disponibles: Q1 (D3), Q3 (D5), Q4 (D6), Q7 (D9)\n\n"
            "Si 'Mapear automáticamente' está activado:\n"
            "  - Convierte 0-255 a grados configurados\n"
            "  - Fuente típica: A0 o A1\n\n"
            "Si está desactivado:\n"
            "  - Usa el valor directamente como grados\n"
            "  - Fuente típica: V0 (ya mapeada con bloque MAP)"
        )
        info.setStyleSheet("color: #555; font-size: 10px;")
        layout.addRow(info)

        if cell.ref and cell.ref in self._PWM_PINS:
            idx = self._output.findText(cell.ref)
            if idx >= 0: self._output.setCurrentIndex(idx)
        
        if cell.value:
            parts = cell.value.split(",")
            if len(parts) >= 1 and parts[0].strip().replace("-","").isdigit():
                self._min_deg.setText(parts[0].strip())
            if len(parts) >= 2 and parts[1].strip().replace("-","").isdigit():
                self._max_deg.setText(parts[1].strip())
            if len(parts) >= 3:
                idx = self._source.findText(parts[2].strip())
                if idx >= 0: self._source.setCurrentIndex(idx)
            if len(parts) >= 4:
                self._auto_map.setChecked(parts[3].strip().lower() != "raw")

        btns = QDialogButtonBox(QDialogButtonBox.Ok | QDialogButtonBox.Cancel)
        btns.accepted.connect(self.accept)
        btns.rejected.connect(self.reject)
        layout.addRow(btns)

    @property
    def ref(self): return self._output.currentText()
    @property
    def value(self):
        auto = "auto" if self._auto_map.isChecked() else "raw"
        return f"{self._min_deg.text()},{self._max_deg.text()},{self._source.currentText()},{auto}"


# ─── Diálogos para Display LCD Custom ───────────────────────────

class _LcdCustomDialog(QDialog):
    _VARS = [f"V{i}" for i in range(10)]

    def __init__(self, cell, parent=None):
        super().__init__(parent)
        self.setWindowTitle("Configurar Display LCD Personalizado")
        layout = QFormLayout(self)

        self._line1 = QLineEdit()
        self._line2 = QLineEdit()
        self._line3 = QLineEdit()
        self._line4 = QLineEdit()

        refresh_token = "250"
        if cell.value:
            lines = cell.value.split("|")
            if len(lines) >= 1: self._line1.setText(lines[0])
            if len(lines) >= 2: self._line2.setText(lines[1])
            if len(lines) >= 3: self._line3.setText(lines[2])
            if len(lines) >= 4: self._line4.setText(lines[3])
            if len(lines) >= 5 and lines[4].startswith("@REF="):
                refresh_token = lines[4][5:].strip()

        layout.addRow("Línea 1 (max 20 caracteres):", self._line1)
        layout.addRow("Línea 2:", self._line2)
        layout.addRow("Línea 3:", self._line3)
        layout.addRow("Línea 4:", self._line4)

        self._refresh_type = QComboBox()
        self._refresh_type.addItems(["Constante", "Variable"])
        self._refresh_type.currentIndexChanged.connect(self._on_refresh_type_changed)
        layout.addRow("Refresh LCD (tipo):", self._refresh_type)

        self._refresh_const = QLineEdit("250")
        self._refresh_const.setPlaceholderText("Sugerido: 100 a 1000 ms")
        layout.addRow("Refresh LCD (ms):", self._refresh_const)

        self._refresh_var = QComboBox()
        self._refresh_var.addItems(self._VARS)
        layout.addRow("Refresh LCD (V0-V9):", self._refresh_var)

        is_var = refresh_token in self._VARS
        self._refresh_type.setCurrentIndex(1 if is_var else 0)
        if is_var:
            idx = self._refresh_var.findText(refresh_token)
            if idx >= 0:
                self._refresh_var.setCurrentIndex(idx)
        else:
            self._refresh_const.setText(refresh_token if refresh_token.isdigit() else "250")
        self._on_refresh_type_changed(self._refresh_type.currentIndex())

        info = QLabel("Usa {V0}..{V9} para mostrar variables\n"
                      "Ej: 'Temp: {V0}C' o 'A0={A0}'\n"
                      "Refresh sugerido: min 100 ms / max 1000 ms")
        info.setStyleSheet("color: #555; font-size: 10px;")
        layout.addRow(info)

        btns = QDialogButtonBox(QDialogButtonBox.Ok | QDialogButtonBox.Cancel)
        btns.accepted.connect(self.accept)
        btns.rejected.connect(self.reject)
        layout.addRow(btns)

    def _on_refresh_type_changed(self, idx):
        self._refresh_const.setEnabled(idx == 0)
        self._refresh_var.setEnabled(idx == 1)

    @property
    def ref(self): return "LCD"
    @property
    def value(self):
        if self._refresh_type.currentIndex() == 1:
            refresh = self._refresh_var.currentText()
        else:
            ms = self._refresh_const.text().strip()
            if not ms.isdigit():
                ms = "250"
            v = int(ms)
            if v < 100:
                v = 100
            if v > 10000:
                v = 10000
            refresh = str(v)
        return f"{self._line1.text()}|{self._line2.text()}|{self._line3.text()}|{self._line4.text()}|@REF={refresh}"


class _LcdStdDialog(QDialog):
    _VARS = [f"V{i}" for i in range(10)]

    def __init__(self, cell, parent=None):
        super().__init__(parent)
        self.setWindowTitle("Configurar Display LCD I/O")
        layout = QFormLayout(self)

        refresh_token = "250"
        if cell.value:
            raw = cell.value.strip()
            if raw.startswith("@REF="):
                raw = raw[5:].strip()
            if raw:
                refresh_token = raw

        self._refresh_type = QComboBox()
        self._refresh_type.addItems(["Constante", "Variable"])
        self._refresh_type.currentIndexChanged.connect(self._on_refresh_type_changed)
        layout.addRow("Refresh LCD (tipo):", self._refresh_type)

        self._refresh_const = QLineEdit("250")
        self._refresh_const.setPlaceholderText("Sugerido: 100 a 1000 ms")
        layout.addRow("Refresh LCD (ms):", self._refresh_const)

        self._refresh_var = QComboBox()
        self._refresh_var.addItems(self._VARS)
        layout.addRow("Refresh LCD (V0-V9):", self._refresh_var)

        is_var = refresh_token in self._VARS
        self._refresh_type.setCurrentIndex(1 if is_var else 0)
        if is_var:
            idx = self._refresh_var.findText(refresh_token)
            if idx >= 0:
                self._refresh_var.setCurrentIndex(idx)
        else:
            self._refresh_const.setText(refresh_token if refresh_token.isdigit() else "250")
        self._on_refresh_type_changed(self._refresh_type.currentIndex())

        info = QLabel("Controla cada cuánto se refresca el LCD estándar.\n"
                      "Sugerido: min 100 ms / max 1000 ms")
        info.setStyleSheet("color: #555; font-size: 10px;")
        layout.addRow(info)

        btns = QDialogButtonBox(QDialogButtonBox.Ok | QDialogButtonBox.Cancel)
        btns.accepted.connect(self.accept)
        btns.rejected.connect(self.reject)
        layout.addRow(btns)

    def _on_refresh_type_changed(self, idx):
        self._refresh_const.setEnabled(idx == 0)
        self._refresh_var.setEnabled(idx == 1)

    @property
    def ref(self): return "LCD"
    @property
    def value(self):
        if self._refresh_type.currentIndex() == 1:
            refresh = self._refresh_var.currentText()
        else:
            ms = self._refresh_const.text().strip()
            if not ms.isdigit():
                ms = "250"
            v = int(ms)
            if v < 100:
                v = 100
            if v > 10000:
                v = 10000
            refresh = str(v)
        return f"@REF={refresh}"


class _DelayDialog(QDialog):
    _VARS = [f"V{i}" for i in range(10)]

    def __init__(self, cell, parent=None):
        super().__init__(parent)
        self.setWindowTitle("Configurar Pausa / Delay")
        layout = QFormLayout(self)

        self._type = QComboBox()
        self._type.addItems(["Constante", "Variable"])
        self._type.currentIndexChanged.connect(self._on_type_changed)

        self._const = QLineEdit(cell.value if cell.value else "100")
        self._const.setPlaceholderText("Ej: 100  500  1000 (milisegundos)")

        self._var = QComboBox()
        self._var.addItems(self._VARS)

        if cell.value and cell.value in self._VARS:
            self._type.setCurrentIndex(1)
            idx = self._var.findText(cell.value)
            if idx >= 0: self._var.setCurrentIndex(idx)
        elif cell.value:
            self._type.setCurrentIndex(0)
            self._const.setText(cell.value)

        layout.addRow("Tipo de valor:", self._type)
        layout.addRow("Milisegundos (constante):", self._const)
        layout.addRow("Variable (V0-V9):", self._var)

        info = QLabel("Genera una pausa (delay) en el flujo del programa.\n"
                      "Constante: valor fijo en ms\n"
                      "Variable: valor leído de V0-V9")
        info.setStyleSheet("color: #555; font-size: 10px;")
        layout.addRow(info)

        self._on_type_changed(0)

        btns = QDialogButtonBox(QDialogButtonBox.Ok | QDialogButtonBox.Cancel)
        btns.accepted.connect(self.accept)
        btns.rejected.connect(self.reject)
        layout.addRow(btns)

    def _on_type_changed(self, idx):
        self._const.setEnabled(idx == 0)
        self._var.setEnabled(idx == 1)

    @property
    def ref(self): return "DELAY"
    @property
    def value(self):
        if self._type.currentIndex() == 0:
            v = self._const.text().strip()
            return v if v.isdigit() and int(v) > 0 else "100"
        else:
            return self._var.currentText()


# ─── Diálogos para Motor PAP ─────────────────────────────────────

class _PapDialog(QDialog):
    _INPUTS   = [f"I{i}" for i in range(1, 7)]
    _MEMORIES = [f"M{i}" for i in range(10)]
    _VARS     = [f"V{i}" for i in range(10)]
    _COUNTERS = [f"C{i}" for i in range(10)]
    _OUTPUTS  = [f"Q{i}" for i in range(1, 8)]
    _PWM_PINS = ["Q1", "Q3", "Q4", "Q7"]

    def __init__(self, cell, parent=None):
        super().__init__(parent)
        self.setWindowTitle("Configurar Motor PAP (Stepper)")
        layout = QFormLayout(self)

        # Parsear value: formato "ENA,DIR,TIPO_PASOS,VALOR_PASOS,VELOCIDAD,DIR_OUT,STEP_OUT"
        # Ej: "I1,M0,0,1000,500,Q2,Q1" -> ENA=I1, DIR=M0, tipo=0, pasos=1000, velocidad=500us, DIR_OUT=Q2, STEP_OUT=Q1
        params = {"ena": "I1", "dir": "M0", "steps_type": "0", "steps_val": "1000", "speed": "500", "dir_out": "Q2", "step_out": "Q1"}
        if cell.value:
            parts = cell.value.split(",")
            if len(parts) >= 1 and parts[0]: params["ena"] = parts[0]
            if len(parts) >= 2 and parts[1]: params["dir"] = parts[1]
            if len(parts) >= 3 and parts[2]: params["steps_type"] = parts[2]
            if len(parts) >= 4 and parts[3]: params["steps_val"] = parts[3]
            if len(parts) >= 5 and parts[4]: params["speed"] = parts[4]
            if len(parts) >= 6 and parts[5]: params["dir_out"] = parts[5]
            if len(parts) >= 7 and parts[6]: params["step_out"] = parts[6]

        # ENA - Enable
        self._ena = QComboBox()
        self._ena.addItems(self._INPUTS + self._MEMORIES)
        idx = self._ena.findText(params["ena"])
        if idx >= 0: self._ena.setCurrentIndex(idx)
        layout.addRow("Enable (ENA):", self._ena)

        # DIR - Dirección (referencia)
        self._dir = QComboBox()
        self._dir.addItems(self._INPUTS + self._MEMORIES)
        idx = self._dir.findText(params["dir"])
        if idx >= 0: self._dir.setCurrentIndex(idx)
        layout.addRow("Dirección (DIR - ref):", self._dir)

        # Pin DIR de salida
        self._dir_out = QComboBox()
        self._dir_out.addItems(self._OUTPUTS)
        idx = self._dir_out.findText(params["dir_out"])
        if idx >= 0: self._dir_out.setCurrentIndex(idx)
        layout.addRow("Pin DIR (salida):", self._dir_out)

        # Pin STEP/PWM de salida
        self._step_out = QComboBox()
        self._step_out.addItems(self._PWM_PINS)
        idx = self._step_out.findText(params["step_out"])
        if idx >= 0: self._step_out.setCurrentIndex(idx)
        layout.addRow("Pin STEP (PWM):", self._step_out)

        # Tipo de pasos
        self._steps_type = QComboBox()
        self._steps_type.addItems(["Constante", "Variable V0-V9", "Contador C0-C9"])
        self._steps_type.currentIndexChanged.connect(self._on_steps_type_changed)
        layout.addRow("Tipo de pasos:", self._steps_type)

        # Valor de pasos (constante)
        self._steps_const = QLineEdit(params["steps_val"])
        self._steps_const.setPlaceholderText("Ej: 200  400  1000")
        layout.addRow("Pasos (constante):", self._steps_const)

        # Valor de pasos (variable)
        self._steps_var = QComboBox()
        self._steps_var.addItems(self._VARS)
        layout.addRow("Pasos (variable):", self._steps_var)

        # Valor de pasos (contador)
        self._steps_counter = QComboBox()
        self._steps_counter.addItems(self._COUNTERS)
        layout.addRow("Pasos (contador):", self._steps_counter)

        # Velocidad (delay entre pulsos en microsegundos)
        self._speed = QLineEdit(params["speed"])
        self._speed.setPlaceholderText("Ej: 500 (microsegundos)")
        layout.addRow("Velocidad (µs entre pasos):", self._speed)

        info = QLabel(
            "Configura un motor paso a paso (Pololu/TB6600).\n"
            "ENA = Enable (habilita el driver)\n"
            "DIR = Referencia para dirección (M0-M9)\n"
            "STEP = Pin PWM para pulsos de paso\n\n"
            "Pines PWM disponibles: Q1(D3), Q3(D5), Q4(D6), Q7(D9)\n"
            "Para CNC multi-eje: cada motor en diferente pin PWM."
        )
        info.setStyleSheet("color: #555; font-size: 10px;")
        layout.addRow(info)

        # Inicializar estado
        step_type = int(params.get("steps_type", "0"))
        self._steps_type.setCurrentIndex(step_type)
        self._on_steps_type_changed(step_type)
        if step_type == 1:
            idx = self._steps_var.findText(params["steps_val"])
            if idx >= 0: self._steps_var.setCurrentIndex(idx)
        elif step_type == 2:
            idx = self._steps_counter.findText(params["steps_val"])
            if idx >= 0: self._steps_counter.setCurrentIndex(idx)

        btns = QDialogButtonBox(QDialogButtonBox.Ok | QDialogButtonBox.Cancel)
        btns.accepted.connect(self.accept)
        btns.rejected.connect(self.reject)
        layout.addRow(btns)

    def _on_steps_type_changed(self, idx):
        self._steps_const.setEnabled(idx == 0)
        self._steps_var.setEnabled(idx == 1)
        self._steps_counter.setEnabled(idx == 2)

    @property
    def ref(self): return "PAP"
    @property
    def value(self):
        step_type = self._steps_type.currentIndex()
        if step_type == 0:
            steps_val = self._steps_const.text().strip() or "1000"
        elif step_type == 1:
            steps_val = self._steps_var.currentText()
        else:
            steps_val = self._steps_counter.currentText()
        speed = self._speed.text().strip() or "500"
        return f"{self._ena.currentText()},{self._dir.currentText()},{step_type},{steps_val},{speed},{self._dir_out.currentText()},{self._step_out.currentText()}"


# ─── Diálogos para Serial TX ───────────────────────────────────────

class _SerialTxDialog(QDialog):
    _VARS     = [f"V{i}" for i in range(10)]
    _MEMORIES = [f"M{i}" for i in range(10)]
    _INPUTS   = [f"I{i}" for i in range(1, 7)]
    _OUTPUTS  = [f"Q{i}" for i in range(1, 8)]
    _COUNTERS = [f"C{i}" for i in range(10)]
    _ANALOGS  = ["A0", "A1"]
    _BAUDS    = ["9600", "19200", "38400", "57600", "115200"]

    def __init__(self, cell, parent=None):
        super().__init__(parent)
        self.setWindowTitle("Configurar Serial TX")
        layout = QVBoxLayout(self)

        form = QFormLayout()
        
        self._baud = QComboBox()
        self._baud.addItems(self._BAUDS)
        self._baud.setCurrentText("9600")
        form.addRow("Baudrate:", self._baud)

        self._refresh_type = QComboBox()
        self._refresh_type.addItems(["Constante (ms)", "Variable V0-V9"])
        form.addRow("Tipo refresh:", self._refresh_type)

        self._refresh_const = QLineEdit("500")
        form.addRow("Refresh (ms):", self._refresh_const)

        self._refresh_var = QComboBox()
        self._refresh_var.addItems(self._VARS)
        form.addRow("Refresh (variable):", self._refresh_var)

        layout.addLayout(form)

        info = QLabel("Seleccionar datos a enviar:")
        layout.addWidget(info)

        self._tags = {}
        grid = QGridLayout()
        row = 0
        
        all_tags = (
            [("V" + str(i), f"V{i}") for i in range(10)] +
            [("M" + str(i), f"M{i}") for i in range(10)] +
            [("I" + str(i), f"I{i}") for i in range(1, 7)] +
            [("VI" + str(i), f"VI{i}") for i in range(1, 7)] +  # Entradas virtuales
            [("Q" + str(i), f"Q{i}") for i in range(1, 8)] +
            [("C" + str(i), f"C{i}") for i in range(10)] +
            [("A0", "A0"), ("A1", "A1")]
        )
        
        for i, (label, ref) in enumerate(all_tags):
            cb = QCheckBox(label)
            self._tags[ref] = cb
            grid.addWidget(cb, row, i % 6)
            if (i + 1) % 6 == 0:
                row += 1
        
        layout.addLayout(grid)

        if cell.value:
            parts = cell.value.split("|")
            if len(parts) >= 1:
                self._baud.setCurrentText(parts[0])
            if len(parts) >= 2:
                self._refresh_type.setCurrentIndex(1 if parts[1] == "var" else 0)
            if len(parts) >= 3:
                self._refresh_const.setText(parts[2])
            if len(parts) >= 4:
                idx = self._refresh_var.findText(parts[3])
                if idx >= 0:
                    self._refresh_var.setCurrentIndex(idx)
            if len(parts) >= 5:
                selected = parts[4].split(",") if parts[4] else []
                for ref in selected:
                    if ref in self._tags:
                        self._tags[ref].setChecked(True)

        self._refresh_type.currentIndexChanged.connect(self._on_refresh_type_changed)
        self._on_refresh_type_changed(self._refresh_type.currentIndex())

        btns = QDialogButtonBox(QDialogButtonBox.Ok | QDialogButtonBox.Cancel)
        btns.accepted.connect(self.accept)
        btns.rejected.connect(self.reject)
        layout.addWidget(btns)

    def _on_refresh_type_changed(self, idx):
        self._refresh_const.setEnabled(idx == 0)
        self._refresh_var.setEnabled(idx == 1)

    @property
    def ref(self): return "TX"
    @property
    def value(self):
        selected = [ref for ref, cb in self._tags.items() if cb.isChecked()]
        refresh_type = "var" if self._refresh_type.currentIndex() == 1 else "const"
        return f"{self._baud.currentText()}|{refresh_type}|{self._refresh_const.text()}|{self._refresh_var.currentText()}|{','.join(selected)}"


# ─── Diálogos para Serial RX ───────────────────────────────────────

class _SerialRxDialog(QDialog):
    _VARS     = [f"V{i}" for i in range(10)]
    _MEMORIES = [f"M{i}" for i in range(10)]
    _OUTPUTS  = [f"Q{i}" for i in range(1, 8)]
    _BAUDS    = ["9600", "19200", "38400", "57600", "115200"]

    def __init__(self, cell, parent=None):
        super().__init__(parent)
        self.setWindowTitle("Configurar Serial RX")
        layout = QVBoxLayout(self)

        form = QFormLayout()
        
        self._baud = QComboBox()
        self._baud.addItems(self._BAUDS)
        self._baud.setCurrentText("9600")
        form.addRow("Baudrate:", self._baud)

        layout.addLayout(form)

        info = QLabel("Seleccionar variables/destinos a recibir:")
        layout.addWidget(info)

        self._targets = {}
        grid = QGridLayout()
        row = 0
        
        all_targets = (
            [("V" + str(i), f"V{i}") for i in range(10)] +
            [("M" + str(i), f"M{i}") for i in range(10)] +
            [("Q" + str(i), f"Q{i}") for i in range(1, 8)]
        )
        
        for i, (label, ref) in enumerate(all_targets):
            cb = QCheckBox(label)
            self._targets[ref] = cb
            grid.addWidget(cb, row, i % 6)
            if (i + 1) % 6 == 0:
                row += 1
        
        layout.addLayout(grid)

        if cell.value:
            parts = cell.value.split("|")
            if len(parts) >= 1:
                self._baud.setCurrentText(parts[0])
            if len(parts) >= 2:
                selected = parts[1].split(",") if parts[1] else []
                for ref in selected:
                    if ref in self._targets:
                        self._targets[ref].setChecked(True)

        btns = QDialogButtonBox(QDialogButtonBox.Ok | QDialogButtonBox.Cancel)
        btns.accepted.connect(self.accept)
        btns.rejected.connect(self.reject)
        layout.addWidget(btns)

    @property
    def ref(self): return "RX"
    @property
    def value(self):
        selected = [ref for ref, cb in self._targets.items() if cb.isChecked()]
        return f"{self._baud.currentText()}|{','.join(selected)}"


class _Rs485AddrDialog(QDialog):
    _ADDRS = ["00 (Master)"] + [f"{i:02d}" for i in range(1, 10)]

    def __init__(self, cell, parent=None):
        super().__init__(parent)
        self.setWindowTitle("Configurar RS485 Dirección Propia")
        layout = QFormLayout(self)

        self._addr = QComboBox()
        self._addr.addItems(self._ADDRS)
        layout.addRow("Dirección propia:", self._addr)

        info = QLabel(
            "00 = Master (solo puede enviar solicitudes TX)\n"
            "01-09 = Slave (solo puede responder solicitudes RX)\n\n"
            "Cada equipo uPLC en la red RS485 debe tener\n"
            "una dirección única."
        )
        info.setStyleSheet("color: #555; font-size: 10px;")
        layout.addRow(info)

        if cell.value and cell.value in self._ADDRS:
            idx = self._addr.findText(cell.value)
            if idx >= 0: self._addr.setCurrentIndex(idx)

        btns = QDialogButtonBox(QDialogButtonBox.Ok | QDialogButtonBox.Cancel)
        btns.accepted.connect(self.accept)
        btns.rejected.connect(self.reject)
        layout.addRow(btns)

    @property
    def ref(self): return "RS485"
    @property
    def value(self): return self._addr.currentText()


class _Rs485TxDialog(QDialog):
    _ADDRS  = [f"{i:02d}" for i in range(1, 10)]
    _TAGS   = [chr(ord('A') + i) for i in range(26)]
    _VARS   = [f"V{i}" for i in range(10)] + [f"M{i}" for i in range(10)] + [f"Q{i}" for i in range(1, 8)]

    def __init__(self, cell, parent=None):
        super().__init__(parent)
        self.setWindowTitle("Configurar RS485 TX (Master)")
        layout = QFormLayout(self)

        self._addr = QComboBox()
        self._addr.addItems(self._ADDRS)
        self._tag = QComboBox()
        self._tag.addItems(self._TAGS)
        self._dest = QComboBox()
        self._dest.addItems(self._VARS)

        if cell.value:
            parts = cell.value.split(",")
            if len(parts) > 0:
                idx = self._addr.findText(parts[0])
                if idx >= 0: self._addr.setCurrentIndex(idx)
            if len(parts) > 1:
                idx = self._tag.findText(parts[1].upper())
                if idx >= 0: self._tag.setCurrentIndex(idx)
            if len(parts) > 2:
                idx = self._dest.findText(parts[2])
                if idx >= 0: self._dest.setCurrentIndex(idx)

        layout.addRow("Esclavo destino:", self._addr)
        layout.addRow("Tag letra (A-Z):", self._tag)
        layout.addRow("Guardar en:", self._dest)

        info = QLabel("Solicita un dato al esclavo y guarda la respuesta en la variable indicada.")
        info.setStyleSheet("color: #555; font-size: 10px;")
        layout.addRow(info)

        btns = QDialogButtonBox(QDialogButtonBox.Ok | QDialogButtonBox.Cancel)
        btns.accepted.connect(self.accept)
        btns.rejected.connect(self.reject)
        layout.addRow(btns)

    @property
    def ref(self): return "R"
    @property
    def value(self):
        return f"{self._addr.currentText()},{self._tag.currentText()},{self._dest.currentText()}"


class _Rs485RxDialog(QDialog):
    _TAGS  = [chr(ord('A') + i) for i in range(26)]
    _VARS  = [f"V{i}" for i in range(10)] + [f"M{i}" for i in range(10)] + [f"Q{i}" for i in range(1, 8)] + [f"I{i}" for i in range(1, 7)] + [f"C{i}" for i in range(10)] + ["A0", "A1"]

    def __init__(self, cell, parent=None):
        super().__init__(parent)
        self.setWindowTitle("Configurar RS485 RX (Slave)")
        layout = QVBoxLayout(self)

        info = QLabel("Mapear tag letra → variable a enviar (usa dir. global RS485_ADDR):")
        layout.addWidget(info)

        self._mappings = {}
        grid = QGridLayout()
        for i, tag in enumerate(self._TAGS[:10]):
            row, col = divmod(i, 2)
            cb = QComboBox()
            cb.addItems(self._VARS)
            cb.setCurrentText(f"V{i}")
            self._mappings[tag] = cb
            grid.addWidget(QLabel(f"  {tag}:"), row, col * 2)
            grid.addWidget(cb, row, col * 2 + 1)
        layout.addLayout(grid)

        if cell.value:
            for p in cell.value.split(","):
                if "=" in p:
                    tag, var = p.split("=", 1)
                    tag = tag.strip().upper()
                    var = var.strip()
                    if tag in self._mappings:
                        idx = self._mappings[tag].findText(var)
                        if idx >= 0: self._mappings[tag].setCurrentIndex(idx)

        btns = QDialogButtonBox(QDialogButtonBox.Ok | QDialogButtonBox.Cancel)
        btns.accepted.connect(self.accept)
        btns.rejected.connect(self.reject)
        layout.addWidget(btns)

    @property
    def ref(self): return "R"
    @property
    def value(self):
        parts = []
        for tag, cb in self._mappings.items():
            parts.append(f"{tag}={cb.currentText()}")
        return ",".join(parts)


class _SignalLampDialog(QDialog):
    _OUTPUTS = [f"Q{i}" for i in range(1, 8)]
    _MEMORIES = [f"M{i}" for i in range(10)]
    _REFS = _OUTPUTS + _MEMORIES

    def __init__(self, cell, parent=None):
        super().__init__(parent)
        self.setWindowTitle("Configurar Señalización")
        layout = QFormLayout(self)

        self._output = QComboBox()
        self._output.addItems(self._REFS)
        if cell.ref and cell.ref in self._REFS:
            idx = self._output.findText(cell.ref)
            if idx >= 0: self._output.setCurrentIndex(idx)

        self._on_time = QSpinBox()
        self._on_time.setRange(50, 10000)
        self._on_time.setSuffix(" ms")
        self._on_time.setValue(500)

        self._off_time = QSpinBox()
        self._off_time.setRange(50, 10000)
        self._off_time.setSuffix(" ms")
        self._off_time.setValue(500)

        if cell.value:
            parts = cell.value.split(",")
            if len(parts) >= 1 and parts[0].isdigit():
                self._on_time.setValue(int(parts[0]))
            if len(parts) >= 2 and parts[1].isdigit():
                self._off_time.setValue(int(parts[1]))

        layout.addRow("Salida:", self._output)
        layout.addRow("Tiempo encendido:", self._on_time)
        layout.addRow("Tiempo apagado:", self._off_time)

        info = QLabel(
            "La salida parpadea mientras la condición del escalón esté activa.\n"
            "Ej: 900 ms on / 900 ms off → parpadeo 50% cada 0.9 segundos."
        )
        info.setStyleSheet("color: #555; font-size: 10px;")
        layout.addRow(info)

        btns = QDialogButtonBox(QDialogButtonBox.Ok | QDialogButtonBox.Cancel)
        btns.accepted.connect(self.accept)
        btns.rejected.connect(self.reject)
        layout.addRow(btns)

    @property
    def ref(self): return self._output.currentText()
    @property
    def value(self):
        return f"{self._on_time.value()},{self._off_time.value()}"


# ──────────────────────────────────────────────────────────────────
class LadderWidget(QWidget):
    """
    Widget central del diagrama Ladder.
    Maneja dibujo, hit-testing e interacción con el modelo.
    """
    model_changed = pyqtSignal()

    F_SMALL = QFont("Arial", 8)
    F_BOLD  = QFont("Arial", 9, QFont.Bold)
    F_LABEL = QFont("Arial", 10, QFont.Bold)
    F_CMT   = QFont("Arial", 8, QFont.StyleItalic)

    def __init__(self, model: LadderModel, parent=None):
        super().__init__(parent)
        self.model         = model
        self._active_tool  = ""
        self._rung_tops    = []   # se actualiza en _compute_layout()
        self._sel          = None
        self._hover        = None
        self._add_btn_rect = QRect()
        self.setMouseTracking(True)
        self.setContextMenuPolicy(Qt.CustomContextMenu)
        self.customContextMenuRequested.connect(self._on_context_menu)

    # ── API pública ─────────────────────────────────────────────
    def set_active_tool(self, tool: str):
        self._active_tool = tool
        self._sel = None
        self.update()

    def set_model(self, model: LadderModel):
        self.model = model
        self._sel  = None
        self._refresh()

    # ── Layout ──────────────────────────────────────────────────
    def _compute_layout(self):
        self._rung_tops = []
        y = TOP_MARGIN
        for rung in self.model.rungs:
            self._rung_tops.append(y)
            y += rung.pixel_height() + RUNG_GAP
        self._canvas_h = max(y + ADD_BTN_H + 20, 200)

    def _branch_cy(self, ri: int, bi: int) -> int:
        """Y central de la rama bi del rung ri."""
        return (
            self._rung_tops[ri]
            + COMMENT_H
            + bi * CELL_H
            + CELL_H // 2
        )

    # ── Hit-test ────────────────────────────────────────────────
    def _hit_test(self, px: int, py: int):
        """
        Retorna una tupla que describe qué zona se clickeó:
          ("add_rung",  -1, -1, -1)
          ("comment",   ri, -1, -1)
          ("condition", ri, bi, col)
          ("output",    ri, -1, -1)
          None  → zona vacía entre rungs
        SIEMPRE llama _compute_layout() antes de buscar para asegurar
        que _rung_tops esté actualizado.
        """
        self._compute_layout()   # ← FIX del bug de segundo rung

        if self._add_btn_rect.contains(px, py):
            return ("add_rung", -1, -1, -1)

        for ri, rung in enumerate(self.model.rungs):
            rt = self._rung_tops[ri]
            rh = rung.pixel_height()

            if not (rt <= py < rt + rh):
                continue

            # Franja de comentario
            if py < rt + COMMENT_H:
                return ("comment", ri, -1, -1)

            # ¿Cuál branch?
            bi = (py - (rt + COMMENT_H)) // CELL_H
            if bi < 0 or bi >= len(rung.branches):
                continue

            # Zona de salida
            out_x = LEFT_MARGIN + MAX_COND * CELL_W + OUTPUT_X_OFF
            if out_x <= px < out_x + OUTPUT_W:
                return ("output", ri, -1, -1)

            # Zona de condición
            if LEFT_MARGIN <= px < LEFT_MARGIN + MAX_COND * CELL_W:
                col = (px - LEFT_MARGIN) // CELL_W
                return ("condition", ri, bi, col)

        return None

    # ── Mouse press ─────────────────────────────────────────────
    def mousePressEvent(self, event):
        if event.button() != Qt.LeftButton:
            return
        hit = self._hit_test(event.x(), event.y())
        if hit is None:
            return

        kind = hit[0]

        if kind == "add_rung":
            self.model.add_rung()
            self._refresh()
            return

        ri = hit[1]

        if kind == "comment":
            self._edit_comment(ri)
            return

        if not self._active_tool:
            # Sin herramienta → solo seleccionar
            self._sel = hit
            self.update()
            return

        # ── Herramienta activa ───────────────────────────────────

        if kind == "condition":
            bi, col = hit[2], hit[3]

            # Junction dual (OR_JCT / AND_JCT)
            if self._active_tool in (OR_JCT, AND_JCT):
                self._place_junction(ri, bi, col, self._active_tool)
                return

            # Condición simple
            if self._active_tool in USER_PLACEABLE_COND:
                cell = self.model.rungs[ri].branches[bi].cells[col]
                cell.tool  = self._active_tool
                cell.ref   = ""
                cell.value = ""
                self._sel  = hit
                self._refresh()

        elif kind == "output":
            if self._active_tool in OUTPUT_TOOLS:
                out = self.model.rungs[ri].output
                out.tool  = self._active_tool
                out.ref   = ""
                out.value = ""
                refs = VALID_REFS.get(self._active_tool, [])
                if len(refs) == 1:
                    out.ref = refs[0]
                elif self._active_tool == SIGNAL_LAMP:
                    out.ref = "Q1"
                self._sel = ("output", ri, -1, -1)
                self._refresh()

    def mouseDoubleClickEvent(self, event):
        """Doble-click → abre diálogo de configuración del bloque."""
        hit = self._hit_test(event.x(), event.y())
        if hit is None:
            return
        kind, ri = hit[0], hit[1]

        if kind == "condition":
            bi, col = hit[2], hit[3]
            cell = self.model.rungs[ri].branches[bi].cells[col]
            if cell.tool in (TON, TOFF):
                dlg = _TimerDialog(cell.tool, cell, self)
                if dlg.exec_() == QDialog.Accepted:
                    cell.ref   = dlg.ref
                    cell.value = dlg.value
                    self._refresh()
            elif cell.tool in (CTU, CTD):
                dlg = _CounterDialog(cell.tool, cell, self)
                if dlg.exec_() == QDialog.Accepted:
                    cell.ref   = dlg.ref
                    cell.value = dlg.value
                    self._refresh()
            elif cell.tool == CTR:
                dlg = _ResetDialog(cell, self)
                if dlg.exec_() == QDialog.Accepted:
                    cell.ref   = dlg.ref
                    cell.value = dlg.value
                    self._refresh()

        elif kind == "output":
            out = self.model.rungs[ri].output
            if out.is_empty():
                return
            tool = out.tool
            dlg  = None
            if tool == CTR:
                dlg = _ResetDialog(out, self)
            elif tool in (ADD, SUB, MUL, DIV):
                dlg = _MathDialog(tool, out, self)
            elif tool in (INC, DEC):
                dlg = _IncDecDialog(tool, out, self)
            elif tool == PID:
                dlg = _PIDDialog(out, self)
            elif tool == MAP:
                dlg = _MapDialog(out, self)
            elif tool == SERVO_PWM:
                dlg = _ServoDialog(out, self)
            elif tool == DISPLAY_LCD_STD:
                dlg = _LcdStdDialog(out, self)
            elif tool == DISPLAY_LCD_CUSTOM:
                dlg = _LcdCustomDialog(out, self)
            elif tool == DELAY:
                dlg = _DelayDialog(out, self)
            elif tool == PAP:
                dlg = _PapDialog(out, self)
            elif tool == RS485_ADDR:
                dlg = _Rs485AddrDialog(out, self)
            elif tool == RS485_TX:
                dlg = _Rs485TxDialog(out, self)
            elif tool == RS485_RX:
                dlg = _Rs485RxDialog(out, self)
            elif tool == SIGNAL_LAMP:
                dlg = _SignalLampDialog(out, self)
            elif tool in (TON, TOFF):
                self._edit_timer_ms(ri)
                return
            if dlg and dlg.exec_() == QDialog.Accepted:
                out.ref   = dlg.ref
                out.value = dlg.value
                self._refresh()


    def mouseMoveEvent(self, event):
        hit = self._hit_test(event.x(), event.y())
        if hit != self._hover:
            self._hover = hit
            self.update()

    # ── Lógica de junction dual ──────────────────────────────────
    def _place_junction(self, ri: int, bi: int, col: int, jct_tool: str):
        """
        Coloca OR_A/AND_A en (ri, bi, col) y OR_B/AND_B en (ri, bi+1, col).
        Si la rama bi+1 no existe, la crea automáticamente.
        """
        top_tool = OR_A  if jct_tool == OR_JCT  else AND_A
        bot_tool = OR_B  if jct_tool == OR_JCT  else AND_B

        rung = self.model.rungs[ri]

        # Asegurar que existe la rama bi+1
        if bi + 1 >= len(rung.branches):
            self.model.insert_branch_after(ri, bi)

        # Colocar mitad superior
        rung.branches[bi].cells[col].tool  = top_tool
        rung.branches[bi].cells[col].ref   = ""
        rung.branches[bi].cells[col].value = ""

        # Colocar mitad inferior
        rung.branches[bi + 1].cells[col].tool  = bot_tool
        rung.branches[bi + 1].cells[col].ref   = ""
        rung.branches[bi + 1].cells[col].value = ""

        self._sel = ("condition", ri, bi, col)
        self._refresh()

    # ── Menú contextual ─────────────────────────────────────────
    def _on_context_menu(self, pos):
        hit = self._hit_test(pos.x(), pos.y())
        if hit is None:
            return

        kind, ri = hit[0], hit[1]
        menu = QMenu(self)

        if kind == "condition":
            bi, col = hit[2], hit[3]
            cell = self.model.rungs[ri].branches[bi].cells[col]
            if not cell.is_empty() and cell.tool not in JUNCTION_TOOLS:
                if cell.tool in (TON, TOFF, CTU, CTD):
                    act_cfg = menu.addAction("⚙  Configurar...")
                    act_cfg.triggered.connect(
                        lambda checked=False, _ri=ri, _bi=bi, _col=col:
                            self._open_fb_dialog(_ri, _bi, _col)
                    )
                else:
                    self._add_ref_menu(menu, cell,
                        lambda r, _ri=ri, _bi=bi, _col=col: self._set_cond_ref(_ri, _bi, _col, r))
                    self._add_val_menu(menu, cell,
                        lambda v, _ri=ri, _bi=bi, _col=col: self._set_cond_val(_ri, _bi, _col, v))
                menu.addSeparator()
            if not cell.is_empty():
                act = menu.addAction("🗑  Borrar bloque")
                act.triggered.connect(
                    lambda checked=False, _ri=ri, _bi=bi, _col=col:
                        self._clear_cond(_ri, _bi, _col)
                )

        elif kind == "output":
            out = self.model.rungs[ri].output
            if not out.is_empty():
                if out.tool in (CTR, ADD, SUB, MUL, DIV, INC, DEC, PID, MAP,
                                SERVO_PWM, DISPLAY_LCD_CUSTOM, SERIAL_TX, SERIAL_RX):
                    act_cfg = menu.addAction("⚙  Configurar bloque...")
                    act_cfg.triggered.connect(
                        lambda checked=False, _ri=ri: self._open_out_dialog(_ri)
                    )
                elif out.tool in (TON, TOFF):
                    act = menu.addAction("⏱  Cambiar tiempo (ms)...")
                    act.triggered.connect(
                        lambda checked=False, _ri=ri: self._edit_timer_ms(_ri)
                    )
                    self._add_ref_menu(menu, out,
                        lambda r, _ri=ri: self._set_out_ref(_ri, r))
                else:
                    self._add_ref_menu(menu, out,
                        lambda r, _ri=ri: self._set_out_ref(_ri, r))
                    self._add_val_menu(menu, out,
                        lambda v, _ri=ri: self._set_out_val(_ri, v))
                menu.addSeparator()
                act = menu.addAction("🗑  Borrar salida")
                act.triggered.connect(
                    lambda checked=False, _ri=ri: self._clear_output(_ri)
                )

        elif kind == "comment":
            act = menu.addAction("✏  Editar comentario...")
            act.triggered.connect(
                lambda checked=False, _ri=ri: self._edit_comment(_ri)
            )

        # Acciones de rung siempre disponibles
        if ri >= 0:
            menu.addSeparator()
            act = menu.addAction("➕  Insertar Rung debajo")
            act.triggered.connect(
                lambda checked=False, _ri=ri: self._insert_rung(_ri)
            )
            if kind == "condition":
                bi = hit[2]
                n_branches = len(self.model.rungs[ri].branches)
                if n_branches > 1:
                    act2 = menu.addAction("➖  Eliminar esta Rama")
                    act2.triggered.connect(
                        lambda checked=False, _ri=ri, _bi=bi: self._del_branch(_ri, _bi)
                    )
            act3 = menu.addAction("🗑  Eliminar Rung")
            act3.triggered.connect(
                lambda checked=False, _ri=ri: self._del_rung(_ri)
            )

        if menu.actions():
            menu.exec_(self.mapToGlobal(pos))

    def _set_manual_value(self, cell, setter):
        """Diálogo para ingresar valor numérico libre."""
        val, ok = QInputDialog.getText(
            self, "Valor manual",
            "Ingresá el valor (constante, variable o expresión):\nEj: 255  V0  A0  (A0*500)/255",
            text=cell.value or ""
        )
        if ok and val.strip():
            setter(val.strip())


    def _open_out_dialog(self, ri):
        out = self.model.rungs[ri].output
        tool = out.tool
        if tool == CTR:
            dlg = _ResetDialog(out, self)
            if dlg.exec_() == QDialog.Accepted:
                out.ref   = dlg.ref
                out.value = dlg.value
                self._refresh()
            return
        if tool in (ADD, SUB, MUL, DIV):
            dlg = _MathDialog(tool, out, self)
        elif tool in (INC, DEC):
            dlg = _IncDecDialog(tool, out, self)
        elif tool == PID:
            dlg = _PIDDialog(out, self)
        elif tool == MAP:
            dlg = _MapDialog(out, self)
        elif tool == SERVO_PWM:
            dlg = _ServoDialog(out, self)
        elif tool == SERIAL_TX:
            dlg = _SerialTxDialog(out, self)
        elif tool == SERIAL_RX:
            dlg = _SerialRxDialog(out, self)
        elif tool == RS485_ADDR:
            dlg = _Rs485AddrDialog(out, self)
        elif tool == RS485_TX:
            dlg = _Rs485TxDialog(out, self)
        elif tool == RS485_RX:
            dlg = _Rs485RxDialog(out, self)
        elif tool == SIGNAL_LAMP:
            dlg = _SignalLampDialog(out, self)
        elif tool == DISPLAY_LCD_STD:
            dlg = _LcdStdDialog(out, self)
        elif tool == DISPLAY_LCD_CUSTOM:
            dlg = _LcdCustomDialog(out, self)
        else:
            return
        if dlg.exec_() == QDialog.Accepted:
            out.ref   = dlg.ref
            out.value = dlg.value
            self._refresh()


    def _open_fb_dialog(self, ri, bi, col):
        cell = self.model.rungs[ri].branches[bi].cells[col]
        if cell.tool in (TON, TOFF):
            dlg = _TimerDialog(cell.tool, cell, self)
        elif cell.tool in (CTU, CTD):
            dlg = _CounterDialog(cell.tool, cell, self)
        elif cell.tool == CTR:
            dlg = _ResetDialog(cell, self)
        else:
            return
        if dlg.exec_() == QDialog.Accepted:
            cell.ref   = dlg.ref
            cell.value = dlg.value
            self._refresh()


    def _add_ref_menu(self, menu: QMenu, cell: CellData, setter):
        refs = VALID_REFS.get(cell.tool, [])
        if not refs:
            return
        sub = menu.addMenu(f"Asignar Ref  [{cell.ref or '—'}]")
        for r in refs:
            act = sub.addAction(r)
            act.triggered.connect(lambda checked=False, rv=r: setter(rv))

    def _add_val_menu(self, menu: QMenu, cell: CellData, setter):
        from config.constants import CMP_GT, CMP_LT, CMP_EQ, PWM, SET_VAR, MB_SLAVE
        opts = VALUE_OPTIONS.get(cell.tool, [])
        # Herramientas con campo libre de valor numérico
        free_tools = {CMP_GT, CMP_LT, CMP_EQ, PWM, SET_VAR}
        if not opts and cell.tool not in free_tools:
            return
        sub = menu.addMenu(f"Asignar Valor  [{cell.value or '—'}]")
        for v in opts:
            act = sub.addAction(v)
            act.triggered.connect(lambda checked=False, vv=v: setter(vv))
        if cell.tool in free_tools:
            act_manual = sub.addAction("✏  Valor manual (0-65535)...")
            act_manual.triggered.connect(
                lambda checked=False: self._set_manual_value(cell, setter)
            )

    # ── Mutaciones ──────────────────────────────────────────────
    def _set_cond_ref(self, ri, bi, col, ref):
        self.model.rungs[ri].branches[bi].cells[col].ref = ref
        self._refresh()

    def _set_cond_val(self, ri, bi, col, val):
        self.model.rungs[ri].branches[bi].cells[col].value = val
        self._refresh()

    def _set_out_ref(self, ri, ref):
        self.model.rungs[ri].output.ref = ref
        self._refresh()

    def _set_out_val(self, ri, val):
        self.model.rungs[ri].output.value = val
        self._refresh()

    def _clear_cond(self, ri, bi, col):
        self.model.rungs[ri].branches[bi].cells[col] = CellData()
        self._refresh()

    def _clear_output(self, ri):
        self.model.rungs[ri].output = CellData()
        self._refresh()

    def _del_branch(self, ri, bi):
        self.model.delete_branch(ri, bi)
        self._refresh()

    def _del_rung(self, ri):
        self.model.delete_rung(ri)
        self._sel = None
        self._refresh()

    def _insert_rung(self, ri):
        self.model.insert_rung(ri)
        self._refresh()

    def _edit_comment(self, ri):
        text, ok = QInputDialog.getText(
            self, "Comentario",
            "Texto del comentario:",
            text=self.model.rungs[ri].comment,
        )
        if ok:
            self.model.rungs[ri].comment = text
            self._refresh()

    def _edit_timer_ms(self, ri):
        out = self.model.rungs[ri].output
        val, ok = QInputDialog.getInt(
            self, "Temporizador",
            "Tiempo en milisegundos:",
            value=int(out.value) if out.value else 1000,
            min=1, max=3600000,
        )
        if ok:
            out.value = str(val)
            self._refresh()

    def _refresh(self):
        self._compute_layout()
        w = max(CANVAS_W + 10, self.width())
        self.setMinimumSize(w, self._canvas_h)
        self.resize(w, self._canvas_h)
        self.update()
        self.model_changed.emit()

    # ── Pintado principal ────────────────────────────────────────
    def paintEvent(self, event):
        self._compute_layout()
        p = QPainter(self)
        p.setRenderHint(QPainter.Antialiasing, True)
        p.fillRect(self.rect(), QColor(255, 255, 255))

        if not self.model.rungs:
            self._draw_hint(p)
        else:
            for ri, rung in enumerate(self.model.rungs):
                self._draw_rung(p, ri, rung)

        self._draw_add_btn(p)

    def _draw_hint(self, p):
        p.setPen(_pen(C_GRID))
        p.setFont(QFont("Arial", 13))
        p.drawText(QRect(0, 60, CANVAS_W, 80), Qt.AlignCenter,
                   "Presioná  ＋ Agregar Rung  para comenzar")

    # ── Dibujo de un rung completo ───────────────────────────────
    def _draw_rung(self, p, ri: int, rung):
        rt       = self._rung_tops[ri]
        n_br     = len(rung.branches)
        rung_h   = rung.pixel_height()
        rail_top = rt + COMMENT_H
        rail_bot = rt + rung_h

        # Franja comentario
        cmt_r = QRect(RAIL_X, rt, RIGHT_RAIL_X - RAIL_X + 14, COMMENT_H)
        p.fillRect(cmt_r, _qc(C_COMMENT))
        p.setPen(_pen(C_GRID, 1))
        p.drawRect(cmt_r)
        p.setFont(self.F_CMT)
        p.setPen(QColor(80, 100, 60))
        cmt_txt = f"// {rung.comment}" if rung.comment else f"// Rung {ri + 1}"
        p.drawText(QRect(RAIL_X + 6, rt + 3, 600, COMMENT_H - 4), Qt.AlignVCenter, cmt_txt)

        # Carriles de potencia (izquierdo y derecho)
        p.setPen(_pen(C_RAIL, 5))
        p.drawLine(RAIL_X,      rail_top, RAIL_X,      rail_bot)
        p.drawLine(RIGHT_RAIL_X, rail_top, RIGHT_RAIL_X, rail_bot)

        # Y central de cada rama
        branch_cys = [self._branch_cy(ri, bi) for bi in range(n_br)]

        # Junción derecha — barra vertical antes de la salida
        jct_x = LEFT_MARGIN + MAX_COND * CELL_W + OUTPUT_X_OFF - 10
        if n_br > 1:
            p.setPen(_pen(C_WIRE, 2))
            p.drawLine(jct_x, branch_cys[0], jct_x, branch_cys[-1])

        # Y de la salida = centroide de todas las ramas
        out_cy = (branch_cys[0] + branch_cys[-1]) // 2

        # Dibujar cada rama
        for bi in range(n_br):
            self._draw_branch(p, ri, bi, branch_cys[bi], rung.branches[bi], jct_x)

        # Hilo junción → salida
        out_x = LEFT_MARGIN + MAX_COND * CELL_W + OUTPUT_X_OFF
        p.setPen(_pen(C_WIRE, 2))
        p.drawLine(jct_x, out_cy, out_x, out_cy)

        # Celda de salida
        is_sel = self._sel and self._sel[:2] == ("output", ri)
        is_hov = self._hover and self._hover[:2] == ("output", ri)
        self._draw_output(p, out_x, out_cy, rung.output, bool(is_sel), bool(is_hov))

    # ── Dibujo de una rama ───────────────────────────────────────
    def _draw_branch(self, p, ri, bi, by, branch, jct_x):
        # Hilo carril izq → primera celda
        p.setPen(_pen(C_WIRE, 2))
        p.drawLine(RAIL_X, by, LEFT_MARGIN, by)

        for col in range(MAX_COND):
            cx   = LEFT_MARGIN + col * CELL_W
            cell = branch.cells[col]
            is_sel = self._sel == ("condition", ri, bi, col)
            is_hov = self._hover == ("condition", ri, bi, col)
            self._draw_cond_cell(p, cx, by, cell, is_sel, is_hov)

        # Hilo última celda → junción
        p.setPen(_pen(C_WIRE, 2))
        p.drawLine(LEFT_MARGIN + MAX_COND * CELL_W, by, jct_x, by)

    # ── Dibujo de celda de condición ─────────────────────────────
    def _draw_cond_cell(self, p, cx, cy, cell: CellData, selected, hovered):
        cw = CELL_W
        ch = CELL_H
        cell_rect = QRect(cx + 2, cy - ch // 2 + 2, cw - 4, ch - 4)

        # ── Celda vacía ──────────────────────────────────────────
        if cell.is_empty():
            bg = _qc(C_EMPTY_CELL) if hovered else QColor(248, 250, 255)
            p.fillRect(cell_rect, bg)
            p.setPen(_pen(C_GRID, 1, Qt.DashLine))
            p.drawRect(cell_rect)
            p.setPen(_pen(C_WIRE, 2))
            p.drawLine(cx, cy, cx + cw, cy)
            return

        tool   = cell.tool
        mid_x  = cx + cw // 2

        # ── Junction dual: dibujado con QPainter (BUG #3 FIX) ──────
        #
        #  OR_A / AND_A  (mitad SUPERIOR)
        #  ─────────────────────────────
        #  Hilo izq → bloque con etiqueta → hilo der
        #  Línea vertical hacia abajo en el borde derecho
        #  indicando la unión con la mitad inferior
        #
        #  OR_B / AND_B  (mitad INFERIOR)
        #  ─────────────────────────────
        #  Hilo izq → hilo derecho (sin bloque)
        #  Línea vertical desde arriba en el borde derecho
        #  que se une con la mitad superior
        #
        if tool in JUNCTION_TOOLS:
            is_top = tool in (OR_A, AND_A)
            lbl    = "OR"  if tool in (OR_A, OR_B)  else "AND"
            # Colores: OR = azul oscuro, AND = verde oscuro
            c_bd   = (20, 60, 160) if tool in (OR_A, OR_B) else (0, 110, 50)
            c_bg   = (220, 228, 255) if tool in (OR_A, OR_B) else (210, 245, 220)

            # Hilo de paso horizontal completo en ambas mitades
            p.setPen(_pen(C_WIRE, 2))
            p.drawLine(cx, cy, cx + cw, cy)

            top_y  = cy - ch // 2      # y borde superior de la celda
            bot_y  = cy + ch // 2      # y borde inferior de la celda
            right_x = cx + cw - 4      # x del conector vertical derecho

            if is_top:
                # Bloque con etiqueta
                bx = cx + 4
                bw = cw - 8
                bh = 28
                by = cy - bh // 2
                p.fillRect(QRect(bx, by, bw, bh), _qc(c_bg))
                p.setPen(QPen(_qc(c_bd), 2))
                p.drawRect(QRect(bx, by, bw, bh))
                p.setFont(self.F_BOLD)
                p.setPen(_qc(c_bd))
                p.drawText(QRect(bx, by, bw, bh), Qt.AlignCenter, lbl)
                # Línea vertical descendente en el lado derecho (unión con _B)
                p.setPen(QPen(_qc(c_bd), 2))
                p.drawLine(right_x, cy + bh // 2 + 1, right_x, bot_y)
            else:
                # Línea vertical ascendente en el lado derecho (unión con _A)
                p.setPen(QPen(_qc(c_bd), 2))
                p.drawLine(right_x, top_y, right_x, cy)

            if selected:
                p.setPen(QPen(_qc(C_SELECTED), 2, Qt.DashLine))
                p.setBrush(Qt.NoBrush)
                p.drawRect(QRect(cx + 1, cy - ch // 2 + 1, cw - 2, ch - 2))
            return

        # ── Hilo de paso para bloques normales ───────────────────
        p.setPen(_pen(C_WIRE, 2))
        p.drawLine(cx, cy, cx + cw, cy)

        # ── Contacto NO ─────────────────────────────────────────
        if tool == NO:
            gap = 12
            p.setPen(QPen(_qc(C_NO_BORDER), 3))
            p.drawLine(mid_x - gap, cy - 18, mid_x - gap, cy + 18)
            p.drawLine(mid_x + gap, cy - 18, mid_x + gap, cy + 18)

        # ── Contacto NC ─────────────────────────────────────────
        elif tool == NC:
            gap = 12
            p.setPen(QPen(_qc(C_NC_BORDER), 3))
            p.drawLine(mid_x - gap, cy - 18, mid_x - gap, cy + 18)
            p.drawLine(mid_x + gap, cy - 18, mid_x + gap, cy + 18)
            p.setPen(QPen(_qc(C_NC_BORDER), 2))
            p.drawLine(mid_x - gap - 5, cy + 20, mid_x + gap + 5, cy - 20)

        # ── NO_MSTR (Relay Maestro NA) ─────────────────────────
        elif tool == NO_MSTR:
            gap = 12
            p.setPen(QPen(_qc(C_MASTER_BD), 3))
            p.drawLine(mid_x - gap, cy - 18, mid_x - gap, cy + 18)
            p.drawLine(mid_x + gap, cy - 18, mid_x + gap, cy + 18)
            p.setFont(QFont("Arial", 7, QFont.Bold))
            p.setPen(_qc(C_MASTER_BD))
            p.drawText(QRect(mid_x - 16, cy - 8, 32, 16), Qt.AlignCenter, "RM")

        # ── NC_MSTR (Relay Maestro NC) ─────────────────────────
        elif tool == NC_MSTR:
            gap = 12
            p.setPen(QPen(_qc(C_MASTER_BD), 3))
            p.drawLine(mid_x - gap, cy - 18, mid_x - gap, cy + 18)
            p.drawLine(mid_x + gap, cy - 18, mid_x + gap, cy + 18)
            p.setPen(QPen(_qc(C_MASTER_BD), 2))
            p.drawLine(mid_x - gap - 5, cy + 20, mid_x + gap + 5, cy - 20)
            p.setFont(QFont("Arial", 7, QFont.Bold))
            p.setPen(_qc(C_MASTER_BD))
            p.drawText(QRect(mid_x - 16, cy - 8, 32, 16), Qt.AlignCenter, "RM")

        # ── ADC ─────────────────────────────────────────────────
        elif tool == ADC:
            r = QRect(mid_x - 22, cy - 16, 44, 32)
            p.fillRect(r, QColor(220, 255, 220))
            p.setPen(_pen(C_ADC_BORDER, 2))
            p.drawRect(r)
            p.setFont(self.F_BOLD)
            p.setPen(_qc(C_ADC_BORDER))
            p.drawText(r, Qt.AlignCenter, "ADC")

        # ── Comparadores ────────────────────────────────────────
        elif tool in (CMP_GT, CMP_LT, CMP_EQ):
            sym = {CMP_GT: ">", CMP_LT: "<", CMP_EQ: "="}[tool]
            r = QRect(mid_x - 22, cy - 16, 44, 32)
            p.fillRect(r, QColor(255, 240, 200))
            p.setPen(_pen(C_CMP_BORDER, 2))
            p.drawRect(r)
            p.setFont(self.F_LABEL)
            p.setPen(_qc(C_CMP_BORDER))
            p.drawText(r, Qt.AlignCenter, sym)

        # ── MB_SLAVE (condición Modbus) ─────────────────────────
        elif tool == MB_SLAVE:
            r = QRect(mid_x - 22, cy - 16, 44, 32)
            p.fillRect(r, _qc(C_MB_BG))
            p.setPen(_pen(C_MB_BD, 2))
            p.drawRect(r)
            p.setFont(QFont("Arial", 8, QFont.Bold))
            p.setPen(_qc(C_MB_BD))
            p.drawText(QRect(mid_x - 22, cy - 10, 44, 12), Qt.AlignCenter, "MB")
            p.setFont(QFont("Arial", 7))
            p.drawText(QRect(mid_x - 22, cy + 2, 44, 10), Qt.AlignCenter, "==")

        # ── CTU — Contador ascendente (en condición) ────────────
        elif tool == CTU:
            r = QRect(cx + 4, cy - 20, CELL_W - 8, 40)
            p.fillRect(r, _qc(C_CTU_BG))
            p.setPen(_pen(C_CTU_BD, 2))
            p.drawRect(r)
            p.setFont(QFont("Arial", 9, QFont.Bold))
            p.setPen(_qc(C_CTU_BD))
            p.drawText(QRect(cx+4, cy-14, CELL_W-8, 14), Qt.AlignCenter, "CTU")
            p.setFont(QFont("Arial", 7))
            p.drawText(QRect(cx+4, cy+2, CELL_W-8, 12), Qt.AlignCenter, "Count Up")

        # ── CTD — Contador descendente (en condición) ───────────
        elif tool == CTD:
            r = QRect(cx + 4, cy - 20, CELL_W - 8, 40)
            p.fillRect(r, _qc(C_CTD_BG))
            p.setPen(_pen(C_CTD_BD, 2))
            p.drawRect(r)
            p.setFont(QFont("Arial", 9, QFont.Bold))
            p.setPen(_qc(C_CTD_BD))
            p.drawText(QRect(cx+4, cy-14, CELL_W-8, 14), Qt.AlignCenter, "CTD")
            p.setFont(QFont("Arial", 7))
            p.drawText(QRect(cx+4, cy+2, CELL_W-8, 12), Qt.AlignCenter, "Count Dn")

        # ── TON — Timer On-Delay (en condición) ─────────────────
        elif tool == TON:
            r = QRect(cx + 4, cy - 20, CELL_W - 8, 40)
            p.fillRect(r, _qc(C_TON_BG))
            p.setPen(_pen(C_TON_BD, 2))
            p.drawRect(r)
            p.setFont(QFont("Arial", 9, QFont.Bold))
            p.setPen(_qc(C_TON_BD))
            p.drawText(QRect(cx+4, cy-14, CELL_W-8, 14), Qt.AlignCenter, "TON")
            p.setFont(QFont("Arial", 7))
            p.drawText(QRect(cx+4, cy+2, CELL_W-8, 12), Qt.AlignCenter, "On-Delay")

        # ── TOFF — Timer Off-Delay (en condición) ────────────────
        elif tool == TOFF:
            r = QRect(cx + 4, cy - 20, CELL_W - 8, 40)
            p.fillRect(r, _qc(C_TOFF_BG))
            p.setPen(_pen(C_TOFF_BD, 2))
            p.drawRect(r)
            p.setFont(QFont("Arial", 9, QFont.Bold))
            p.setPen(_qc(C_TOFF_BD))
            p.drawText(QRect(cx+4, cy-14, CELL_W-8, 14), Qt.AlignCenter, "TOFF")
            p.setFont(QFont("Arial", 7))
            p.drawText(QRect(cx+4, cy+2, CELL_W-8, 12), Qt.AlignCenter, "Off-Delay")


        # ── CTR — Reset contador (en condición) ─────────────────
        elif tool == CTR:
            r = QRect(cx + 4, cy - 20, CELL_W - 8, 40)
            p.fillRect(r, _qc(C_CTR_BG))
            p.setPen(_pen(C_CTR_BD, 2))
            p.drawRect(r)
            p.setFont(QFont("Arial", 9, QFont.Bold))
            p.setPen(_qc(C_CTR_BD))
            p.drawText(QRect(cx+4, cy-14, CELL_W-8, 14), Qt.AlignCenter, "CTR")
            p.setFont(QFont("Arial", 7))
            p.drawText(QRect(cx+4, cy+2, CELL_W-8, 12), Qt.AlignCenter, "RESET")


        # ── Etiquetas ref / valor ────────────────────────────────
        p.setFont(self.F_SMALL)
        p.setPen(QColor(30, 30, 120))
        if cell.ref:
            p.drawText(QRect(cx, cy + 20, cw, 16), Qt.AlignCenter, cell.ref)
        if cell.value:
            p.setFont(QFont("Arial", 7))
            p.setPen(QColor(90, 60, 0))
            p.drawText(QRect(cx, cy + 33, cw, 14), Qt.AlignCenter, cell.value)

        # ── Borde selección / hover ──────────────────────────────
        sel_rect = QRect(cx + 1, cy - ch // 2 + 1, cw - 2, ch - 2)
        if selected:
            p.setPen(QPen(_qc(C_SELECTED), 2, Qt.DashLine))
            p.setBrush(Qt.NoBrush)
            p.drawRect(sel_rect)
        elif hovered:
            p.setPen(QPen(QColor(100, 149, 237), 1, Qt.DashLine))
            p.setBrush(Qt.NoBrush)
            p.drawRect(sel_rect)

    # ── Dibujo de celda de salida ────────────────────────────────
    def _draw_output(self, p, ox, cy, cell: CellData, selected, hovered):
        mid_x    = ox + OUTPUT_W // 2
        cell_rect = QRect(ox, cy - CELL_H // 2 + 2, OUTPUT_W, CELL_H - 4)

        # Placeholder vacío
        if cell.is_empty():
            p.setPen(QPen(QColor(180, 180, 200), 1, Qt.DashLine))
            p.setBrush(Qt.NoBrush)
            r = 20
            p.drawEllipse(mid_x - r, cy - r, r * 2, r * 2)
            if hovered:
                p.fillRect(cell_rect, QColor(235, 240, 255, 100))
            return

        tool = cell.tool

        if tool in (COIL, COIL_NC):
            r = 22
            p.setBrush(QBrush(_qc(C_COIL_BG)))
            p.setPen(_pen(C_COIL_BD, 2))
            p.drawEllipse(mid_x - r, cy - r, r * 2, r * 2)
            if tool == COIL_NC:
                p.setPen(_pen(C_COIL_BD, 2))
                p.drawLine(mid_x - 14, cy + 14, mid_x + 14, cy - 14)
            p.setFont(self.F_BOLD)
            p.setPen(_qc(C_COIL_BD))
            if cell.ref:
                p.drawText(QRect(ox, cy + 26, OUTPUT_W, 16), Qt.AlignCenter, cell.ref)

        elif tool == PWM:
            r = QRect(mid_x - 26, cy - 19, 52, 38)
            p.fillRect(r, _qc(C_PWM_BG))
            p.setPen(_pen(C_PWM_BD, 2))
            p.drawRect(r)
            p.setFont(self.F_BOLD)
            p.setPen(_qc(C_PWM_BD))
            p.drawText(r, Qt.AlignCenter, "PWM")
            if cell.ref:
                p.setFont(self.F_SMALL)
                p.drawText(QRect(ox, cy + 22, OUTPUT_W, 14), Qt.AlignCenter, cell.ref)
            if cell.value:
                p.setFont(QFont("Arial", 7))
                p.setPen(QColor(100, 0, 0))
                p.drawText(QRect(ox, cy + 34, OUTPUT_W, 12), Qt.AlignCenter, f"← {cell.value}")

        elif tool in (TON, TOFF):
            bg  = C_TON_BG  if tool == TON  else C_TOFF_BG
            bd  = C_TON_BD  if tool == TON  else C_TOFF_BD
            lbl = "TON"     if tool == TON  else "TOF"
            r = QRect(mid_x - 26, cy - 19, 52, 38)
            p.fillRect(r, _qc(bg))
            p.setPen(_pen(bd, 2))
            p.drawRect(r)
            p.setFont(self.F_BOLD)
            p.setPen(_qc(bd))
            p.drawText(r, Qt.AlignCenter, lbl)
            if cell.ref:
                p.setFont(self.F_SMALL)
                p.setPen(_qc(bd))
                p.drawText(QRect(ox, cy + 22, OUTPUT_W, 14), Qt.AlignCenter, cell.ref)
            if cell.value:
                p.setFont(QFont("Arial", 7))
                p.setPen(QColor(0, 100, 0))
                p.drawText(QRect(ox, cy + 34, OUTPUT_W, 12), Qt.AlignCenter, f"{cell.value} ms")

        elif tool == SET_VAR:
            r = QRect(mid_x - 26, cy - 19, 52, 38)
            p.fillRect(r, _qc(C_VAR_BG))
            p.setPen(_pen(C_VAR_BD, 2))
            p.drawRect(r)
            p.setFont(self.F_BOLD)
            p.setPen(_qc(C_VAR_BD))
            p.drawText(r, Qt.AlignCenter, "SET")
            if cell.ref:
                p.setFont(self.F_SMALL)
                p.setPen(_qc(C_VAR_BD))
                txt = f"{cell.ref}={cell.value}" if cell.value else cell.ref
                p.drawText(QRect(ox, cy + 22, OUTPUT_W, 14), Qt.AlignCenter, txt)

        elif tool in (MB_READ, MB_WRITE):
            lbl = "READ" if tool == MB_READ else "WRIT"
            r = QRect(mid_x - 26, cy - 19, 52, 38)
            p.fillRect(r, _qc(C_MB_BG))
            p.setPen(_pen(C_MB_BD, 2))
            p.drawRect(r)
            p.setFont(self.F_BOLD)
            p.setPen(_qc(C_MB_BD))
            p.drawText(QRect(mid_x - 26, cy - 12, 52, 14), Qt.AlignCenter, "MB")
            p.setFont(QFont("Arial", 7, QFont.Bold))
            p.drawText(QRect(mid_x - 26, cy + 2, 52, 12), Qt.AlignCenter, lbl)
            if cell.ref:
                p.setFont(self.F_SMALL)
                p.setPen(_qc(C_MB_BD))
                p.drawText(QRect(ox, cy + 22, OUTPUT_W, 14), Qt.AlignCenter, cell.ref)
            if cell.value:
                p.setFont(QFont("Arial", 7))
                p.setPen(QColor(120, 60, 0))
                p.drawText(QRect(ox, cy + 34, OUTPUT_W, 12), Qt.AlignCenter, f"S:{cell.value}")

        elif tool == CTR:
            r = QRect(mid_x - 28, cy - 20, 56, 40)
            p.fillRect(r, _qc(C_CTR_BG))
            p.setPen(_pen(C_CTR_BD, 2)); p.drawRect(r)
            p.setFont(QFont("Arial", 9, QFont.Bold))
            p.setPen(_qc(C_CTR_BD))
            p.drawText(QRect(mid_x-28, cy-14, 56, 14), Qt.AlignCenter, "CTR")
            p.setFont(QFont("Arial", 7))
            p.drawText(QRect(mid_x-28, cy+2, 56, 12), Qt.AlignCenter, "RESET")
            if cell.ref:
                p.setFont(QFont("Arial", 8, QFont.Bold))
                p.drawText(QRect(ox, cy+24, OUTPUT_W, 14), Qt.AlignCenter, cell.ref)


        elif tool in (ADD, SUB, MUL, DIV):
            sym  = {ADD:"+", SUB:"−", MUL:"×", DIV:"÷"}[tool]
            name = {ADD:"ADD", SUB:"SUB", MUL:"MUL", DIV:"DIV"}[tool]
            r = QRect(mid_x - 28, cy - 20, 56, 40)
            p.fillRect(r, _qc(C_MATH_BG))
            p.setPen(_pen(C_MATH_BD, 2)); p.drawRect(r)
            p.setFont(QFont("Arial", 9, QFont.Bold))
            p.setPen(_qc(C_MATH_BD))
            p.drawText(QRect(mid_x-28, cy-14, 56, 14), Qt.AlignCenter, name)
            p.setFont(QFont("Arial", 12, QFont.Bold))
            p.drawText(QRect(mid_x-28, cy+1, 56, 16), Qt.AlignCenter, sym)
            if cell.ref or cell.value:
                txt = f"{cell.ref}={cell.value}" if (cell.ref and cell.value) else (cell.ref or cell.value)
                p.setFont(QFont("Arial", 7))
                p.setPen(QColor(0,80,20))
                p.drawText(QRect(ox, cy+24, OUTPUT_W, 14), Qt.AlignCenter, txt)

        elif tool in (INC, DEC):
            sym  = "++" if tool == INC else "−−"
            name = "INC" if tool == INC else "DEC"
            r = QRect(mid_x - 28, cy - 20, 56, 40)
            p.fillRect(r, _qc(C_MATH_BG))
            p.setPen(_pen(C_MATH_BD, 2)); p.drawRect(r)
            p.setFont(QFont("Arial", 9, QFont.Bold))
            p.setPen(_qc(C_MATH_BD))
            p.drawText(QRect(mid_x-28, cy-14, 56, 14), Qt.AlignCenter, name)
            p.setFont(QFont("Arial", 11, QFont.Bold))
            p.drawText(QRect(mid_x-28, cy+1, 56, 16), Qt.AlignCenter, sym)
            if cell.ref:
                step = f"+{cell.value}" if cell.value else "+1"
                p.setFont(QFont("Arial", 7))
                p.setPen(QColor(0,80,20))
                p.drawText(QRect(ox, cy+24, OUTPUT_W, 14), Qt.AlignCenter, f"{cell.ref} {step}")

        elif tool == PID:
            r = QRect(mid_x - 28, cy - 20, 56, 40)
            p.fillRect(r, _qc(C_PID_BG))
            p.setPen(_pen(C_PID_BD, 2)); p.drawRect(r)
            p.setFont(QFont("Arial", 9, QFont.Bold))
            p.setPen(_qc(C_PID_BD))
            p.drawText(QRect(mid_x-28, cy-14, 56, 14), Qt.AlignCenter, "PID")
            p.setFont(QFont("Arial", 7))
            p.drawText(QRect(mid_x-28, cy+2, 56, 12), Qt.AlignCenter, "Control")
            if cell.ref:
                p.setFont(QFont("Arial", 8, QFont.Bold))
                p.setPen(_qc(C_PID_BD))
                p.drawText(QRect(ox, cy+24, OUTPUT_W, 14), Qt.AlignCenter, f"→ {cell.ref}")
            p.setFont(QFont("Arial", 6))
            p.setPen(QColor(140,0,0))
            p.drawText(QRect(ox, cy+36, OUTPUT_W, 10), Qt.AlignCenter, "⚙ dbl-click")

        elif tool == MAP:
            r = QRect(mid_x - 30, cy - 22, 60, 44)
            p.fillRect(r, _qc(C_MAP_BG))
            p.setPen(_pen(C_MAP_BD, 2)); p.drawRect(r)
            p.setFont(QFont("Arial", 9, QFont.Bold))
            p.setPen(_qc(C_MAP_BD))
            p.drawText(QRect(mid_x-30, cy-16, 60, 14), Qt.AlignCenter, "MAP")
            p.setFont(QFont("Arial", 7))
            p.drawText(QRect(mid_x-30, cy+0, 60, 12), Qt.AlignCenter, "map()")
            if cell.ref:
                p.setFont(QFont("Arial", 7, QFont.Bold))
                p.drawText(QRect(ox, cy+24, OUTPUT_W, 12), Qt.AlignCenter, f"→ {cell.ref}")
            if cell.value:
                p.setFont(QFont("Arial", 6))
                p.setPen(QColor(80,0,120))
                p.drawText(QRect(ox, cy+36, OUTPUT_W, 10), Qt.AlignCenter, "⚙ dbl-click")

        elif tool == SERVO_PWM:
            r = QRect(mid_x - 28, cy - 20, 56, 40)
            p.fillRect(r, _qc(C_SERVO_BG))
            p.setPen(_pen(C_SERVO_BD, 2)); p.drawRect(r)
            p.setFont(QFont("Arial", 9, QFont.Bold))
            p.setPen(_qc(C_SERVO_BD))
            p.drawText(QRect(mid_x-28, cy-14, 56, 14), Qt.AlignCenter, "SERVO")
            p.setFont(QFont("Arial", 7))
            pin_lbl = cell.ref if cell.ref else "PWM"
            p.drawText(QRect(mid_x-28, cy+2, 56, 12), Qt.AlignCenter, pin_lbl)
            if cell.ref:
                p.setFont(QFont("Arial", 7, QFont.Bold))
                p.setPen(_qc(C_SERVO_BD))
                p.drawText(QRect(ox, cy+24, OUTPUT_W, 12), Qt.AlignCenter, f"← {cell.ref}")
            p.setFont(QFont("Arial", 6))
            p.setPen(QColor(0,80,140))
            p.drawText(QRect(ox, cy+36, OUTPUT_W, 10), Qt.AlignCenter, "⚙ dbl-click")

        elif tool == DELAY:
            r = QRect(mid_x - 28, cy - 20, 56, 40)
            p.fillRect(r, _qc(C_DELAY_BG))
            p.setPen(_pen(C_DELAY_BD, 2)); p.drawRect(r)
            p.setFont(QFont("Arial", 9, QFont.Bold))
            p.setPen(_qc(C_DELAY_BD))
            p.drawText(QRect(mid_x-28, cy-14, 56, 14), Qt.AlignCenter, "DELAY")
            p.setFont(QFont("Arial", 7))
            p.drawText(QRect(mid_x-28, cy+2, 56, 12), Qt.AlignCenter, "Pausa")
            if cell.value:
                p.setFont(QFont("Arial", 7, QFont.Bold))
                p.setPen(_qc(C_DELAY_BD))
                p.drawText(QRect(ox, cy+24, OUTPUT_W, 12), Qt.AlignCenter, f"{cell.value}ms")
            p.setFont(QFont("Arial", 6))
            p.setPen(QColor(180, 80, 80))
            p.drawText(QRect(ox, cy+36, OUTPUT_W, 10), Qt.AlignCenter, "⚙ dbl-click")

        elif tool == PAP:
            r = QRect(mid_x - 28, cy - 20, 56, 40)
            p.fillRect(r, _qc(C_PAP_BG))
            p.setPen(_pen(C_PAP_BD, 2)); p.drawRect(r)
            p.setFont(QFont("Arial", 9, QFont.Bold))
            p.setPen(_qc(C_PAP_BD))
            p.drawText(QRect(mid_x-28, cy-14, 56, 14), Qt.AlignCenter, "PAP")
            p.setFont(QFont("Arial", 7))
            p.drawText(QRect(mid_x-28, cy+2, 56, 12), Qt.AlignCenter, "Stepper")
            if cell.value:
                parts = cell.value.split(",")
                p.setFont(QFont("Arial", 6, QFont.Bold))
                p.setPen(_qc(C_PAP_BD))
                steps_info = f"{parts[3] if len(parts) > 3 else '?'} pasos" if len(parts) > 0 else ""
                p.drawText(QRect(ox, cy+24, OUTPUT_W, 12), Qt.AlignCenter, steps_info)
            p.setFont(QFont("Arial", 6))
            p.setPen(QColor(180, 100, 0))
            p.drawText(QRect(ox, cy+36, OUTPUT_W, 10), Qt.AlignCenter, "⚙ dbl-click")

        elif tool == SERIAL_TX:
            r = QRect(mid_x - 28, cy - 20, 56, 40)
            p.fillRect(r, _qc(C_SERIAL_TX_BG))
            p.setPen(_pen(C_SERIAL_TX_BD, 2)); p.drawRect(r)
            p.setFont(QFont("Arial", 9, QFont.Bold))
            p.setPen(_qc(C_SERIAL_TX_BD))
            p.drawText(QRect(mid_x-28, cy-14, 56, 14), Qt.AlignCenter, "SERIAL")
            p.setFont(QFont("Arial", 7))
            p.drawText(QRect(mid_x-28, cy+2, 56, 12), Qt.AlignCenter, "TX")
            if cell.value:
                parts = cell.value.split("|")
                if len(parts) >= 5 and parts[4]:
                    count = len(parts[4].split(","))
                    p.setFont(QFont("Arial", 7, QFont.Bold))
                    p.setPen(_qc(C_SERIAL_TX_BD))
                    p.drawText(QRect(ox, cy+22, OUTPUT_W, 14), Qt.AlignCenter, f"{count} tags")
            p.setFont(QFont("Arial", 6))
            p.setPen(QColor(0, 100, 60))
            p.drawText(QRect(ox, cy+36, OUTPUT_W, 10), Qt.AlignCenter, "⚙ dbl-click")

        elif tool == SERIAL_RX:
            r = QRect(mid_x - 28, cy - 20, 56, 40)
            p.fillRect(r, _qc(C_SERIAL_RX_BG))
            p.setPen(_pen(C_SERIAL_RX_BD, 2)); p.drawRect(r)
            p.setFont(QFont("Arial", 9, QFont.Bold))
            p.setPen(_qc(C_SERIAL_RX_BD))
            p.drawText(QRect(mid_x-28, cy-14, 56, 14), Qt.AlignCenter, "SERIAL")
            p.setFont(QFont("Arial", 7))
            p.drawText(QRect(mid_x-28, cy+2, 56, 12), Qt.AlignCenter, "RX")
            if cell.value:
                parts = cell.value.split("|")
                if len(parts) >= 2 and parts[1]:
                    count = len(parts[1].split(","))
                    p.setFont(QFont("Arial", 7, QFont.Bold))
                    p.setPen(_qc(C_SERIAL_RX_BD))
                    p.drawText(QRect(ox, cy+22, OUTPUT_W, 14), Qt.AlignCenter, f"{count} vars")
            p.setFont(QFont("Arial", 6))
            p.setPen(QColor(0, 60, 140))
            p.drawText(QRect(ox, cy+36, OUTPUT_W, 10), Qt.AlignCenter, "⚙ dbl-click")

        elif tool == RS485_ADDR:
            r = QRect(mid_x - 28, cy - 20, 56, 40)
            p.fillRect(r, _qc(C_RS485_ADDR_BG))
            p.setPen(_pen(C_RS485_ADDR_BD, 2)); p.drawRect(r)
            p.setFont(QFont("Arial", 7, QFont.Bold))
            p.setPen(_qc(C_RS485_ADDR_BD))
            p.drawText(QRect(mid_x-28, cy-12, 56, 14), Qt.AlignCenter, "DIR")
            p.setFont(QFont("Arial", 7))
            addr = cell.value if cell.value else "00"
            p.drawText(QRect(mid_x-28, cy+2, 56, 12), Qt.AlignCenter, addr)

        elif tool == RS485_TX:
            r = QRect(mid_x - 28, cy - 20, 56, 40)
            p.fillRect(r, _qc(C_RS485_TX_BG))
            p.setPen(_pen(C_RS485_TX_BD, 2)); p.drawRect(r)
            p.setFont(QFont("Arial", 8, QFont.Bold))
            p.setPen(_qc(C_RS485_TX_BD))
            p.drawText(QRect(mid_x-28, cy-12, 56, 14), Qt.AlignCenter, "RS485")
            p.setFont(QFont("Arial", 7))
            p.drawText(QRect(mid_x-28, cy+2, 56, 12), Qt.AlignCenter, "TX")
            if cell.ref:
                p.setFont(QFont("Arial", 6))
                p.setPen(QColor(0, 60, 120))
                p.drawText(QRect(ox, cy+22, OUTPUT_W, 14), Qt.AlignCenter, f"→Slv{cell.ref}")

        elif tool == RS485_RX:
            r = QRect(mid_x - 28, cy - 20, 56, 40)
            p.fillRect(r, _qc(C_RS485_RX_BG))
            p.setPen(_pen(C_RS485_RX_BD, 2)); p.drawRect(r)
            p.setFont(QFont("Arial", 8, QFont.Bold))
            p.setPen(_qc(C_RS485_RX_BD))
            p.drawText(QRect(mid_x-28, cy-12, 56, 14), Qt.AlignCenter, "RS485")
            p.setFont(QFont("Arial", 7))
            p.drawText(QRect(mid_x-28, cy+2, 56, 12), Qt.AlignCenter, "RX")
            if cell.ref:
                p.setFont(QFont("Arial", 6))
                p.setPen(QColor(120, 60, 0))
                p.drawText(QRect(ox, cy+22, OUTPUT_W, 14), Qt.AlignCenter, f"Slv{cell.ref}")

        elif tool == SIGNAL_LAMP:
            r = QRect(mid_x - 24, cy - 18, 48, 36)
            p.fillRect(r, _qc(C_SIGNAL_BG))
            p.setPen(_pen(C_SIGNAL_BD, 2))
            p.drawRect(r)
            p.setFont(QFont("Arial", 7, QFont.Bold))
            p.setPen(_qc(C_SIGNAL_BD))
            p.drawText(QRect(mid_x - 24, cy - 12, 48, 14), Qt.AlignCenter, "SEÑAL")
            if cell.value:
                p.setFont(QFont("Arial", 6))
                p.setPen(QColor(180, 80, 0))
                p.drawText(QRect(mid_x - 24, cy + 2, 48, 12), Qt.AlignCenter, cell.value.replace(",", "/"))
            if cell.ref:
                p.setFont(QFont("Arial", 8, QFont.Bold))
                p.setPen(_qc(C_SIGNAL_BD))
                p.drawText(QRect(ox, cy + 22, OUTPUT_W, 14), Qt.AlignCenter, cell.ref)

        elif tool == DASHBOARD:
            r = QRect(mid_x - 28, cy - 20, 56, 40)
            p.fillRect(r, _qc(C_DASHBOARD_BG))
            p.setPen(_pen(C_DASHBOARD_BD, 2)); p.drawRect(r)
            p.setFont(QFont("Arial", 8, QFont.Bold))
            p.setPen(_qc(C_DASHBOARD_BD))
            p.drawText(QRect(mid_x-28, cy-12, 56, 14), Qt.AlignCenter, "SCADA")
            p.setFont(QFont("Arial", 7))
            p.drawText(QRect(mid_x-28, cy+2, 56, 12), Qt.AlignCenter, "DASHBOARD")
            p.setFont(QFont("Arial", 6))
            p.setPen(QColor(0, 30, 100))
            p.drawText(QRect(ox, cy+22, OUTPUT_W, 14), Qt.AlignCenter, "USB/Serial")

        elif tool == MASTER:
            r = QRect(mid_x - 28, cy - 20, 56, 40)
            p.fillRect(r, _qc(C_MASTER_BG))
            p.setPen(_pen(C_MASTER_BD, 2)); p.drawRect(r)
            p.setFont(QFont("Arial", 8, QFont.Bold))
            p.setPen(_qc(C_MASTER_BD))
            p.drawText(QRect(mid_x-28, cy-12, 56, 14), Qt.AlignCenter, "MASTER")
            p.setFont(QFont("Arial", 7))
            p.drawText(QRect(mid_x-28, cy+2, 56, 12), Qt.AlignCenter, "Relay")
            p.setFont(QFont("Arial", 6))
            p.setPen(QColor(0, 30, 100))
            p.drawText(QRect(ox, cy+22, OUTPUT_W, 14), Qt.AlignCenter, "Habilita todo")

        elif tool in (DISPLAY_LCD_STD, DISPLAY_LCD_CUSTOM):
            lbl = "LCD I/O" if tool == DISPLAY_LCD_STD else "LCD TXT"
            r = QRect(mid_x - 28, cy - 20, 56, 40)
            p.fillRect(r, _qc(C_DISPLAY_BG))
            p.setPen(_pen(C_DISPLAY_BD, 2)); p.drawRect(r)
            p.setFont(QFont("Arial", 9, QFont.Bold))
            p.setPen(_qc(C_DISPLAY_BD))
            p.drawText(QRect(mid_x-28, cy-14, 56, 14), Qt.AlignCenter, lbl)
            p.setFont(QFont("Arial", 7))
            p.drawText(QRect(mid_x-28, cy+2, 56, 12), Qt.AlignCenter, "20x4 I2C")
            p.setFont(QFont("Arial", 6))
            p.setPen(QColor(140,140,0))
            p.drawText(QRect(ox, cy+36, OUTPUT_W, 10), Qt.AlignCenter, "⚙ dbl-click")


        # Borde selección / hover
        sel_rect = QRect(ox + 1, cy - CELL_H // 2 + 3, OUTPUT_W - 2, CELL_H - 6)
        if selected:
            p.setPen(QPen(_qc(C_SELECTED), 2, Qt.DashLine))
            p.setBrush(Qt.NoBrush)
            p.drawRect(sel_rect)
        elif hovered:
            p.setPen(QPen(QColor(100, 149, 237), 1, Qt.DashLine))
            p.setBrush(Qt.NoBrush)
            p.drawRect(sel_rect)

    # ── Botón Agregar Rung ───────────────────────────────────────
    def _draw_add_btn(self, p):
        y = self._canvas_h - ADD_BTN_H - 8
        r = QRect(RAIL_X, y, RIGHT_RAIL_X - RAIL_X + 14, ADD_BTN_H - 4)
        self._add_btn_rect = r
        is_hov = self._hover and self._hover[0] == "add_rung"
        bg = QColor(200, 220, 255) if is_hov else _qc(C_ADDBTN_BG)
        p.fillRect(r, bg)
        p.setPen(_pen(C_RAIL, 1))
        p.drawRect(r)
        p.setFont(QFont("Arial", 11, QFont.Bold))
        p.setPen(_qc(C_RAIL))
        p.drawText(r, Qt.AlignCenter, "＋  Agregar Rung")

    def sizeHint(self):
        self._compute_layout()
        return QSize(CANVAS_W + 10, self._canvas_h)


# ──────────────────────────────────────────────────────────────────
class LadderCanvas(QScrollArea):
    """Scroll area que contiene el LadderWidget."""
    model_changed = pyqtSignal()

    def __init__(self, model: LadderModel, parent=None):
        super().__init__(parent)
        self.setWidgetResizable(True)
        self.setFrameShape(QScrollArea.StyledPanel)
        self._widget = LadderWidget(model, self)
        self._widget.model_changed.connect(self.model_changed)
        self.setWidget(self._widget)

    def set_active_tool(self, tool: str):
        self._widget.set_active_tool(tool)

    def set_model(self, model: LadderModel):
        self._widget.set_model(model)

    @property
    def model(self) -> LadderModel:
        return self._widget.model

    def add_rung(self):
        self._widget.model.add_rung()
        self._widget._refresh()
