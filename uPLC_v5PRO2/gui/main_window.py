#==================================================================
# uPLC_v5PRO2/gui/main_window.py - ETI Patagonia - prof.martintorres@educ.ar
#==================================================================

import os
import subprocess
import tempfile
import serial.tools.list_ports
from PyQt5.QtWidgets import (
    QMainWindow, QWidget, QHBoxLayout, QSplitter, QTabWidget,
    QToolBar, QAction, QFileDialog, QMessageBox, QStatusBar, QInputDialog,
    QComboBox, QLabel,
)
from PyQt5.QtGui import QIcon, QKeySequence
from PyQt5.QtCore import Qt

from core.model import LadderModel
from gui.canvas import LadderCanvas
from gui.toolbox import Toolbox
from gui.sketch_dialog import SketchDialog
from gui.dashboard import DashboardPanel
from generator.sketch_builder import build_sketch
from project.project_io import save_project, load_project, project_name_from_path
from config.pins import NANO_PRO


BOARD_PROFILES = {
    'nano': {'fqbn': 'arduino:avr:nano', 'name': 'Arduino NANO'},
    'nano_old': {'fqbn': 'arduino:avr:nano:cpu=atmega328old', 'name': 'Arduino NANO (bootloader viejo)'},
}

CLI_TOOL = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'tools', 'arduino-cli.exe')
CLI_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'tools')


