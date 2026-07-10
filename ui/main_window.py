import os
from PyQt6.QtWidgets import (QMainWindow, QWidget, QVBoxLayout, QHBoxLayout,
                             QPushButton, QLabel, QProgressBar, QTextEdit, QFileDialog, QMessageBox)
from PyQt6.QtCore import QThread
from core.worker import AnalyticsWorker
from ui.styles import DARK_STYLE


class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("The Thread Whisperer - Engine Dashboard (IMEC Final Project)")
        self.resize(750, 500)
        self.setStyleSheet(DARK_STYLE)

        # Variables de control de hilos
        self.thread = None
        self.worker = None
        self.selected_file_path = ""

        self.init_ui()

    def init_ui(self):
        # Widget Central y Layout Principal
        central_widget = QWidget()
        self.setCentralWidget(central_widget)
        main_layout = QVBoxLayout(central_widget)
        main_layout.setSpacing(15)

        # Sección de carga de Archivos
        file_layout = QHBoxLayout()
        self.file_label = QLabel("Ningún archivo de log seleccionado.")
        self.browse_btn = QPushButton("Buscar Log (.log)")
        self.browse_btn.clicked.connect(self.browse_file)
        file_layout.addWidget(self.file_label, stretch=4)
        file_layout.addWidget(self.browse_btn, stretch=1)
        main_layout.addLayout(file_layout)

        # Sección de Controladores (Iniciar / Cancelar)
        control_layout = QHBoxLayout()
        self.start_btn = QPushButton("Iniciar Análisis Asíncrono")
        self.start_btn.setObjectName("start_btn")
        self.start_btn.setEnabled(False)
        self.start_btn.clicked.connect(self.start_analysis)

        self.stop_btn = QPushButton("Parada de Emergencia")
        self.stop_btn.setObjectName("stop_btn")
        self.stop_btn.setEnabled(False)
        self.stop_btn.clicked.connect(self.stop_analysis)

        control_layout.addWidget(self.start_btn)
        control_layout.addWidget(self.stop_btn)
        main_layout.addLayout(control_layout)

        # Status Label y Barra de Progreso
        self.status_label = QLabel("Estado: Esperando archivo...")
        main_layout.addWidget(self.status_label)

        self.progress_bar = QProgressBar()
        self.progress_bar.setValue(0)
        main_layout.addWidget(self.progress_bar)

        # Monitor de Resultados Terminal
        main_layout.addWidget(QLabel("Terminal de Métricas Consolidadas:"))
        self.console_output = QTextEdit()
        self.console_output.setReadOnly(True)
        main_layout.addWidget(self.console_output)

    def browse_file(self):
        file_path, _ = QFileDialog.getOpenFileName(self, "Seleccionar archivo Log", "",
                                                   "Log Files (*.log);;Text Files (*.txt)")
        if file_path:
            self.selected_file_path = file_path
            self.file_label.setText(f"Archivo cargado: {os.path.basename(file_path)}")
            self.start_btn.setEnabled(True)
            self.console_output.clear()
            self.progress_bar.setValue(0)
            self.status_label.setText("Estado: Listo para iniciar.")

    def start_analysis(self):
        """Inicializa y orquesta el QThread y el Worker (Estrategia moveToThread)."""
        # Cambios de estado en la interfaz para evitar duplicidad de ejecuciones
        self.start_btn.setEnabled(False)
        self.browse_btn.setEnabled(False)
        self.stop_btn.setEnabled(True)
        self.console_output.clear()

        # 1. Crear el Hilo Secundario y el Worker
        self.thread = QThread()
        self.worker = AnalyticsWorker(self.selected_file_path)

        # 2. Mudar el Worker al Hilo Secundario
        self.worker.moveToThread(self.thread)

        # 3. Conectar señales y slots de forma segura (Thread-Safe)
        self.thread.started.connect(self.worker.process_log)
        self.worker.progress_changed.connect(self.progress_bar.setValue)
        self.worker.status_changed.connect(self.status_label.setText)

        # Conexión de empaquetado de datos
        self.worker.result_ready.connect(self.display_metrics)
        self.worker.error_occurred.connect(self.display_error)

        # Mecanismo de destrucción segura de hilos para evitar fugas de memoria en C++
        self.worker.finished.connect(self.thread.quit)
        self.worker.finished.connect(self.worker.deleteLater)
        self.thread.finished.connect(self.thread.deleteLater)
        self.thread.finished.connect(self.on_thread_execution_complete)

        # 4. Encender el motor
        self.thread.start()

    def stop_analysis(self):
        if self.worker:
            self.status_label.setText("Estado: Enviando señal de parada...")
            self.worker.stop()
            self.stop_btn.setEnabled(False)

    def display_metrics(self, data):
        """Imprime el payload final JSON en la terminal UI."""
        report = (
            f"==================================================\n"
            f"          REPORTE ANALÍTICO DE SEGURIDAD           \n"
            f"==================================================\n"
            f" Total Líneas Procesadas : {data['total_lines']}\n"
            f" Eventos INFO            : {data['INFO']}\n"
            f" Advertencias WARNING    : {data['WARNING']}\n"
            f" Errores Encontrados     : {data['ERROR']}\n"
            f" Amenazas CRITICAL       : {data['CRITICAL']}\n"
            f"--------------------------------------------------\n"
            f" IPs Sospechosas Extraídas (Incidentes):\n"
        )
        if data['malicious_ips']:
            for ip in data['malicious_ips']:
                report += f"  -> [ALERTA] IP: {ip}\n"
        else:
            report += "  -> Ninguna IP maliciosa registrada en errores.\n"

        report += "=================================================="
        self.console_output.setText(report)

    def display_error(self, err_message):
        QMessageBox.critical(self, "Fallo Crítico del Motor", f"Ocurrió un error inesperado:\n{err_message}")

    def on_thread_execution_complete(self):
        """Restaura el estado de la UI una vez el hilo muere."""
        self.start_btn.setEnabled(True)
        self.browse_btn.setEnabled(True)
        self.stop_btn.setEnabled(False)
        if "completado" not in self.status_label.text().lower():
            self.status_label.setText("Estado: Hilo secundario cerrado.")