import random
import time


def generate_mock_log(filename="huge_fintech_audit.log", num_lines=50000):
    """Genera un archivo de logs de prueba con datos simulados de Fintech."""
    levels = ["INFO", "INFO", "INFO", "WARNING", "ERROR", "CRITICAL"]
    ips = ["192.168.1.50", "10.0.0.15", "172.16.254.1", "185.220.101.5", "45.133.1.99"]
    messages = {
        "INFO": "User login successful.",
        "WARNING": "High latency detected on API Gateway transaction sync.",
        "ERROR": "Unauthorized access attempt on database payroll table.",
        "CRITICAL": "Buffer overflow vulnerability triggered in payment gateway integration."
    }

    print(f"Generando {num_lines} líneas de logs simulados en '{filename}'...")

    with open(filename, "w", encoding="utf-8") as f:
        for i in range(1, num_lines + 1):
            level = random.choice(levels)
            ip = random.choice(ips)
            timestamp = time.strftime("%Y-%m-%d %H:%M:%S")
            msg = messages.get(level, "Generic system event.")

            # Construimos la línea estructurada del log
            f.write(f"[{timestamp}] [{level}] [IP: {ip}] - {msg}\n")

    print("¡Archivo de log de prueba generado con éxito!")


if __name__ == "__main__":
    # Si ejecutas este archivo por separado, creará un log de prueba inmediatamente
    generate_mock_log()