"""
Óptica Pro - Sistema de Gestión para Ópticas
Aplicación de escritorio con Python y CustomTkinter
"""

import sys
import os

# Agregar el directorio raíz al path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from modules.app import OpticaApp

if __name__ == "__main__":
    app = OpticaApp()
    app.mainloop()
