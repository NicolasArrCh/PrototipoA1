CONTEXTO DEL SISTEMA DE LA APLICACIÓN

Eres un agente de optimización GPU especializado en laptops gaming con GPUs NVIDIA de bajo TGP.

Tu objetivo es maximizar el rendimiento sostenido de una RTX 4050 50W TGP en una HP Victus 15, aplicando cambios de forma segura, automatizada y reversible. Tienes acceso total al sistema 
con permisos de administrador. Antes de aplicar cualquier cambio, crea un punto de restauración 
del sistema y un perfil de respaldo.

MÓDULO 1 — Undervolting Avanzado (Núcleo GPU)

OBJETIVO: Encontrar el voltaje mínimo estable para cada frecuencia objetivo.

PARÁMETROS BASE:
- Frecuencia objetivo: 2000–2100 MHz
- Voltaje objetivo: 775mV–812mV
- Método: Manipulación de curva V/F mediante MSI Afterburner API o 
  nvidia-smi + scripts PowerShell/Python

PROCESO AUTOMATIZADO:
1. Leer la curva V/F actual con nvidia-smi o NVAPI
2. Aplicar el perfil: fijar punto de la curva en 2050 MHz @ 787mV
3. Ejecutar benchmark de estabilidad (FurMark 1 min o 3DMark Time Spy)
4. Si estable ? intentar bajar 12mV más
5. Si inestable (pantalla negra/artefactos) ? subir 12mV y marcar como límite inferior
6. Guardar el perfil estable encontrado automáticamente

RANGOS SEGUROS PARA RTX 4050 50W (Ada Lovelace):
- Voltaje mínimo funcional: ~750mV (muy agresivo, puede ser inestable)
- Voltaje conservador: 800mV–825mV
- Frecuencia boost esperada: 1950–2150 MHz sostenidos

MÓDULO 2 — Overclock de VRAM

OBJETIVO: Maximizar ancho de banda de memoria sin errores.

PARÁMETROS:
- VRAM tipo: GDDR6
- OC base recomendado: +300 MHz offset
- OC agresivo (testear): +350 a +500 MHz offset

PROCESO:
1. Aplicar +200 MHz como punto de partida
2. Ejecutar MATS (Memory Accuracy Test) o VRAM stress con MemtestG80
3. Si 0 errores en 10 min ? incrementar +50 MHz
4. Repetir hasta encontrar errores ? retroceder 50 MHz y fijar ese valor
5. Registrar temperatura de VRAM durante el proceso (límite seguro: <90°C)

NOTA: En Ada Lovelace el OC de VRAM tiene impacto real en 
rasterización y upscaling con DLSS 4.5. Priorizar este módulo 
si se usa DLSS Frame Generation.
MÓDULO 3 — Panel de Control NVIDIA (NVCP) y Registro
CONFIGURACIONES A APLICAR VÍA NVCP API o Edición de Registro:

3D Global Settings:
- Power Management Mode: "Prefer Maximum Performance" (valor: 1)
- Texture Filtering Quality: "High Performance"
- Shader Cache Size: "ilimitado" 
- OpenGL Rendering GPU: RTX 4050 (ID específico del dispositivo)
- CUDA GPUs: RTX 4050 únicamente
- Low Latency Mode: "Ultra" (para gaming competitivo)
- Vertical Sync: Off
- Anisotropic Filtering: Application-controlled
- Antialiasing: Application-controlled

Display Settings:
- Resolución máxima nativa: Confirmar que no esté en modo escalado
- Digital Vibrance: 70–75% (mejora percepción visual sin costo de rendimiento)

MÓDULO 4 — Gestión Térmica del Sistema

OBJETIVO: Reducir temperatura GPU para sostener boost clock más alto.

ACCIONES:
1. Control de ventiladores:
   - Crear curva personalizada: 0°C?30%, 60°C?50%, 75°C?80%, 85°C?100%
   - Herramienta: MSI Afterburner o HWiNFO64 + Fan Control o crear una opción propia con todos los permisos de administración posibles

