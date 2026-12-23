import sys
import os
os.environ['QT_QPA_PLATFORM'] = 'offscreen'

from PyQt5.QtWidgets import QApplication, QDialog, QFormLayout, QComboBox, QLineEdit, QLabel, QCheckBox, QSpinBox, QDialogButtonBox, QVBoxLayout, QGridLayout, QScrollArea, QWidget

# Configuracion
OUTPUT_DIR = "C:/Users/torre/Desktop/NewVERSION_uPLC/uPLC_v5PRO/assets/dialogs"
os.makedirs(OUTPUT_DIR, exist_ok=True)

# Crear aplicacion Qt
app = QApplication.instance()
if app is None:
    app = QApplication(sys.argv)

from PyQt5.QtGui import QPixmap, QPainter, QImage
from PyQt5.QtCore import Qt

def capture_dialog(title, dialog_widget, filename, size=(550, 450)):
    """Captura un dialogo como imagen"""
    dialog = QDialog()
    dialog.setWindowTitle(title)
    dialog.setLayout(QVBoxLayout())
    scroll = QScrollArea()
    scroll.setWidget(dialog_widget)
    scroll.setWidgetResizable(True)
    dialog.layout().addWidget(scroll)
    dialog.resize(*size)
    
    # Renderizar
    pixmap = QPixmap(dialog.size())
    dialog.render(pixmap)
    
    # Guardar
    filepath = os.path.join(OUTPUT_DIR, filename)
    pixmap.save(filepath)
    dialog.close()
    return filepath

# DIÁLOGO PWM
def create_pwm_dialog():
    widget = QWidget()
    layout = QFormLayout(widget)
    
    refs = ["Q1", "Q2", "Q3", "Q4", "Q5", "Q6", "Q7"]
    combo = QComboBox()
    combo.addItems(refs)
    
    values = ["A0", "A1", "V0", "V1", "V2", "V3", "V4", "V5", "V6", "V7", "V8", "V9", "Constante"]
    val_combo = QComboBox()
    val_combo.addItems(values)
    
    layout.addRow("Salida PWM:", combo)
    layout.addRow("Valor (0-255):", val_combo)
    layout.addRow(QLabel("Configura la salida PWM para controlar velocidad de motores o brillo de LEDs."))
    
    return widget

# DIALOGO SERVO
def create_servo_dialog():
    widget = QWidget()
    layout = QFormLayout(widget)
    
    pins = ["Q1", "Q3", "Q4", "Q7"]
    combo = QComboBox()
    combo.addItems(pins)
    
    min_deg = QLineEdit("0")
    max_deg = QLineEdit("180")
    
    sources = ["A0", "A1"] + ["V" + str(i) for i in range(10)]
    source = QComboBox()
    source.addItems(sources)
    
    auto_map = QCheckBox("Mapear automaticamente (0-255 -> 0-180)")
    auto_map.setChecked(True)
    
    layout.addRow("Pin PWM de salida:", combo)
    layout.addRow("Angulo minimo (grados):", min_deg)
    layout.addRow("Angulo maximo (grados):", max_deg)
    layout.addRow("Fuente (valor 0-255):", source)
    layout.addRow(auto_map)
    
    return widget

# DIALOGO PAP
def create_pap_dialog():
    widget = QWidget()
    layout = QFormLayout(widget)
    
    inputs = ["I" + str(i) for i in range(1, 7)] + ["M" + str(i) for i in range(10)]
    outputs = ["Q" + str(i) for i in range(1, 8)]
    pwm_pins = ["Q1", "Q3", "Q4", "Q7"]
    
    ena = QComboBox()
    ena.addItems(inputs)
    
    dir_ref = QComboBox()
    dir_ref.addItems(inputs)
    
    dir_out = QComboBox()
    dir_out.addItems(outputs)
    
    step_out = QComboBox()
    step_out.addItems(pwm_pins)
    
    steps_type = QComboBox()
    steps_type.addItems(["Constante", "Variable V0-V9", "Contador C0-C9"])
    
    steps_const = QLineEdit("200")
    speed = QLineEdit("500")
    
    layout.addRow("Enable (ENA):", ena)
    layout.addRow("Direccion (DIR - ref):", dir_ref)
    layout.addRow("Pin DIR (salida):", dir_out)
    layout.addRow("Pin STEP (PWM):", step_out)
    layout.addRow("Tipo de pasos:", steps_type)
    layout.addRow("Pasos (constante):", steps_const)
    layout.addRow("Velocidad (us entre pasos):", speed)
    
    return widget

