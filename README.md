# Sistema Experto de Diagnóstico de Fallas en Hardware

Universidad Nacional Autónoma de México (UNAM) — Facultad de Ingeniería  
Inteligencia Artificial — Proyecto Final  
Dr. José Fidel Urquiza Yllescas  

## 1. Descripción del proyecto

Prototipo de sistema experto basado en reglas (`SI - ENTONCES`) con encadenamiento hacia adelante (*forward chaining*) y factores de certeza (CF) para asistir en el diagnóstico inicial de fallas de hardware y etapa de alimentación en equipos de cómputo.

A partir de un formulario con mediciones eléctricas básicas (toma AC, continuidad de fusible, rieles de +12 V, +5 V y +3.3 V, temperatura del CPU) y síntomas observables (LEDs, ventiladores, video, pitidos POST, red y USB), el motor infiere los diagnósticos más probables, detecta incongruencias físicas en los datos capturados y sugiere acciones de revisión y seguridad.

## 2. Estructura del proyecto

```text
DiagnosticoHardwareIA/
├── app.py                     # Interfaz gráfica en Tkinter
├── gestor_sesion.py           # Estado, historial y etapas de una sesión
├── motor_inferencia.py        # Motor de encadenamiento hacia adelante, CF y congruencia
├── base_conocimiento.json     # Hechos derivados, reglas SI-ENTONCES y diagnósticos
├── normalizar.py              # Limpieza de texto libre en observaciones
├── demo.py                    # Ejemplos rápidos ejecutables en terminal
├── probar.py                  # Batería de pruebas automáticas
├── pruebas/
│   └── casos_falla.py         # 20 casos de prueba (normales, límite e incongruentes)
├── requirements.txt
└── README.md
```

`GestorSesion` conserva los datos estructurados, los hechos extraídos de las
observaciones, el historial y la etapa actual (1 a 4). La interfaz lo utiliza
para enviar cada turno al normalizador y después al motor sin mezclar hechos
extraídos con campos estructurados.

## 3. Requisitos y ejecución

No requiere instalar paquetes externos; funciona con **Python 3.8+** y su biblioteca estándar (`tkinter`, `json`, `unicodedata`).

```bash
cd DiagnosticoHardwareIA

# Ejecutar la interfaz gráfica
python3 app.py

# Ejecutar demostración en terminal
python3 demo.py

# Correr batería de pruebas automáticas
python3 probar.py -v
```

## 4. Estado documentado de las fases 0 y 1

### Fase 0 — Separación de información

- Los datos medidos y categóricos se describen en `pruebas/matriz_informacion.py`.
- Los hechos derivados son resultados del encadenamiento y no datos capturados.
- `pruebas/casos_falla.py` conserva la línea base de 20 casos históricos.
- `pruebas/ejemplos_lenguaje.py` registra frases humanas reconocidas y limitaciones conocidas.
- `probar.py` valida el contrato de información y conserva los casos existentes.

Esta fase no amplía la base de conocimiento ni agrega comprensión real de conversaciones.

### Fase 1 — Formalización del motor SI-ENTONCES

- `motor_inferencia.py` valida la estructura de `base_conocimiento.json`.
- Las reglas pueden derivar hechos o producir diagnósticos.
- El proceso continúa hasta que ninguna regla nueva pueda dispararse.
- Las reglas que apoyan un diagnóstico combinan sus factores de certeza.
- `pruebas/casos_motor.py` verifica operadores, encadenamiento, CF y errores de configuración.

Esta fase no cambia las reglas de `base_conocimiento.json`, no interpreta negaciones
ni extrae mediciones de texto libre. Los límites se conservarán como pruebas de deuda
hasta la siguiente fase.

## 5. Plan completo de desarrollo por fases

Las fases siguientes deben implementarse en orden. Cada fase debe conservar aprobada
la batería anterior antes de comenzar la siguiente. No se debe robustecer la base de
conocimiento ni modificar reglas existentes antes de completar las fases 2 a 4.

### Fase 2 — Normalización humana