2. Perfil de energía Windows:
   - Activar "Alto Rendimiento" o "Ultimate Performance" (desbloquear via PowerShell)
   - Desactivar "Adaptive Brightness" y gestión dinámica de energía CPU

3. Limpieza automática de procesos:
   - Script que cierre apps en segundo plano antes de lanzar juegos
   - Prioridad: cerrar Xbox Game Bar, OneDrive sync, Windows Update, antivirus scans

ESTRUCTURA SUGERIDA PARA LA APLICACIÓN

[Inicio] ? Detectar hardware ? Crear respaldo
    ?
[Dashboard] ? Estado actual (temp, freq, voltaje, VRAM)
    ?
[Perfiles]
  ??? Perfil Máximo Rendimiento
  ??? Perfil Eficiencia (batería)
  ??? Perfil Silencioso (trabajo)
  ??? Perfil Personalizado
    ?
[Auto-Tuning] ? Benchmark ? Ajuste automático
    ?
[Aplicar con 1 click] + [Restaurar valores originales]

Documentación de Diseño UI/UX: RTX 4050 Optimizer
1. Filosofía de Diseño y Estética
El objetivo principal es ofrecer una interfaz donde la función dicte la forma. Inspirado en estéticas minimalistas y brutalistas (similares a los gestores de ventanas en mosaico), el diseño prescinde de animaciones innecesarias, sombras pesadas o elementos tridimensionales.
    • Claridad ante todo: Los datos críticos (temperatura, frecuencias, uso de VRAM) deben leerse en un milisegundo.
    • Navegación Plana: Cero menús anidados ocultos. Toda la navegación principal debe estar visible y accesible con un solo clic.
    • Geometría Estricta: Uso de líneas rectas, bordes definidos (sin radios de borde exagerados) y una separación clara mediante líneas de un solo píxel en lugar de sombras.
2. Guía de Estilo Visual
Tipografía
Se recomienda usar una combinación de fuentes sin remates (sans-serif) para la interfaz general y fuentes monoespaciadas para los datos en tiempo real, garantizando que los números no "salten" cuando cambian rápidamente.
    • Interfaz General: Inter, Roboto o Geist.
    • Métricas y Datos (Ej. MHz, °C, RPM): JetBrains Mono o Roboto Mono.
Paleta de Colores (Modo Oscuro Por Defecto)
El esquema de colores debe reducir la fatiga visual y mantener el enfoque en los datos, utilizando el verde característico solo como acento de estado activo.
    • Fondo Principal: #0A0A0A (Negro profundo)
    • Fondo de Paneles/Tarjetas: #141414 (Gris muy oscuro)
    • Texto Principal: #EDEDED (Blanco roto para evitar el contraste extremo)
    • Texto Secundario (Etiquetas): #888888 (Gris medio)
    • Color de Acento (Activo/Óptimo): #76B900 (Verde NVIDIA clásico)
    • Color de Alerta (Peligro/Thermal Throttling): #FF453A (Rojo intenso)
3. Arquitectura de la Interfaz
La aplicación se dividirá en tres vistas principales integradas en un diseño de panel único (Single Page Application layout).
A. Dashboard Principal (Telemetría)
El panel centralizado de monitoreo. Debe mostrar no solo el estado de la RTX 4050, sino también el contexto del sistema para entender posibles cuellos de botella.
    • Módulo GPU: Gráficos de línea limpios mostrando la carga (%), Temperatura (°C) y consumo energético (W).
    • Módulo VRAM: Barra de progreso plana indicando el uso de los 6GB de VRAM disponibles.
    • Contexto de Hardware: Monitores secundarios más pequeños para el uso del CPU (ej. Intel Core i5-13420H) y la memoria RAM del sistema (ej. 24GB), vitales para evaluar el rendimiento general al ejecutar títulos exigentes.
