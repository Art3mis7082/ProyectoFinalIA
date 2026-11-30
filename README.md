# Sistema Experto de Diagnóstico de Fallas en Hardware

Universidad Nacional Autónoma de México (UNAM) — Facultad de Ingeniería  
Inteligencia Artificial — Proyecto Final  
Dr. José Fidel Urquiza Yllescas  

Profesor: Dr. José Fidel Urquiza Yllescas

Alumnos: 
- Almaraz García Beatriz
- Castañeda Luna Valeria
- Galicia Barragan Edson
- Garrido Enriquez Omar
- Hernández Irineo Jorge Manuel
- Ordóñez Figueroa María Fernanda
- Raya Ramírez Angel Adrián


## Qué hace

Es un sistema experto basado en reglas SI-ENTONCES que ayuda a hacer un primer diagnóstico de fallas de hardware y de la fuente de alimentación de una computadora.

El usuario llena un formulario con mediciones (voltaje de la toma AC, continuidad del fusible, rieles de \+12 V, \+5 V y \+3.3 V, temperatura del CPU) y con lo que observa en el equipo (LEDs, ventiladores, video, pitidos POST, red, USB). También puede escribir observaciones en texto libre.

Con eso, el motor aplica encadenamiento hacia adelante y factores de certeza (CF) para:

- proponer los diagnósticos más probables,  
- avisar cuando los datos capturados no tienen sentido físico (por ejemplo, un riel con voltaje sin corriente en la toma),  
- sugerir qué revisar y qué precauciones tomar.

## Requisitos

- Python 3.8 o superior. Se desarrolló y probó con Python 3.14.  
- Tkinter para la interfaz gráfica. En Windows viene incluido con Python; en Ubuntu hay que instalarlo aparte.

No usa paquetes externos, solo la biblioteca estándar.

## Instalación

### 1\. Descargar el proyecto

Clonar el repositorio:

```sh
git clone https://github.com/or-fer/ProyectoFinalIA.git
cd ProyectoFinalIA
```

O bien, en la página del repositorio, usar **Code \> Download ZIP** y descomprimir la carpeta `ProyectoFinalIA-main`.

### 2\. Revisar Python

**Windows** (en CMD o PowerShell):

```sh
python --version
```

Si no está instalado, descargarlo desde [python.org/downloads](https://www.python.org/downloads/windows/). Durante la instalación, marcar la opción **Add python.exe to PATH**.

**Ubuntu**:

```sh
python3 --version
python3 -m tkinter
```

El segundo comando debe abrir una ventanita de prueba. Si marca error, instalar Tkinter:

```sh
sudo apt update
sudo apt install -y python3 python3-tk
```

Si se quiere usar Python 3.14 en lugar de la versión que trae Ubuntu:

```sh
sudo apt install -y software-properties-common
sudo add-apt-repository ppa:deadsnakes/ppa
sudo apt update
sudo apt install -y python3.14 python3.14-tk
```

## Uso

Desde la carpeta del proyecto:

```sh
python3 app.py          # interfaz gráfica
python3 demo.py         # ejemplos rápidos en terminal
python3 probar.py -v    # batería de pruebas
```

En Windows se usa `python` en vez de `python3`.

También se puede abrir la carpeta en VS Code (con la extensión de Python de Microsoft), abrir `app.py` y darle a **Run Python File**. Cualquier otro IDE funciona igual.

En la interfaz se elige la falla de la lista o se describe con texto, y luego se siguen los pasos que va pidiendo el programa.

## Estructura

```
ProyectoFinalIA/
├── app.py                    # Interfaz en Tkinter
├── gestor_sesion.py          # Estado, historial y etapa (1 a 4) de cada sesión
├── motor_inferencia.py       # Encadenamiento hacia adelante, CF y revisión de congruencia
├── base_conocimiento.json    # Hechos derivados, reglas y diagnósticos
├── normalizar.py             # Limpieza y análisis del texto libre
├── demo.py
├── probar.py
├── pruebas/
│   ├── casos_falla.py         # 20 casos base (normales, límite e incongruentes)
│   ├── casos_motor.py         # Operadores, encadenamiento, CF y errores de configuración
│   ├── casos_normalizacion.py # Variantes de escritura equivalentes
│   ├── casos_negacion.py      # Frases positivas, negadas, dudosas y contradictorias
│   ├── matriz_informacion.py  # Qué datos son medidos y cuáles categóricos
│   └── ejemplos_lenguaje.py   # Frases reconocidas y limitaciones conocidas
├── requirements.txt
└── README.md
```

`GestorSesion` guarda por separado los campos del formulario y los hechos que salen del texto libre, para que unos no se mezclen con otros antes de llegar al motor.

## Cómo funciona

1. **Normalización.** El texto se pasa a una forma estándar: acentos, mayúsculas, comas o puntos decimales y unidades. `127 V`, `127 volts` y `127 voltios` terminan siendo lo mismo.  
2. **Negación e incertidumbre.** Cada observación se marca como `confirmado`, `negado`, `dudoso` o `contradictorio`. "No hubo chispazo" se registra como `chispazo = no`, y "creo que gira" no se toma como un hecho seguro.  
3. **Inferencia.** El motor valida la base de conocimiento y dispara reglas hasta que ya no se puede derivar nada nuevo. Cuando varias reglas apoyan el mismo diagnóstico, sus CF se combinan con `CF = CF1 + CF2(1 - CF1)`.

Los porcentajes que muestra el sistema son factores de certeza, no probabilidades estadísticas.
