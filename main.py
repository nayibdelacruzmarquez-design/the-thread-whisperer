import sys
import os
from PyQt6.QtWidgets import QApplication
from ui.main_window import MainWindow
from utils.log_generator import generate_mock_log


def main():
    # Nombre del archivo log por defecto
    default_log = "huge_fintech_audit.log"

    # Verificación preventiva: Si no existe un archivo log para probar, generamos uno automáticamente
    if not os.path.exists(default_log):
        print("Pre-requisito ausente: Detectando entorno inicial sin logs...")
        # Generamos un archivo de 80,000 líneas para asegurar una prueba sólida de asincronía
        generate_mock_log(filename=default_log, num_lines=80000)

    # Inicialización del Framework Gráfico Qt
    app = QApplication(sys.argv)

    # Instanciación y despliegue de la UI principal
    window = MainWindow()
    window.show()

    # Cierre limpio del sistema
    sys.exit(app.exec())


if __name__ == "__main__":
    main()