# DIALOGO SERIAL TX
def create_serial_tx_dialog():
    widget = QWidget()
    layout = QVBoxLayout(widget)
    
    form = QFormLayout()
    bauds = ["9600", "19200", "38400", "57600", "115200"]
    baud = QComboBox()
    baud.addItems(bauds)
    
    refresh_type = QComboBox()
    refresh_type.addItems(["Constante (ms)", "Variable V0-V9"])
    
    refresh_const = QLineEdit("500")
    refresh_var = QComboBox()
    refresh_var.addItems(["V" + str(i) for i in range(10)])
    
    form.addRow("Baudrate:", baud)
    form.addRow("Tipo refresh:", refresh_type)
    form.addRow("Refresh (ms):", refresh_const)
    form.addRow("Refresh (variable):", refresh_var)
    layout.addLayout(form)
    
    layout.addWidget(QLabel("Seleccionar datos a enviar:"))
    
    # Tags grid
    grid = QGridLayout()
    tags = (["V" + str(i) for i in range(10)] +
            ["M" + str(i) for i in range(10)] +
            ["I" + str(i) for i in range(1, 7)] +
            ["Q" + str(i) for i in range(1, 8)] +
            ["C" + str(i) for i in range(10)] +
            ["A0", "A1"])
    
    for i, tag in enumerate(tags):
        cb = QCheckBox(tag)
        grid.addWidget(cb, i // 6, i % 6)
    
    layout.addLayout(grid)
    
    return widget

# DIALOGO SERIAL RX
def create_serial_rx_dialog():
    widget = QWidget()
    layout = QVBoxLayout(widget)
    
    form = QFormLayout()
    bauds = ["9600", "19200", "38400", "57600", "115200"]
    baud = QComboBox()
    baud.addItems(bauds)
    form.addRow("Baudrate:", baud)
    layout.addLayout(form)
    
    layout.addWidget(QLabel("Seleccionar variables/destinos a recibir:"))
    
    # Targets grid
    grid = QGridLayout()
    targets = (["V" + str(i) for i in range(10)] +
               ["M" + str(i) for i in range(10)] +
               ["Q" + str(i) for i in range(1, 8)])
    
    for i, target in enumerate(targets):
        cb = QCheckBox(target)
        grid.addWidget(cb, i // 6, i % 6)
    
    layout.addLayout(grid)
    
    return widget

# DIALOGO PID
def create_pid_dialog():
    widget = QWidget()
    layout = QFormLayout(widget)
    
    dest = QComboBox()
    dest.addItems(["V" + str(i) for i in range(10)])
    
    sp = QSpinBox()
    sp.setRange(0, 255)
    sp.setValue(128)
    
    pv = QComboBox()
    pv.addItems(["A0", "A1"] + ["V" + str(i) for i in range(10)])
    
    kp = QLineEdit("2.0")
    ki = QLineEdit("0.5")
    kd = QLineEdit("0.1")
    
    layout.addRow("Variable destino:", dest)
    layout.addRow("Setpoint (SP):", sp)
    layout.addRow("Variable proceso (PV):", pv)
    layout.addRow("Kp (Proporcional):", kp)
    layout.addRow("Ki (Integral):", ki)
    layout.addRow("Kd (Derivativo):", kd)
    
    return widget

# DIALOGO LCD CUSTOM
def create_lcd_dialog():
    widget = QWidget()
    layout = QFormLayout(widget)
    
    line1 = QLineEdit("Linea 1")
    line2 = QLineEdit("Linea 2")
    line3 = QLineEdit("Linea 3")
    line4 = QLineEdit("Linea 4")
    
    refresh = QLineEdit("250")
    
    layout.addRow("Linea 1:", line1)
    layout.addRow("Linea 2:", line2)
    layout.addRow("Linea 3:", line3)
    layout.addRow("Linea 4:", line4)
    layout.addRow("Refresh LCD (ms):", refresh)
    layout.addRow(QLabel("Usa {V0}..{V9} para variables"))
    
    return widget

# Generar todas las imagenes
dialogs = [
    ("Configurar PWM", create_pwm_dialog, "PWM_dialog.png", (450, 200)),
    ("Configurar Servo PWM", create_servo_dialog, "SERVO_PWM_dialog.png", (450, 280)),
    ("Configurar Motor PAP", create_pap_dialog, "PAP_dialog.png", (450, 350)),
    ("Configurar Serial TX", create_serial_tx_dialog, "SERIAL_TX_dialog.png", (550, 500)),
    ("Configurar Serial RX", create_serial_rx_dialog, "SERIAL_RX_dialog.png", (550, 400)),
    ("Configurar PID", create_pid_dialog, "PID_dialog.png", (450, 320)),
    ("Configurar LCD Custom", create_lcd_dialog, "LCD_CUSTOM_dialog.png", (450, 300)),
]

for title, creator, filename, size in dialogs:
    try:
        widget = creator()
        filepath = capture_dialog(title, widget, filename, size)
        print("Generado: " + filename)
    except Exception as e:
        print("Error con " + title + ": " + str(e))

print("\nDialogos guardados en: " + OUTPUT_DIR)
