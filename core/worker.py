import os
import re
import time
from PyQt6.QtCore import QObject, pyqtSignal, pyqtSlot


class AnalyticsWorker(QObject):
    # Señales para comunicarse de forma segura con la UI
    progress_changed = pyqtSignal(int)  # Envía el porcentaje actual (0-100)
    result_ready = pyqtSignal(dict)  # Envía el diccionario con los resultados finales
    error_occurred = pyqtSignal(str)  # Envía el mensaje si algo falla
    status_changed = pyqtSignal(str)  # Envía actualizaciones de texto (ej: "Abriendo archivo...")
    finished = pyqtSignal()  # Avisa que el hilo terminó su ejecución

    def __init__(self, file_path):
        super().__init__()
        self.file_path = file_path
        self._is_running = True

    @pyqtSlot()
    def process_log(self):
        """Método principal que ejecutará el análisis pesado de logs."""
        try:
            if not os.path.exists(self.file_path):
                raise FileNotFoundError(f"No se encontró el archivo: {self.file_path}")

            self.status_changed.emit("Calculando tamaño del archivo...")
            # Contamos líneas totales para la barra de progreso
            with open(self.file_path, 'r', encoding='utf-8', errors='ignore') as f:
                total_lines = sum(1 for _ in f)

            if total_lines == 0:
                raise ValueError("El archivo de log está vacío.")

            self.status_changed.emit("Analizando estructura de logs...")

            # Métricas que vamos a recolectar
            metrics = {
                "INFO": 0,
                "WARNING": 0,
                "ERROR": 0,
                "CRITICAL": 0,
                "malicious_ips": set(),
                "total_lines": total_lines
            }

            # Expresiones regulares básicas para identificar niveles de log e IPs
            ip_pattern = re.compile(r'\b(?:[0-9]{1,3}\.){3}[0-9]{1,3}\b')

            with open(self.file_path, 'r', encoding='utf-8', errors='ignore') as f:
                for current_line, line in enumerate(f, 1):
                    # Control de parada de emergencia desde la UI
                    if not self._is_running:
                        self.status_changed.emit("Proceso cancelado por el usuario.")
                        break

                    # Clasificación por severidad
                    if "INFO" in line:
                        metrics["INFO"] += 1
                    elif "WARNING" in line:
                        metrics["WARNING"] += 1
                    elif "ERROR" in line:
                        metrics["ERROR"] += 1
                    elif "CRITICAL" in line:
                        metrics["CRITICAL"] += 1

                    # Detección de IPs potencialmente sospechosas (ej: si están en líneas de ERROR)
                    if "ERROR" in line or "CRITICAL" in line:
                        ips = ip_pattern.findall(line)
                        for ip in ips:
                            metrics["malicious_ips"].add(ip)

                    # Reportar progreso cada 500 líneas para no saturar el Event Loop
                    if current_line % 500 == 0 or current_line == total_lines:
                        percentage = int((current_line / total_lines) * 100)
                        self.progress_changed.emit(percentage)
                        # Un pequeño delay para simular procesamiento analítico complejo
                        time.sleep(0.001)

            if self._is_running:
                # Convertimos el set de IPs a lista para que sea serializable fácilmente
                metrics["malicious_ips"] = list(metrics["malicious_ips"])
                self.status_changed.emit("Análisis completado exitosamente.")
                self.result_ready.emit(metrics)

        except Exception as e:
            self.error_occurred.emit(str(e))
        finally:
            self.finished.emit()

    def stop(self):
        """Método seguro para detener el hilo desde el exterior."""
        self._is_running = False