class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("uPLCv5PRO2 — ETI Patagonia")
        self.setGeometry(80, 60, 1280, 750)
        self._current_file = None
        self._model = LadderModel()
        self._board = 'nano'
        self._port = None

        self._build_ui()
        self._build_menus()
        self._build_toolbar()
        self._update_title()
        self._refresh_ports()

    # ─── Construcción de la interfaz ──────────────────────────────
    def _build_ui(self):
        self._central = QWidget()
        self.setCentralWidget(self._central)
        self._central_layout = QHBoxLayout(self._central)
        self._central_layout.setContentsMargins(0, 0, 0, 0)

        splitter = QSplitter(Qt.Horizontal)
        self._central_layout.addWidget(splitter)

        self._toolbox = Toolbox()
        self._toolbox.tool_selected.connect(self._on_tool_selected)
        splitter.addWidget(self._toolbox)

        self._tabs = QTabWidget()
        self._tabs.setTabPosition(QTabWidget.West)
        self._tabs.setStyleSheet("""
            QTabWidget::pane { border: 1px solid #444444; }
            QTabBar::tab {
                background: #2a2a2a;
                color: #e0e0e0;
                padding: 8px 15px;
                border-top-left-radius: 5px;
            }
            QTabBar::tab:selected { background: #3a7bd5; }
            QTabBar::tab:hover { background: #3a3a3a; }
        """)

        self._canvas = LadderCanvas(self._model)
        self._canvas.model_changed.connect(self._on_model_changed)
        self._tabs.addTab(self._canvas, "EDITOR LADDER")

        self._dashboard = DashboardPanel()
        self._tabs.addTab(self._dashboard, "DASHBOARD")

        splitter.addWidget(self._tabs)
        splitter.setSizes([200, 1000])
        splitter.setStretchFactor(1, 1)

        self._status = QStatusBar()
        self.setStatusBar(self._status)
        self._status.showMessage("Listo — seleccioná una función del panel y hacé clic en el canvas")

    # ─── Menú ─────────────────────────────────────────────────────
    def _build_menus(self):
        mb = self.menuBar()

        # Archivo
        m_file = mb.addMenu("Archivo")
        m_file.addAction("Nuevo", self._new_project, QKeySequence.New)
        m_file.addAction("Abrir...", self._open_project, QKeySequence.Open)
        m_file.addAction("Guardar", self._save_project, QKeySequence.Save)
        m_file.addAction("Guardar como...", self._save_as, QKeySequence("Ctrl+Shift+S"))
        m_file.addSeparator()
        m_file.addAction("Salir", self.close)

        # Editar
        m_edit = mb.addMenu("Editar")
        m_edit.addAction("Nombre del proyecto...", self._edit_project_name)
        m_edit.addSeparator()
        m_edit.addAction("Agregar Rung", self._add_rung, QKeySequence("Ctrl+R"))

        # Generar
        m_gen = mb.addMenu("Generar")
        m_gen.addAction("Ver Sketch Arduino", self._gen_sketch, QKeySequence("Ctrl+G"))

        # Ayuda
        m_help = mb.addMenu("Ayuda")
        m_help.addAction("Acerca de...", self._about)

    # ─── Toolbar ──────────────────────────────────────────────────
    def _build_toolbar(self):
        tb = QToolBar("Principal")
        tb.setMovable(False)
        self.addToolBar(tb)

        a_new = QAction("Nuevo", self)
        a_new.triggered.connect(self._new_project)
        tb.addAction(a_new)

        a_open = QAction("Abrir", self)
        a_open.triggered.connect(self._open_project)
        tb.addAction(a_open)

        a_save = QAction("Guardar", self)
        a_save.triggered.connect(self._save_project)
        tb.addAction(a_save)

        tb.addSeparator()

        a_rung = QAction("＋ Agregar Rung", self)
        a_rung.triggered.connect(self._add_rung)
        tb.addAction(a_rung)

        tb.addSeparator()

        a_gen = QAction("⚡ Generar Sketch", self)
        a_gen.setToolTip("Generar y ver el sketch Arduino (Ctrl+G)")
        a_gen.triggered.connect(self._gen_sketch)
        tb.addAction(a_gen)

        tb.addSeparator()

        self._board_combo = QComboBox()
        self._board_combo.addItems([BOARD_PROFILES['nano']['name'], BOARD_PROFILES['nano_old']['name']])
        self._board_combo.setCurrentIndex(0)
        self._board_combo.currentIndexChanged.connect(self._on_board_changed)
        tb.addWidget(self._board_combo)

        port_label = QLabel("Puerto:")
        port_label.setStyleSheet("color: #555; font-weight: bold;")
        tb.addWidget(port_label)
        self._port_combo = QComboBox()
        self._port_combo.setMinimumWidth(100)
        tb.addWidget(self._port_combo)

        btn_refresh = QAction("↻", self)
        btn_refresh.setToolTip("Actualizar puertos")
        btn_refresh.triggered.connect(self._refresh_ports)
        tb.addAction(btn_refresh)

        tb.addSeparator()

        a_compile = QAction("🔨 Compilar", self)
        a_compile.setToolTip("Compilar el sketch")
        a_compile.triggered.connect(self._compile_sketch)
        tb.addAction(a_compile)

        a_upload = QAction("⬆ Subir", self)
        a_upload.setToolTip("Subir el sketch al Arduino")
        a_upload.triggered.connect(self._upload_sketch)
        tb.addAction(a_upload)

    # ─── Slots ───────────────────────────────────────────────────
    def _on_tool_selected(self, tool: str):
        self._canvas.set_active_tool(tool)
        if tool:
            from config.constants import TOOL_LABELS
            self._status.showMessage(
                f"Herramienta: {TOOL_LABELS.get(tool, tool)} — "
                f"Clic en celda de condición / zona de salida para colocar"
            )
        else:
            self._status.showMessage("Modo cursor — Clic derecho sobre un bloque para asignar referencia")

    def _on_model_changed(self):
        self._update_title(modified=True)

    def _add_rung(self):
        self._canvas.add_rung()
        self._status.showMessage("Rung agregado")

    # ─── Proyecto ────────────────────────────────────────────────
    def _new_project(self):
        if not self._confirm_discard():
            return
        self._model = LadderModel()
        self._current_file = None
        self._canvas.set_model(self._model)
        self._dashboard.set_config({})
        self._update_title()
        self._status.showMessage("Proyecto nuevo creado")

    def _open_project(self):
        if not self._confirm_discard():
            return
        path, _ = QFileDialog.getOpenFileName(
            self, "Abrir proyecto", "", "Proyecto uPLC (*.uplc);;JSON (*.json)"
        )
        if not path:
            return
        m = load_project(path)
        if m is None:
            QMessageBox.critical(self, "Error", f"No se pudo cargar:\n{path}")
            return
        self._model = m
        self._current_file = path
        self._canvas.set_model(self._model)
        self._dashboard.set_config(self._model.dashboard_config)
        self._update_title()
        self._status.showMessage(f"Proyecto cargado: {path}")

    def _save_project(self):
        if not self._current_file:
            self._save_as()
            return
        self._model.dashboard_config = self._dashboard.get_config()
        ok = save_project(self._model, self._current_file)
        if ok:
            self._update_title()
            self._status.showMessage(f"Guardado: {self._current_file}")
        else:
            QMessageBox.critical(self, "Error", "No se pudo guardar el archivo.")

    def _save_as(self):
        path, _ = QFileDialog.getSaveFileName(
            self, "Guardar proyecto como", "", "Proyecto uPLC (*.uplc);;JSON (*.json)"
        )
        if not path:
            return
        if not path.endswith((".uplc", ".json")):
            path += ".uplc"
        self._model.dashboard_config = self._dashboard.get_config()
        ok = save_project(self._model, path)
        if ok:
            self._current_file = path
            self._model.project_name = project_name_from_path(path)
            self._update_title()
            self._status.showMessage(f"Guardado como: {path}")
        else:
            QMessageBox.critical(self, "Error", "No se pudo guardar el archivo.")

    def _edit_project_name(self):
        name, ok = QInputDialog.getText(
            self, "Nombre del proyecto", "Nombre:",
            text=self._model.project_name,
        )
        if ok and name.strip():
            self._model.project_name = name.strip()
            self._update_title()

    # ─── Generación de sketch ────────────────────────────────────
    def _gen_sketch(self):
        if not self._model.rungs:
            QMessageBox.information(
                self, "Sin rungs",
                "El programa no tiene rungs. Agregá al menos uno antes de generar."
            )
            return
        code = build_sketch(self._model)
        dlg = SketchDialog(code, self)
        dlg.exec_()

    # ─── Ayuda ───────────────────────────────────────────────────
    def _about(self):
        QMessageBox.about(
            self, "uPLCv5PRO2",
            "<b>uPLCv5PRO2 — Generador de Sketches Arduino Ladder</b><br>"
            "<b>+ DASHBOARD SCADA</b><br>"
            "ETI Patagonia — prof.martintorres@educ.ar<br><br>"
            "<b>Desing By:</b><br>"
            "             Tincho Torres y Tony Ferreyra - Made in Argentina<br><br>"
            "https://eti-patagonia-ar.github.io/ETI-Patagonia-ARG/<br><br>"
            "<b>Hardware:</b> Arduino NANO 328P (Perfil NANO_PRO)<br><br>"
            "<b>Entradas Digitales:</b><br>"
            "I1: D2 (INT0) | I2: D13 | I3: D14 | I4: D15<br>"
            "I5: D16 | I6: D17<br><br>"
            "<b>Salidas Digitales/PWM:</b><br>"
            "Q1: D3 (PWM) | Q2: D4 | Q3: D5 (PWM)<br>"
            "Q4: D6 (PWM) | Q5: D7 | Q6: D8 | Q7: D9 (PWM)<br><br>"
            "<b>Entradas Analógicas:</b> A0: A6 | A1: A7<br>"
            "<b>RS485:</b> RX=D10(RO), TX=D11(DI), DE/RE=D12<br><br>"
            "<b>Características:</b><br>"
            "• 4 salidas PWM (Q1, Q3, Q4, Q7)<br>"
            "• Múltiples servos simultáneos<br>"
            "• Múltiples PAP para CNC multi-eje<br>"
            "• Comunicación Serial RS232 / Modbus RS485<br>"
            "• Sistema de interrupciones (I1/D2)<br>"
            "• Bloques PID, Matemáticas, Contadores, Timers<br><br>"
            "<b>Uso rápido:</b><br>"
            "1. Seleccioná herramienta en el panel izquierdo<br>"
            "2. Clic izquierdo en celda de condición u zona de salida<br>"
            "3. Clic derecho sobre el bloque → Asignar Ref / Valor<br>"
            "4. Ctrl+G para generar el sketch"
        )

    # ─── Helpers ─────────────────────────────────────────────────
    def _update_title(self, modified=False):
        name = self._model.project_name or "Sin Nombre"
        mod  = " *" if modified else ""
        profile = getattr(self._model, "hardware_profile", NANO_PRO)
        short_profile = "PRO"
        self.setWindowTitle(f"uPLCv5PRO2 [{short_profile}] — {name}{mod}   |   ETI Patagonia")

    def closeEvent(self, event):
        if hasattr(self, '_dashboard'):
            self._dashboard.closeConnection()
        event.accept()

    def _confirm_discard(self) -> bool:
        """Retorna True si el usuario acepta descartar cambios (o no había nada)."""
        if not self._model.rungs:
            return True
        r = QMessageBox.question(
            self, "Descartar cambios",
            "¿Descartás el proyecto actual?",
            QMessageBox.Yes | QMessageBox.No,
            QMessageBox.No,
        )
        return r == QMessageBox.Yes

    # ─── Puerto serie y Refresh ────────────────────────────────────
    def _refresh_ports(self):
        self._port_combo.clear()
        ports = list(serial.tools.list_ports.comports())
        for p in ports:
            self._port_combo.addItem(p.device)
        if ports:
            self._port_combo.setCurrentIndex(0)
            self._port = ports[0].device

    def _on_board_changed(self, idx):
        keys = ['nano', 'nano_old']
        self._board = keys[idx]
        self._status.showMessage(f"Placa seleccionada: {BOARD_PROFILES[self._board]['name']}")

    # ─── Arduino CLI ──────────────────────────────────────────────
    def _find_arduino_builder(self):
        if os.path.exists(CLI_TOOL):
            return CLI_TOOL
        QMessageBox.critical(self, "Error", "No se encontró arduino-cli.exe en la carpeta tools/")
        return None

    def _compile_sketch(self):
        if not self._model.rungs:
            QMessageBox.information(self, "Sin rungs", "El programa no tiene rungs.")
            return

        code = build_sketch(self._model)
        if not code or len(code) < 50:
            QMessageBox.warning(self, "Vacío", "No hay código para compilar")
            return

        builder = self._find_arduino_builder()
        if not builder:
            return

        cli = CLI_TOOL
        fqbn = BOARD_PROFILES[self._board]['fqbn']
        build_dir = os.path.join(os.getcwd(), 'build_temp')
        sketch_name = 'uplc_compile'
        sketch_dir = os.path.join(tempfile.gettempdir(), sketch_name)
        os.makedirs(sketch_dir, exist_ok=True)
        ino_path = os.path.join(sketch_dir, f'{sketch_name}.ino')
        try:
            with open(ino_path, 'w', encoding='utf-8') as f:
                f.write(code)
        except OSError as e:
            QMessageBox.critical(self, "Error", f"No se pudo escribir el sketch:\n{e}")
            return

        cmd = [
            cli, 'compile',
            '--fqbn', fqbn,
            '--build-path', build_dir,
            '--config-dir', CLI_DIR,
            '--discovery-timeout', '1ms',
            sketch_dir,
        ]

        print(f"\n{'='*60}")
        print(f"Compilando para {self._board}...")
        print(f"  FQBN: {fqbn}")
        print(f"  Sketch: {ino_path}")
        print(f"  Build dir: {build_dir}")
        print(f"{'='*60}")

        self._status.showMessage(f"Compilando para {self._board}...")
        try:
            result = subprocess.run(cmd, capture_output=True, text=True, timeout=120)
        except subprocess.TimeoutExpired:
            print("  TIMEOUT: la compilación tardó más de 120 segundos")
            QMessageBox.critical(self, "Timeout", "La compilación tardó más de lo esperado")
            return
        except Exception as e:
            print(f"  ERROR: {e}")
            QMessageBox.critical(self, "Error", str(e))
            return

        if result.stdout:
            print(f"\n[arduino-cli stdout]\n{result.stdout}")
        if result.stderr:
            print(f"\n[arduino-cli stderr]\n{result.stderr}")

        if result.returncode == 0:
            print("  RESULTADO: Compilación exitosa")
            QMessageBox.information(self, "Éxito",
                f"Sketch compilado correctamente para:\n{BOARD_PROFILES[self._board]['name']}")
            self._status.showMessage("Compilación exitosa")
        else:
            err = result.stderr + result.stdout
            if not err:
                err = f"Error desconocido (código {result.returncode})"
            print(f"  RESULTADO: ERROR (código {result.returncode})")
            QMessageBox.critical(self, "Error de compilación",
                err[:3000] if err else "Error desconocido")
            self._status.showMessage("Error en compilación")
        print(f"{'='*60}\n")

    def _upload_sketch(self):
        if not self._model.rungs:
            QMessageBox.information(self, "Sin rungs", "El programa no tiene rungs.")
            return

        if not os.path.exists(CLI_TOOL):
            QMessageBox.critical(self, "Error", "No se encontró arduino-cli.exe en la carpeta tools/")
            return

        port = self._port_combo.currentText()
        if not port:
            QMessageBox.critical(self, "Sin puerto", "Seleccione un puerto COM")
            return

        code = build_sketch(self._model)
        if not code or len(code) < 50:
            QMessageBox.warning(self, "Vacío", "No hay código para subir")
            return

        cli = CLI_TOOL
        fqbn = BOARD_PROFILES[self._board]['fqbn']
        build_dir = os.path.join(os.getcwd(), 'build_temp')
        sketch_name = 'uplc_upload'
        sketch_dir = os.path.join(tempfile.gettempdir(), sketch_name)
        os.makedirs(sketch_dir, exist_ok=True)
        ino_path = os.path.join(sketch_dir, f'{sketch_name}.ino')
        try:
            with open(ino_path, 'w', encoding='utf-8') as f:
                f.write(code)
        except OSError as e:
            QMessageBox.critical(self, "Error", f"No se pudo escribir el sketch:\n{e}")
            return

        cmd_upload = [
            cli, 'upload',
            '--fqbn', fqbn,
            '--port', port,
            '--build-path', build_dir,
            '--config-dir', CLI_DIR,
            '--discovery-timeout', '1ms',
            sketch_dir,
        ]

        print(f"\n{'='*60}")
        print(f"Subiendo a {self._board} en {port}...")
        print(f"  FQBN: {fqbn}")
        print(f"  Sketch: {ino_path}")
        print(f"{'='*60}")

        self._status.showMessage(f"Subiendo a {self._board} en {port}...")
        try:
            result = subprocess.run(cmd_upload, capture_output=True, text=True, timeout=180)
        except subprocess.TimeoutExpired:
            print("  TIMEOUT: la subida tardó más de 180 segundos")
            QMessageBox.critical(self, "Timeout", "La subida tardó más de lo esperado")
            return
        except Exception as e:
            print(f"  ERROR: {e}")
            QMessageBox.critical(self, "Error", str(e))
            return

        if result.stdout:
            print(f"\n[arduino-cli stdout]\n{result.stdout}")
        if result.stderr:
            print(f"\n[arduino-cli stderr]\n{result.stderr}")

        if result.returncode == 0:
            print("  RESULTADO: Subida exitosa")
            QMessageBox.information(self, "Éxito",
                f"Sketch subido correctamente a {port}")
            self._status.showMessage("Subida exitosa")
        else:
            err = result.stderr or result.stdout
            if not err:
                err = f"Error desconocido (código {result.returncode})"
            print(f"  RESULTADO: ERROR (código {result.returncode})")
            QMessageBox.critical(self, "Error al subir",
                err[:3000] if err else "Error desconocido")
            self._status.showMessage("Error al subir")
        print(f"{'='*60}\n")