**Objetivo:** convertir lenguaje cotidiano en texto estándar que pueda analizarse de forma determinista.


- Ampliar `normalizar.py`.
- Convertir mayúsculas, minúsculas y acentos de forma controlada.
- Normalizar puntos y comas decimales.
- Expandir abreviaturas habituales de medición.
- Admitir expresiones equivalentes para sí, no, encendido, apagado y detección.
- Mantener el texto original junto con su representación normalizada.

**Ejemplos esperados:**

```text
127 V
127 volts
127 voltios
```

Estas variantes deben producir el mismo dato estructurado: `v_ac = 127`.

**Entregables:**

- Funciones nuevas separadas de la extracción de hechos.
- Pruebas unitarias de normalización.
- Tabla de sinónimos y variantes documentada.
- Confirmación de que signos de puntuación no cambian el significado.

**Criterio de aceptación:** al menos 100 variantes lingüísticas deben resolver al mismo hecho esperado cuando su significado sea equivalente.

**No incluye:** extracción de entidades, manejo de negaciones, preguntas al usuario ni modificación de `base_conocimiento.json`.

**Estado implementado:**

- `normalizar_texto` conserva el texto original y devuelve variantes normalizadas.
- `normalizar_decimal` convierte puntos y comas decimales a un formato determinista.
- `expandir_abreviaturas` normaliza unidades habituales como `V`, `volt`, `volts`, `voltios`, `C` y `celsius`.
- `normalizar_estado` reconoce estados sí/no, encendido/apagado y detección.
- `pruebas/casos_normalizacion.py` contiene pruebas unitarias y variantes lingüísticas equivalentes.

### Fase 3 — Negación e incertidumbre

**Objetivo:** evitar que una negación se interprete como un síntoma positivo.

**Responsabilidades del código:**

- Ampliar el análisis de expresiones antes de crear hechos.
- Detectar negaciones explícitas e implícitas.
- Representar confirmación, negación, duda y ausencia de observación por separado.
- Asociar cada hecho con la evidencia textual que lo produjo.
- Reducir o impedir el uso de hechos dudosos como si fueran ciertos.
- Detectar coincidencias en frases negativas como `"no hubo chispazo"` o `"sin continuidad"`.

**Estados mínimos propuestos:**

```text
confirmado
negado
desconocido
dudoso
contradictorio
```

**Ejemplos esperados:**

- `"no hubo chispazo"` produce `chispazo = no`, no `chispazo = si`.
- `"no me sale pantalla azul"` produce `pantalla_azul = no`.
- `"creo que gira"` produce un estado dudoso.
- `"tal vez no haya video"` no debe utilizarse como un hecho positivo definitivo.



**Criterio de aceptación:** las frases negativas incluidas en las pruebas no deben activar reglas positivas asociadas con el síntoma negado.

**No incluye:** extracción de todos los campos todavía ni integración conversacional.

**Estado implementado:**

- `analizar_observaciones` devuelve estado, polaridad, confianza y evidencia textual.
- Se reconocen estados `confirmado`, `negado`, `dudoso` y `contradictorio`.
- Las observaciones dudosas o contradictorias no crean hechos positivos.
- Las negaciones negativas conocidas pueden crear un hecho negado (`valor = no`) sin activar reglas positivas.
- `pruebas/casos_negacion.py` conserva casos positivos, negativos, dudosos y contradictorios.

### Fase 4 — Extracción de entidades humanas

**Objetivo:** convertir una descripción completa en hechos compatibles con `validar_entrada` y el motor SI-ENTONCES.


- Crear una capa independiente de análisis de texto, por ejemplo `extractor_humano.py`.
- Extraer mediciones numéricas con unidad.
- Extraer estados sí/no.
- Extraer patrones de pitidos.
- Extraer síntomas conocidos.
- Resolver fechas o rangos solamente si aparecen como información útil; no inventar valores.
- Combinar datos del formulario y datos extraídos sin sobrescritura silenciosa.
- Pedir confirmación cuando una medición o síntoma contradiga el formulario.

