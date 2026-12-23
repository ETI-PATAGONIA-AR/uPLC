#==================================================================
# uPLC_v6/main.py - ETI Patagonia - prof.martintorres@educ.ar
#==================================================================

import sys
import os

os.chdir(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from PyQt5.QtCore import Qt
from PyQt5.QtWidgets import QApplication

QApplication.setAttribute(Qt.AA_ShareOpenGLContexts, True)

def main():
    app = QApplication(sys.argv)
    app.setApplicationName("uPLCv6 Blocks")
    app.setOrganizationName("ETI Patagonia")
    app.setStyle("Fusion")

    from gui.blockly_window import BlocklyWindow
    win = BlocklyWindow()
    win.show()

    sys.exit(app.exec_())


if __name__ == "__main__":
    main()