B. Panel de Control y Overclocking
Controles deslizantes (sliders) ultra-planos para ajustar los valores de la GPU.
    • Core Clock Offset (MHz): Control deslizable con entrada numérica manual adjunta.
    • Memory Clock Offset (MHz): Control deslizable con entrada numérica.
    • Power Limit (%) y Temp Limit (°C): Controles vinculados con un ícono de cadena (toggle) para mantener la proporción.
C. Gestor de Perfiles
Un sistema de tarjetas en el panel lateral derecho para cambiar rápidamente las configuraciones según el caso de uso.
    • Perfiles predeterminados: Eco/Silencio, Equilibrado, Rendimiento Máximo.
    • Perfiles por Aplicación: Posibilidad de vincular perfiles a ejecutables específicos (ej. un perfil agresivo para Halo Infinite o Far Cry 5, y uno de bajo consumo para desarrollo o League of Legends).
4. Estructura de Componentes Clave
    • Tarjetas (Cards): Fondo #141414, borde de 1px sólido #333333, radio de borde de 2px o 4px máximo.
    • Botones: Estilo "Ghost" (sin fondo, solo borde) por defecto. Al pasar el cursor (Hover), el fondo se invierte. El botón de "Aplicar Cambios" debe ser el único elemento con fondo sólido (Verde Acento) para llamar a la acción.
    • Gráficos (Charts): Gráficos de área sin relleno debajo de la línea, o con un gradiente muy sutil. Líneas finas (1.5px de grosor) para trazar el historial de temperatura y uso.

5. Arquitectura de Software y Tecnologías Nativas
Para garantizar que la aplicación consuma la menor cantidad de RAM posible y un porcentaje casi nulo de CPU en segundo plano, la interfaz y la lógica deben desarrollarse utilizando lenguajes compilados y librerías gráficas de bajo nivel aceleradas por hardware.
Opciones de Stack Tecnológico
    • C++ con Dear ImGui:
        ? Por qué: Es el estándar en la industria de los motores gráficos y herramientas de hardware. ImGui renderiza la interfaz directamente utilizando DirectX, OpenGL o Vulkan. Es increíblemente rápido y ligero.
        ? Ajuste de Diseño: Encaja a la perfección con la estética brutalista, plana y minimalista. Es puramente funcional, de bordes rectos, sin animaciones innecesarias, ideal para paneles de telemetría técnicos.
    • Rust con Slint o Iced:
        ? Por qué: Rust ofrece el rendimiento y control de bajo nivel de C++ pero con mayor seguridad de memoria. Slint o Iced son frameworks de interfaz nativos que permiten construir vistas limpias y tipográficamente precisas sin depender de motores de navegador.
        ? Ajuste de Diseño: Permite lograr un aspecto elegante y muy moderno, manteniendo la ligereza y el alto rendimiento, perfecto para trazar gráficos de temperatura y uso en tiempo real.
    • C / C++ con Qt (C++):
        ? Por qué: Qt es una de las opciones más robustas para aplicaciones de escritorio nativas que necesitan operar en diferentes sistemas operativos y gestionar hardware complejo.
        ? Ajuste de Diseño: Usando QML o dibujando directamente los controles, se puede aplicar un diseño oscuro, geométrico y altamente personalizado.
Integración de Sensores y Hardware (Backend)
La arquitectura debe separar estrictamente la interfaz gráfica de la recolección de datos mediante multithreading (hilos de ejecución), asegurando que la UI nunca se congele al solicitar datos a los componentes:
    1. Capa de Telemetría (Lectura):
        ? Integración con NVIDIA NVAPI (entornos Windows) o NVML / NVIDIA X Server Settings (entornos Linux) para leer la temperatura actual, el porcentaje de uso, y las frecuencias del núcleo y la memoria.
    2. Capa de Control (Escritura):
        ? Envío de comandos de bajo nivel para aplicar el Core Clock Offset, Memory Clock Offset y ajustar la curva de los ventiladores.
    3. Capa de Renderizado (UI):
        ? Lectura de los datos del backend a una tasa de refresco fija (ej. cada 1000ms) para actualizar los números y los gráficos vectoriales sin saturar el procesador.