**Ejemplo:**

```text
"Mide 95 volts y los ventiladores sí giran"
```

Debe producir:

```json
{
  "v_ac": 95,
  "ventiladores": "si"
}
```

Guía de instalación y ejecución para el sistema experto de diagnóstico de fallas de hardware.
Esta guía está hecha para que cualquier persona pueda descargar, instalar, configurar y ejecutar el programa sin fallas.
Notas importantes: 
•	Este programa no requiere dependencias externas o complementos ya que todo usa el estándar de Python.
•	Se recomienda mínimo Python 3.8+ y la versión nativa es Python 3.14 (versión en la que se desarrolló y probó).
Requisitos del sistema
•	RAM: 1 GB libre
•	Disco duro con al menos 1 GB de espacio (esto si se requiere instalar Python y Visual Studio Code).
Parte de instalación en Windows 10/11
Revisión de versión de Python.
1.- Presionar la tecla Windows.
2.- Escribir CMD y presionar Enter.
3.- Ejecutar el siguiente comando:
	python --version
4.- Si no encuentra instalado Python o una versión anterior puede:
•	Instalar la versión recomendada
•	Tratar de usar una versión anterior
Si se encuentra la versión recomendada o tratar de usar una versión anterior pasar al paso 5.
4.1.- Instalar Python en Windows.
Abrir el navegador y entrar a la página: https://www.python.org/downloads/windows/
4.2.- Elegir la versión de Python 3.14.10 (lanzada el 25 de octubre de 2026).
4.3.- Seleccionar el “Python install manager 26.4” y seleccionar “download installer (MSIx)”.
4.4.- Abrir descargas o la ruta designada de descargas y hacer doble clic en: “python-manager-26.4.msix”.
4.5.- Seleccionar instalar Python.
4.6.- Seleccionar casillas “Use admin privileges when installing py.exe” y “Add python.exe to PATH” (esto en caso de usar el archivo “.exe”.
4.7.- Aceptar el control de cuentas de usuario si aparece.
4.8.- Una vez que aparezca el botón de instalación finalizada cerrar todas las ventanas (incluido el CMD).
5.- Abrir el navegador y pegar el siguiente enlace en la barra de búsqueda: https://github.com/or-fer/ProyectoFinalIA
6.- En la página de GitHub seleccionar el botón verde del centro-derecha que dice “code” y “download ZIP”.
7.- Ir a la carpeta de descargas o la ruta de descargas y seleccionar con clic derecho la opción de descomprimir (seleccionar la ruta de descomprimir deseada o en la propia carpeta donde se encuentra el archivo).
8.- Revisar si se tiene instalado Visual Studio Code; si ya está instalado junto con la extensión de Python, pasar al paso 9. 
8.1.- Instalar Visual Studio Code en Windows. 
Abrir el navegador y entrar a la página: https://code.visualstudio.com/ 
8.2.- Seleccionar el botón azul “Download for Windows”. 
8.3.- Abrir descargas o la ruta designada de descargas y hacer doble clic en el instalador descargado (“VSCodeUserSetup-x64-...exe”).
8.4.- Aceptar el acuerdo de licencia y hacer clic en “Siguiente”. 
8.5.- Seleccionar las casillas “Agregar la acción 'Abrir con Code' al menú contextual de archivo de Windows Explorer”, “Agregar la acción 'Abrir con Code' al menú contextual de directorio de Windows Explorer” y “Agregar a PATH”, luego seleccionar “Siguiente” e “Instalar”. 
8.6.- Al finalizar la instalación, abrir Visual Studio Code, ir a la pestaña de Extensiones (Ctrl + Shift + X), buscar “Python” (de Microsoft) y hacer clic en “Install”. 
8.7.- Una vez finalizada la instalación de la extensión, cerrar Visual Studio Code.
9.- Abrir la carpeta “ProyectoFinalIA-main”, seleccionar con clic derecho el archivo “app.py”, “Abrir con” y seleccionar Visual Studio Code (En este punto puedes usar el IDE que más se te acomode ya que al no tener dependencias externas puede funcionar en diferentes entornos para Python).
10.- Hacer clic en la casilla en forma de play en la parte superior derecha “Run Python File”
11.- Al abrir el menú, seleccionar la falla o escribir la falla.
12.- Seguir con el menú del programa.
Parte de instalación en Linux (Ubuntu) 
Revisión de versión de Python. 
1.- Presionar la tecla Super (tecla Windows) o el atajo Ctrl + Alt + T. 
2.- Escribir Terminal y presionar Enter. 
3.- Ejecutar los siguientes comandos: 
python3 --version
python3 -m tkinter 
4.- Si no se encuentra instalado Python, marca error con Tkinter o se tiene una versión anterior puede: 
•	Instalar la versión recomendada (Python 3.14 y Tkinter) 
•	Tratar de usar la versión anterior que ya trae Ubuntu (instalando solo Tkinter) 
Si se encuentra la versión recomendada (y abrió la ventana de prueba de Tkinter) o se va a usar una versión anterior funcional, pasar al paso 5. 
4.0.- Instalar Python en Ubuntu. 
4.1.- En la misma Terminal, actualizar la lista de paquetes ejecutando: sudo apt update 
4.2.- Ingresar la contraseña de usuario de Ubuntu (no se muestran caracteres al escribir) y presionar Enter. 
4.3.- Instalar el paquete necesario para agregar repositorios externos: sudo apt install -y software-properties-common 
4.4.- Agregar el repositorio oficial de versiones recientes de Python (deadsnakes) y presionar Enter cuando pida confirmar: sudo add-apt-repository ppa:deadsnakes/ppa 
4.5.- Actualizar nuevamente la lista de paquetes: sudo apt update 
4.6.- Instalar Python 3.14 junto con la librería gráfica Tkinter (obligatoria en Ubuntu para que abra la ventana del programa): sudo apt install -y python3.14 python3.14-tk (Si en su lugar decides usar la versión de Python que ya trae Ubuntu por defecto, ejecuta únicamente: sudo apt install -y python3 python3-tk).
4.7.- Comprobar que quedó instalado correctamente ejecutando: 
python3.14 --version
Si se usó la versión de Python por defecto de Ubuntu usar:
	python3 --version
4.8.- Una vez confirmada la versión instalada, cerrar la Terminal. 
5.- Abrir el navegador y pegar el siguiente link en la barra de búsqueda: https://github.com/or-fer/ProyectoFinalIA 
6.- En la página de GitHub seleccionar el botón verde del centro-derecha que dice “Code” y “Download ZIP”. 
7.- Ir a la carpeta de Descargas o la ruta designada de descargas y hacer clic derecho sobre el archivo “ProyectoFinalIA-main.zip” para seleccionar la opción “Extraer aquí” o “Extraer en...” (seleccionar la ruta deseada o en la propia carpeta donde se encuentra el archivo). 
8.- Si ya se tiene instalado un IDE (como Visual Studio Code), puede pasar al paso 9. En caso contrario, para instalar Visual Studio Code, abra la Terminal y ejecute: 
sudo snap install --classic code 
(También puede descargarlo desde https://code.visualstudio.com/ eligiendo el paquete .deb e instalarlo con doble clic). 
8.1.- Abrir Visual Studio Code, ir a la pestaña de Extensiones (icono de los cuatro cuadritos a la izquierda o Ctrl + Shift + X), buscar “Python” (de Microsoft) e instalarla. 
9.- Abrir Visual Studio Code, ir al menú “File”, luego a “Open Folder...” y seleccionar la carpeta “ProyectoFinalIA-main”. 
10.- Abrir el archivo “app.py” y hacer clic en la casilla en forma de play en la parte superior derecha “Run Python File” (verificar en la esquina inferior derecha de VS Code que esté seleccionado Python 3.14). 
11.- Al abrir el menú, seleccionar la falla o escribir la falla. 
12.- Seguir con el menú del programa.

