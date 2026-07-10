# The Thread Whisperer: Arquitecturas de Control Reactivo y Concurrente

Este proyecto es una aplicación de escritorio de alto rendimiento desarrollada en Python utilizando el framework **PyQt6**. Su objetivo principal es demostrar la correcta implementación de la concurrencia y el procesamiento asíncrono para evitar el bloqueo del bucle de eventos principal (*Main Event Loop*) de la interfaz gráfica de usuario (GUI) ante tareas computacionalmente intensivas.

Como caso de estudio para la certificación de **IMEC**, la aplicación actúa como un **Analizador de Logs Estructurales Masivos (Big Data Log Parser)** en entornos fintech, procesando miles de líneas de auditoría, extrayendo métricas críticas e identificando IPs sospechosas en segundo plano sin degradar la experiencia de usuario.

---

## Arquitectura de Concurrencia (Thread-Safety)

La aplicación implementa el patrón de diseño moderno **Worker Object** a través de la estrategia `moveToThread` de Qt, en lugar de heredar directamente de `QThread`. 

### Flujo de Comunicación Seguro (Signals & Slots)
1. **Desacoplamiento Completo:** La clase `AnalyticsWorker` (heredera de `QObject`) contiene la lógica de negocio pura y no posee ninguna referencia a los componentes visuales de la interfaz (`MainWindow`).
2. **Conexiones Seguras:** La comunicación inter-hilos se realiza exclusivamente mediante el sistema de señales (`pyqtSignal`) de Qt utilizando conexiones en cola (`Qt::QueuedConnection`). Esto garantiza que los datos se serialicen de forma segura entre el contexto del hilo secundario y la cabina de mando en el hilo de la UI.
3. **Control de Estados Anti-Freeze:** Al iniciar el procesamiento, la UI bloquea automáticamente los disparadores para evitar condiciones de carrera o la duplicidad accidental de hilos, asegurando una latencia inferior a los **16 ms (60 FPS sostenidos)**.
4. **Ciclo de Vida Limpio:** Se utiliza el slot `deleteLater()` tanto en el Worker como en el Thread para asegurar la recolección de basura y la liberación de memoria a nivel de la capa nativa en C++.

---

## Estructura del Proyecto

El proyecto sigue una estructura modular limpia, separando la capa del motor de ejecución, la capa visual y las herramientas utilitarias:

```text
the_thread_whisperer/
│
├── core/
│   ├── __init__.py
│   └── worker.py          # Motor asíncrono (AnalyticsWorker y lógica de RegEx)
│
├── docs/
│   └── Informe_tecnico_4.7.pdf  # ¡Nuevo! Documentación oficial del proyecto
│
├── ui/
│   ├── __init__.py
│   ├── main_window.py     # Controlador y componentes de la interfaz de usuario
│   └── styles.py          # Hojas de estilo QSS (Diseño moderno en Modo Oscuro)
│
├── utils/
│   ├── __init__.py
│   └── log_generator.py   # Utilitario para simular archivos de logs masivos
│
├── main.py                # Punto de entrada principal de la aplicación
├── requirements.txt       # Declaración formal de dependencias del proyecto
└── README.md              # Documentación técnica del sistema
```
## Instsalación y ejecución
1. Clonar el repositorio
```bash 
git clone [https://github.com/tu-usuario/the_thread_whisperer.git](https://github.com/tu-usuario/the_thread_whisperer.git)
cd the_thread_whisperer
```
2. Crear y activar un entorno virtual (Recomendado)
En Windows:
```bash 
python -m venv venv
venv\Scripts\activate
```
En macOS/Linux:
```bash 
python3 -m venv venv
source venv/bin/activate
```
3. Instalar dependencias 
```bash 
pip install -r requirements.txt
```
4. Ejecución del sistema
```bash 
python main.py
```
Nota de Inicialización Automática: Si el sistema no detecta un archivo de logs en la raíz al arrancar, el módulo log_generator.py se activará automáticamente creando un archivo simulado de auditoría de 80,000 líneas (huge_fintech_audit.log) listo para ser procesado en la prueba de estrés.