#==================================================================
# uPLC_v6/gui/blockly_window.py - ETI Patagonia - prof.martintorres@educ.ar
#==================================================================

import os
import json
import subprocess
import threading

from PyQt5.QtWidgets import (
    QMainWindow, QFileDialog, QMessageBox,
    QStatusBar, QComboBox, QAction, QInputDialog,
    QToolBar, QLabel,
)
import serial.tools.list_ports
from PyQt5.QtWebEngineWidgets import QWebEngineView, QWebEngineSettings
from PyQt5.QtCore import QUrl


BOARD_PROFILES = {
    'uno': {'fqbn': 'arduino:avr:uno', 'name': 'Arduino UNO'},
    'nano': {'fqbn': 'arduino:avr:nano', 'name': 'Arduino NANO'},
    'nano_old': {'fqbn': 'arduino:avr:nano:cpu=atmega328old', 'name': 'Arduino NANO (bootloader viejo)'},
}

CLI_TOOL = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'tools', 'arduino-cli.exe')
CLI_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'tools')


class BlocklyWindow(QMainWindow):
    """
    uPLCv6 Blocks — Editor visual de programacion por bloques (Blockly).
    Aplicacion standalone. Genera sketch .ino para hardware Arduino NANO.
    -Edicion especial para Educadores-
    """

    def __init__(self):
        super().__init__()
        self.setWindowTitle("uPLCv6 Blocks — ETI Patagonia — (Edicion especial para Educadores)")
        self.setGeometry(60, 40, 1400, 820)
        self._project_file = None
        self._board = 'uno'
        self._html_path = os.path.join(
            os.path.dirname(os.path.abspath(__file__)), 'blockly_editor.html'
        )
        self._build_ui()
        self._build_menus()
        self._load_editor()

    def _build_ui(self):
        self._view = QWebEngineView(self)
        self.setCentralWidget(self._view)
        settings = self._view.settings()
        settings.setAttribute(QWebEngineSettings.LocalContentCanAccessRemoteUrls, True)
        settings.setAttribute(QWebEngineSettings.JavascriptEnabled, True)
        settings.setAttribute(QWebEngineSettings.LocalStorageEnabled, True)
        self._status = QStatusBar()
        self.setStatusBar(self._status)
        self._status.showMessage("Cargando editor Blockly...")
        self._view.loadFinished.connect(self._on_load_finished)
        self._build_toolbar()

    def _build_toolbar(self):
        tb = self.addToolBar("Placa")
        self._board_combo = QComboBox()
        self._board_combo.addItems([
            BOARD_PROFILES['uno']['name'],
            BOARD_PROFILES['nano']['name'],
            BOARD_PROFILES['nano_old']['name']
        ])
        self._board_combo.setCurrentIndex(0)
        self._board_combo.currentIndexChanged.connect(self._on_board_changed)
        tb.addWidget(self._board_combo)
        
        port_label = QLabel("Puerto:")
        port_label.setStyleSheet("color: white; font-weight: bold;")
        tb.addWidget(port_label)
        self._port_combo = QComboBox()
        self._port_combo.setMinimumWidth(100)
        tb.addWidget(self._port_combo)
        self._btn_refresh = QAction("↻", self)
        self._btn_refresh.setToolTip("Actualizar puertos")
        self._btn_refresh.triggered.connect(self.do_refresh_ports)
        tb.addAction(self._btn_refresh)
        
        tb.addSeparator()
        tb.addAction("Compilar", self._compile_sketch)
        tb.addAction("Subir", self._upload_sketch)
        
        self._port_combo.show()
        self.do_refresh_ports()

    def do_refresh_ports(self):
        self._port_combo.clear()
        ports = list(serial.tools.list_ports.comports())
        for p in ports:
            self._port_combo.addItem(p.device)
        if ports:
            self._port_combo.setCurrentIndex(0)

    def _refresh_ports(self):
        self.do_refresh_ports()

    def _on_board_changed(self, idx):
        keys = ['uno', 'nano', 'nano_old']
        self._board = keys[idx]
        self._status.showMessage(f"Placa seleccionada: {BOARD_PROFILES[self._board]['name']}")

    def _build_menus(self):
        mb = self.menuBar()
        m_file = mb.addMenu("Archivo")
        m_file.addAction("Nuevo",           self._new_project)
        m_file.addAction("Abrir...",        self._open_project)
        m_file.addAction("Guardar",         self._save_project)
        m_file.addAction("Guardar como...", self._save_as)
        m_file.addSeparator()
        m_file.addAction("Generar .ino...", self._gen_ino)
        m_file.addSeparator()
        m_file.addAction("Salir", self.close)
        m_view = mb.addMenu("Vista")
        m_view.addAction("Limpiar workspace", self._clear_workspace)
        m_help = mb.addMenu("Ayuda")
        m_help.addAction("Acerca de...", self._about)

    def _load_editor(self):
        if not os.path.exists(self._html_path):
            QMessageBox.critical(self, "Error", f"No se encontro el editor:\n{self._html_path}")
            return
        self._view.setUrl(QUrl.fromLocalFile(self._html_path))

    def _on_load_finished(self, ok):
        if ok:
            self._status.showMessage("uPLCv6 Blocks listo — arrastra bloques desde el panel izquierdo")
        else:
            self._status.showMessage("Verificar conexion a internet (Blockly requiere CDN).")

    def _new_project(self):
        reply = QMessageBox.question(self, "Nuevo proyecto", "Empezar un programa nuevo?",
            QMessageBox.Yes | QMessageBox.No, QMessageBox.No)
        if reply == QMessageBox.Yes:
            self._js("clearWorkspace()")
            self._project_file = None
            self.setWindowTitle("uPLCv6 Blocks — Nuevo proyecto")
            self._status.showMessage("Nuevo proyecto")

    def _open_project(self):
        path, _ = QFileDialog.getOpenFileName(self, "Abrir proyecto", "",
            "Proyecto uPLCv6 Blocks (*.uplcj);;XML Blockly (*.xml);;Todos (*.*)")
        if not path:
            return
        try:
            with open(path, 'r', encoding='utf-8') as fh:
                raw = fh.read()
            try:
                data = json.loads(raw)
                xml = data.get('blockly_xml', raw)
            except json.JSONDecodeError:
                xml = raw
            xml_esc = xml.replace('\\', '\\\\').replace("'", "\\'").replace('\n', '\\n')
            self._js(f"loadXML('{xml_esc}')")
            self._project_file = path
            self.setWindowTitle(f"uPLCv6 Blocks — {os.path.basename(path)}")
            self._status.showMessage(f"Abierto: {path}")
        except Exception as e:
            QMessageBox.critical(self, "Error", f"No se pudo abrir:\n{e}")

    def _save_project(self):
        if not self._project_file:
            self._save_as()
            return
        self._do_save(self._project_file)

    def _save_as(self):
        path, _ = QFileDialog.getSaveFileName(self, "Guardar proyecto", "",
            "Proyecto uPLCv6 Blocks (*.uplcj)")
        if not path:
            return
        if not path.endswith('.uplcj'):
            path += '.uplcj'
        self._do_save(path)

    def _do_save(self, path):
        """Guarda en subcarpeta con el nombre del proyecto."""
        def _recv_xml(xml):
            def _recv_code(code):
                try:
                    base_dir = os.path.dirname(os.path.abspath(path))
                    proj_name = os.path.splitext(os.path.basename(path))[0]
                    proj_folder = os.path.join(base_dir, proj_name)
                    os.makedirs(proj_folder, exist_ok=True)
                    uplcj_path = os.path.join(proj_folder, f"{proj_name}.uplcj")
                    ino_path = os.path.join(proj_folder, f"{proj_name}.ino")
                    data = {'version':'6','mode':'blocks','project_name':proj_name,'blockly_xml':xml}
                    with open(uplcj_path, 'w', encoding='utf-8') as fh:
                        json.dump(data, fh, indent=2, ensure_ascii=False)
                    with open(ino_path, 'w', encoding='utf-8') as fh:
                        fh.write(code)
                    self._project_file = uplcj_path
                    self.setWindowTitle(f"uPLCv6 Blocks — {proj_name}")
                    self._status.showMessage(
                        f"Guardado en: {proj_folder}")
                except Exception as e:
                    QMessageBox.critical(self, "Error al guardar", str(e))
            self._view.page().runJavaScript("getCode()", _recv_code)
        self._view.page().runJavaScript("getXML()", _recv_xml)

    def _gen_ino(self):
        path, _ = QFileDialog.getSaveFileName(self, "Guardar sketch Arduino", "",
            "Arduino Sketch (*.ino)")
        if not path:
            return
        if not path.endswith('.ino'):
            path += '.ino'
        def _recv(code):
            try:
                with open(path, 'w', encoding='utf-8') as fh:
                    fh.write(code)
                QMessageBox.information(self, "Sketch guardado", f"Archivo .ino guardado en:\n{path}")
                self._status.showMessage(f"Sketch guardado: {path}")
            except Exception as e:
                QMessageBox.critical(self, "Error", str(e))
        self._view.page().runJavaScript("getCode()", _recv)

    def _clear_workspace(self):
        reply = QMessageBox.question(self, "Limpiar", "Borrar todos los bloques?",
            QMessageBox.Yes | QMessageBox.No, QMessageBox.No)
        if reply == QMessageBox.Yes:
            self._js("clearWorkspace()")
            self._status.showMessage("Workspace limpio")

    def _js(self, code):
        self._view.page().runJavaScript(code)

    def _about(self):
        QMessageBox.about(self, "uPLCv6 Blocks — Edicion especial para educadores —",
            "<b>uPLCv6 Blocks</b><br>"
            
            "<b>Representante Argentina:</b><br>"
            "<b>ETI Patagonia</b> — prof.martintorres@educ.ar<br><br>"
            "https://eti-patagonia-ar.github.io/ETI-Patagonia-ARG<br><br>"

            "<b>Editor de programacion visual por bloques</b><br>"
            "Para ninos a partir de 9 anos.<br>"
            "Genera codigo Arduino (.ino) para hardware uPLC v6 (Arduino UNO).<br>"
            "— Licencia Especial: Educacion —<br><br>"

            "<b>Hardware: Arduino UNO</b><br>"
            "Entradas digitales : D2-D13 (libre asignacion)<br>"
            "Salidas digitales  : D2-D13 (libre asignacion)<br>"
            "PWM                : D3, D5, D6, D9, D10, D11<br>"
            "ADC                : A0, A1, A2, A3<br>"
            "I2C (reservado)    : A4(SDA)  A5(SCL)<br>"
            "LCD 20x4 I2C 0x27 | Buzzer=D8 | Radio: RX=D10 TX=D11<br>"
            "Motor L298: IN1=D4  IN2=D7  ENA=D5(PWM)<br><br>"
"<b>Puede requier conexion a internet</b> para cargar Blockly (CDN).<br><br>"
             "Para programacion Ladder industrial usar <b>uPLC v5</b>.")

    def _find_arduino_builder(self):
        if os.path.exists(CLI_TOOL):
            return CLI_TOOL
        QMessageBox.critical(self, "Error", 
            "No se encontró arduino-cli.exe en la carpeta tools/")
        return None

    def _compile_sketch(self):
        def _recv(code):
            if not code or len(code) < 50:
                QMessageBox.warning(self, "Vacío", "No hay código para compilar")
                return
            
            builder = self._find_arduino_builder()
            if not builder:
                QMessageBox.critical(self, "Error", 
                    "No se encontró arduino-builder.exe.\n"
                    "Instale Arduino IDE 1.8.x (no el 2.x)")
                return
            
            cli = CLI_TOOL
            sketch_dir = os.path.join(os.getcwd(), 'build_temp', 'sketch_compile')
            os.makedirs(sketch_dir, exist_ok=True)
            ino_path = os.path.join(sketch_dir, 'sketch_compile.ino')
            with open(ino_path, 'w', encoding='utf-8') as f:
                f.write(code)
            
            fqbn = BOARD_PROFILES[self._board]['fqbn']
            
            cmd = [
                cli,
                'compile',
                '--fqbn', fqbn,
                '--build-path', os.path.join(os.getcwd(), 'build_temp'),
                '--config-dir', CLI_DIR,
                '--discovery-timeout', '1ms',
                sketch_dir,
            ]
            
            self._status.showMessage(f"Compilando para {self._board}...")
            try:
                result = subprocess.run(cmd, capture_output=True, text=True, timeout=120)
                if result.returncode == 0:
                    QMessageBox.information(self, "Éxito", 
                        f"Sketch compilado correctamente para:\n{BOARD_PROFILES[self._board]['name']}")
                    self._status.showMessage("Compilación exitosa")
                else:
                    err = result.stderr + result.stdout
                    QMessageBox.critical(self, "Error de compilación", 
                        err[:2000] if err else "Error desconocido")
                    self._status.showMessage("Error en compilación")
            except subprocess.TimeoutExpired:
                QMessageBox.critical(self, "Timeout", "La compilación tardó más de lo esperado")
            except Exception as e:
                QMessageBox.critical(self, "Error", str(e))
        
        self._view.page().runJavaScript("getCode()", _recv)

    def _upload_sketch(self):
        def _recv(code):
            if not code or len(code) < 50:
                QMessageBox.warning(self, "Vacío", "No hay código para subir")
                return
            
            if not os.path.exists(CLI_TOOL):
                QMessageBox.critical(self, "Error", 
                    "No se encontró arduino-cli.exe en la carpeta tools/")
                return
            
            import serial.tools.list_ports
            port = self._port_combo.currentText()
            if not port:
                QMessageBox.critical(self, "Sin puerto", 
                    "Seleccione un puerto COM")
                return
            
            cli = CLI_TOOL
            sketch_dir = os.path.join(os.getcwd(), 'build_temp', 'sketch_upload')
            os.makedirs(sketch_dir, exist_ok=True)
            ino_path = os.path.join(sketch_dir, 'sketch_upload.ino')
            with open(ino_path, 'w', encoding='utf-8') as f:
                f.write(code)
            
            fqbn = BOARD_PROFILES[self._board]['fqbn']
            
            cmd_upload = [
                cli,
                'upload',
                '--fqbn', fqbn,
                '--port', port,
                '--build-path', os.path.join(os.getcwd(), 'build_temp'),
                '--config-dir', CLI_DIR,
                '--discovery-timeout', '1ms',
                sketch_dir,
            ]
            
            self._status.showMessage(f"Subiendo a {self._board} en {port}...")
            try:
                result = subprocess.run(cmd_upload, capture_output=True, text=True, timeout=180)
                if result.returncode == 0:
                    QMessageBox.information(self, "Éxito", 
                        f"Sketch subido correctamente a {port}")
                    self._status.showMessage("Subida exitosa")
                else:
                    err = result.stderr or result.stdout
                    QMessageBox.critical(self, "Error al subir", 
                        err[:2000] if err else "Error desconocido")
                    self._status.showMessage("Error al subir")
            except subprocess.TimeoutExpired:
                QMessageBox.critical(self, "Timeout", "La subida tardó más de 3 minutos")
            except Exception as e:
                QMessageBox.critical(self, "Error", str(e))
        
        self._view.page().runJavaScript("getCode()", _recv)
