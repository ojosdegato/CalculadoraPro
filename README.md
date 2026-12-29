<img src="app/assets/calculadora-tuxigma.png" width="104" alt="Pingüino con calculadora">

# Calculadora Tuxigma

Calculadora de escritorio para operaciones cotidianas, cálculo científico, representación de funciones, operaciones con enteros y aritmética de fechas. Incluye doce conversores de magnitudes y uno de divisas. La interfaz está construida con **Python y PySide6 (Qt 6)** y reúne las herramientas en una ventana con menú lateral.

| Proyecto | Detalle |
| --- | --- |
| Paquete y versión | `calculadora-tuxigma` · `0.1.0` |
| Intérprete | Python 3.14 o posterior |
| Interfaz | PySide6 ≥ 6.8.0 · Qt Widgets |
| Idiomas | Español e inglés |
| Licencia | [GPL-3.0-or-later](LICENSE) |

[Instalación](#instalación) · [Calculadoras](#calculadoras) · [Teclado](#teclado) · [Conversores](#conversores) · [Datos locales](#datos-locales) · [Arquitectura](#arquitectura) · [Desarrollo](#desarrollo) · [Diagnóstico](#diagnóstico)

## Instalación

Se necesita una sesión gráfica para abrir la aplicación. Ejecuta los comandos desde la carpeta que contiene `main.py` y `pyproject.toml`. La instalación editable usa directamente el código y los archivos de datos del proyecto.

### Linux y macOS

```bash
python3.14 -m venv .venv
source .venv/bin/activate
python -m pip install -e .
python main.py
```

Para volver a abrir la calculadora desde otra terminal, ejecuta `.venv/bin/python main.py` en la raíz del proyecto.

### Windows con PowerShell

```powershell
py -3.14 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -e .
.\.venv\Scripts\python.exe main.py
```

Para las siguientes ejecuciones basta con repetir el último comando. Los ejemplos de desarrollo que usan `python` se refieren al intérprete de este entorno virtual.

## Calculadoras

Abre el menú lateral para cambiar de herramienta. La elección entre **Estándar** y **Científica** afecta al orden de las operaciones.

| Entrada | Estándar | Científica |
| --- | --- | --- |
| `2 + 3 × 4 =` | `20`. Al pulsar `×` se resuelve primero la suma pendiente. | `14`. La multiplicación tiene prioridad en la expresión. |
| `%` | Calcula un porcentaje. Para sumar un 10 % a 200, pulsa `200 + 10 % =` y obtendrás `220`. | Representa el resto de la división. Por ejemplo, `17 % 5` devuelve `2`. |

### Estándar

Permite sumar, restar, multiplicar, dividir, cambiar el signo y calcular cuadrados, raíces cuadradas y recíprocos. **CE** borra la entrada actual y conserva la operación pendiente. **C** reinicia el cálculo.

| Memoria | Acción |
| --- | --- |
| `MS` | Guarda el valor actual. |
| `MR` | Recupera el valor guardado. |
| `M+` y `M-` | Suman o restan el valor actual al contenido de la memoria. |
| `MC` | Vacía la memoria y apaga el indicador `M`. |

### Científica

El editor permite mover el cursor con las flechas izquierda y derecha y borrar con Supr o Retroceso. La memoria se comparte con Estándar. El botón de segunda función da acceso a `Ans` y al cubo. El selector **DEG/RAD** cambia entre grados y radianes. **F-E** alterna entre 8, 12 y 16 cifras significativas. La función **→dms** expresa el valor en grados, minutos y segundos.

El analizador admite las siguientes expresiones. Los nombres de la tabla corresponden a su sintaxis interna y algunos aparecen como símbolos en los botones.

| Grupo | Sintaxis | Ejemplo |
| --- | --- | --- |
| Aritmética | `+`, `-`, `*`, `/`, `^`, `%`, paréntesis | `(2+3)^2` → `25` |
| Constantes y resultado anterior | `pi`, `π`, `e`, `ans` | Tras obtener 25, `ans/5` → `5` |
| Raíces y factoriales | `sqrt`, `fact` | `sqrt(81)+fact(4)` → `33` |
| Logaritmos | `ln`, `log` | `log(1000)` → `3` |
| Trigonometría | `sin`, `cos`, `tan`, `sec`, `csc`, `cot` | En DEG, `sin(30)` ≈ `0,5` |
| Inversas | `asin`, `acos`, `atan` | En DEG, `acos(0)` → `90` |
| Hiperbólicas | `sinh`, `cosh`, `tanh`, `asinh`, `acosh`, `atanh` | `cosh(0)` → `1` |
| Otras funciones | `abs`, `floor`, `ceil`, `deg` | `floor(3.8)` → `3` |

Las potencias requieren exponentes enteros. Para una raíz cuadrada usa `sqrt(x)`. El factorial acepta enteros no negativos. Escribe la multiplicación de forma explícita, como en `2*pi`.

### Gráfica

Escribe una expresión en el campo superior y confirma el trazado. El lienzo incluye ejes numerados, leyenda, controles de ampliación y reducción y una opción para restablecer el zoom. Las funciones trigonométricas del lienzo **siempre usan radianes**, independientemente del ajuste de Científica.

| Entrada | Representación |
| --- | --- |
| `x^2;2*x` | Parábola y recta en los mismos ejes, con intersecciones en (0, 0) y (2, 4). |
| `sin(x);cos(x)` | Dos curvas periódicas diferenciadas por color. |
| `y>=x^2` | Región por encima de la parábola, incluida la frontera. |
| `-1<=y<=1` | Franja horizontal entre dos límites. |
| `-2<x<2` | Franja vertical con fronteras excluidas. |

Separa las series con punto y coma. El lienzo evalúa la función en distintos valores de `x` y omite los puntos que no puede calcular. El trazado es una aproximación numérica.

### Programador

Selecciona **HEX**, **DEC**, **OCT** o **BIN** para introducir enteros en base 16, 10, 8 o 2. La vista presenta el valor en las cuatro bases. Por ejemplo, 255 en decimal equivale a `FF` en hexadecimal, `377` en octal y `11111111` en binario.

- La aritmética incluye suma, resta, multiplicación, división entera y resto.
- Las operaciones lógicas disponibles son `AND`, `OR`, `XOR`, `NOT`, `NAND` y `NOR`. Los operadores `<<` y `>>` desplazan bits.
- La interfaz aplica una máscara de 64 bits para mostrar valores en hexadecimal, octal y binario. En decimal conserva el signo.
- La división y el resto por cero muestran un aviso. Introduce otro divisor para continuar.

El motor independiente `ProgrammerEngine` también admite palabras de 8, 16, 32 y 64 bits y rotaciones con acarreo. La ventana implementa su propia lógica de operaciones y formato. Estas capacidades del motor no implican que exista un selector de ancho de palabra en la interfaz.

### Cálculo de fecha

**Diferencia entre fechas** devuelve la distancia absoluta en días. El orden de las fechas no cambia el resultado.

**Sumar o restar** aplica primero los años y meses. Si el día original no existe en el mes de destino, se utiliza su último día válido. Después se aplican los días adicionales. Así, al sumar un mes y un día al 31 de enero de 2024, el cálculo pasa por el 29 de febrero y termina el 1 de marzo.

## Teclado

Estos atajos se aplican cuando la ventana recibe la pulsación. Los campos de texto pueden gestionar directamente la edición.

| Teclas | Acción |
| --- | --- |
| `0` a `9`, `+`, `-`, `*`, `/` | Introducir cifras y operaciones compatibles con el modo activo. |
| `.` o `,` | Introducir el separador decimal en Estándar y Científica. |
| `Intro` | Evaluar la operación o actualizar el trazado. En Gráfica, `=` permite escribir una ecuación. |
| `Retroceso` | Borrar el carácter anterior. |
| `Esc` | Enviar la acción de borrado `C`. |
| `(`, `)`, `^` | Agrupar términos y elevar a una potencia en Científica y Gráfica. |
| `%` | Calcular el resto en Científica y Programador. |
| `x`, `y` | Introducir variables en Gráfica. |

## Conversores

Escribe el valor, elige las unidades de origen y destino y consulta el resultado. El botón de intercambio invierte la dirección de la conversión.

| Magnitud | Unidades admitidas por el motor |
| --- | --- |
| Longitud | mm, cm, m, km, pulgadas, pies, yardas, millas |
| Peso y masa | mg, g, kg, toneladas, onzas, libras |
| Volumen | mL, L, m³, cm³, in³, ft³, galones estadounidenses |
| Área | mm², cm², m², km², in², ft², yd², hectáreas, acres |
| Temperatura | °C, °F, K |
| Velocidad | m/s, km/h, mph, nudos, ft/s |
| Energía | J, kJ, cal, kcal, Wh, kWh, eV |
| Tiempo | ms, segundos, minutos, horas, días, semanas |
| Datos | bits, bytes, KB, MB, GB, KiB, MiB, GiB |
| Potencia | W, kW, MW, hp, CV |
| Presión | Pa, kPa, bar, atm, psi, mmHg |
| Ángulo | grados, radianes, grados centesimales, vueltas |

Las conversiones lineales pasan por una unidad de referencia. La temperatura se convierte primero a Celsius para aplicar los desplazamientos de escala. En datos, `1 KB` equivale a 1000 bytes y `1 KiB` a 1024 bytes.

### Moneda y funcionamiento sin conexión

El [catálogo](core/data/currencies.json) contiene 173 códigos. La [tabla incluida](core/data/currency_rates_usd.json) contiene 166 cotizaciones con base USD. La disponibilidad de cada moneda depende de la tabla activa.

1. Al abrir la aplicación, el proveedor carga la caché válida más reciente disponible en disco. En su ausencia utiliza la tabla incluida.
2. La ventana solicita los [tipos de cambio con base USD](https://open.er-api.com/v6/latest/USD) al arrancar y cada 15 minutos, aunque esté abierta otra herramienta. La solicitud tiene un tiempo de espera configurado de 5 segundos.
3. Una respuesta válida actualiza los tipos en memoria y se intenta guardar en disco. Si falla la consulta, se conservan los valores anteriores.

La conversión usa `importe / tipo_origen × tipo_destino`. La consulta descarga la tabla de tipos sin enviar el importe introducido. El intervalo de consulta no garantiza la antigüedad de las cotizaciones. Comprueba la fecha indicada por el conversor.

## Datos locales

Al iniciar Calculadora Tuxigma por primera vez, la aplicación copia las preferencias y la caché de divisas de la versión anterior si están disponibles. Conserva los archivos originales y respeta los datos existentes de Calculadora Tuxigma.

| Datos | Ubicación y duración |
| --- | --- |
| Idioma, tema claro, oscuro o del sistema y opacidad del menú | `QSettings`, claves `ui/language`, `ui/theme` y `ui/drawer_opacity_preset`. Persisten entre sesiones. |
| Modo angular y cifras significativas | `scientific/angle_mode` y `scientific/precision` en el mismo almacén. Valores iniciales de RAD y 12 cifras. |
| Última tabla de divisas guardada | `~/.calculadora-tuxigma/currency_rates_cache.json`, dentro del directorio personal. |
| Memoria, último resultado e historiales | En memoria durante la sesión. Los motores estándar y científico registran por separado expresión, resultado y fecha y hora. |

Qt determina la ubicación de las preferencias según el sistema operativo. Para consultarla desde el entorno virtual, ejecuta lo siguiente.

```bash
python -c "from PySide6.QtCore import QSettings; print(QSettings('Calculadora Tuxigma', 'Calculadora Tuxigma').fileName())"
```

## Arquitectura

[main.py](main.py) llama a `app.application.run()`. Esta función lee la identidad de la aplicación de `AppConfig`, crea `QApplication` y `CalculatorEngine`, inyecta el motor en `MainWindow` y arranca el bucle de eventos de Qt.

| Ruta | Responsabilidad |
| --- | --- |
| [app/](app/) | Configuración de la aplicación y secuencia de arranque. |
| [core/calculator_engine.py](core/calculator_engine.py) | Selección de modo, interpretación de teclas y acceso al estado de los motores. |
| [core/standard_engine.py](core/standard_engine.py) | Entrada decimal, acumulador, operación pendiente, porcentajes y operaciones unarias. |
| [core/scientific_engine.py](core/scientific_engine.py) | Edición de expresiones, cursor, último resultado, modo angular y formato científico. |
| [core/expression_parser.py](core/expression_parser.py) | Normalización de símbolos y evaluación de expresiones con el módulo `ast`. |
| [core/programmer_engine.py](core/programmer_engine.py) | Conversión de bases, máscaras de palabra y rotaciones con acarreo. |
| [core/memory.py](core/memory.py) y [core/history.py](core/history.py) | Registro de memoria e historial de operaciones. |
| [core/precision.py](core/precision.py) y [core/exceptions.py](core/exceptions.py) | Contexto decimal, formato de resultados y excepciones de cálculo. |
| [core/unit_converters.py](core/unit_converters.py) | Factores de conversión, validación de unidades y fórmulas de temperatura. |
| [core/currency_rates.py](core/currency_rates.py) y [core/data/](core/data/) | Catálogo, cotizaciones, consulta HTTP y caché JSON. |
| [ui/main_window.py](ui/main_window.py) | Ventana, menú lateral, estado de las vistas, lienzo `GraphCanvas`, fechas, operaciones de programador y temporizador de divisas. |
| [ui/event_controller.py](ui/event_controller.py) | Correspondencia entre opciones de navegación y páginas, cambios de modo y teclado. |
| [ui/pages/](ui/pages/) | Construcción de las páginas de gráficas, conversores y configuración. |
| [ui/i18n.py](ui/i18n.py) y [ui/theme_styles.py](ui/theme_styles.py) | Textos traducidos y hojas de estilo de Qt. |
| [tests/](tests/) | Pruebas unitarias e integración de la ventana con Qt. |

### Evaluación y precisión

`SafeExpressionParser` traduce símbolos como `×`, `÷`, `^` y `π` a su expresión equivalente, construye un árbol de sintaxis con `ast.parse` y recorre los nodos admitidos. Cada contexto aporta sus variables, como `ans` en Científica y `x` en Gráfica.

El contexto decimal se configura con 50 cifras significativas y redondeo al par (`ROUND_HALF_EVEN`). El formato estándar muestra hasta 12 posiciones decimales. Las funciones basadas en `math` y los conversores emplean valores de coma flotante. La precisión de presentación puede superar la exactitud del cálculo subyacente.

### Uso del núcleo desde Python

Este ejemplo se puede ejecutar desde la raíz del proyecto sin crear una ventana ni iniciar la sincronización de divisas.

```python
from core.calculator_engine import CalculatorEngine
from core.expression_parser import SafeExpressionParser
from core.unit_converters import convert_data

calculator = CalculatorEngine()
for key in "2+3×4=":
    calculator.press(key)

assert calculator.display_text == "20"
assert SafeExpressionParser().evaluate("2+3*4") == 14
assert convert_data(1, "KiB", "B") == 1024
```

## Desarrollo

[pyproject.toml](pyproject.toml) declara las dependencias, el backend de construcción `setuptools.build_meta` y la configuración de pytest. El extra `dev` instala pytest 8.4.0 o posterior.

```bash
python -m pip install -e ".[dev]"
python -m pytest -q
```

### Pruebas por componente

| Archivos en `tests/` | Qué verifican |
| --- | --- |
| `test_calculator_engine.py`, `test_standard_engine.py`, `test_memory.py` | Secuencias de teclas, operaciones, memoria y errores. |
| `test_scientific_engine.py`, `test_expression_parser.py` | Evaluación, edición, trigonometría, precisión y validación de expresiones. |
| `test_programmer_engine.py` | Conversión de bases y operaciones del motor de enteros. |
| `test_unit_converters.py`, `test_currency_rates.py` | Factores, conversiones y gestión de cotizaciones. |
| `test_ui_integration.py` | Navegación, entrada por teclado, cambios de tema e idioma. |

Para ejecutar un grupo concreto, indica el archivo después de `pytest`.

```bash
python -m pytest -q tests/test_expression_parser.py tests/test_scientific_engine.py
python -m pytest -q tests/test_ui_integration.py
```

Las pruebas de interfaz seleccionan `QT_QPA_PLATFORM=offscreen` si la variable no está definida. Crean la ventana real con preferencias temporales y simulan la consulta de divisas. En Linux también puedes definir el entorno de ejecución explícitamente.

```bash
XDG_CONFIG_HOME="$(mktemp -d)" QT_QPA_PLATFORM=offscreen python -m pytest -q
```

### Cómo ampliar el proyecto

- **Nueva función científica**. Implementa la evaluación en `core/expression_parser.py`, registra la tecla en `core/calculator_engine.py` y añade el control a los menús pertinentes. Prueba entradas válidas, errores de dominio y unidades angulares cuando corresponda.
- **Nueva unidad**. Añade el factor en `core/unit_converters.py` y registra el mismo identificador en `ui/pages/converter_pages.py`. Verifica la conversión en ambos sentidos.
- **Nueva página**. Coordina el orden de creación en `MainWindow` con los índices de `page_map` en `MainWindowEventController`. Añade el acceso al menú, las traducciones y una prueba de navegación.

### Empaquetado

La construcción utiliza `setuptools>=77` y `wheel`. El paquete incluye el icono de Calculadora Tuxigma y los dos archivos JSON de divisas. Tras instalarlo, puedes abrir la aplicación con el comando `calculadora-tuxigma` desde cualquier carpeta con el entorno virtual activo.

Para generar una rueda instalable en `dist/`, ejecuta `python -m pip wheel --no-deps . -w dist`.

## Diagnóstico

| Síntoma | Comprobación |
| --- | --- |
| Python rechaza la instalación por versión | Ejecuta `python --version` dentro del entorno. El proyecto requiere Python ≥ 3.14. |
| Falta `PySide6` o `pytest` | Comprueba el intérprete con `python -c "import sys; print(sys.executable)"` e instala el extra `dev` en ese entorno. |
| La ventana no aparece | Comprueba que hay una sesión gráfica y que `QT_QPA_PLATFORM` no está establecido en `offscreen` para el uso interactivo. |
| La ventana tarda en aparecer | La consulta de divisas se realiza de forma asíncrona con Qt Network. Comprueba el entorno virtual y la configuración gráfica de Qt. |
| Falta una cotización | Consulta la fecha de la tabla y verifica que estén disponibles los dos códigos de moneda. |
| Una función trigonométrica difiere de la gráfica | Cambia Científica a RAD para comparar los resultados con el lienzo. |

## Autoría y licencia

**Javier Cachón Garrido** · [contacto@javiercachon.es](mailto:contacto@javiercachon.es)

Calculadora Tuxigma se publica bajo la Licencia Pública General de GNU, versión 3 o posterior. El texto se encuentra en [LICENSE](LICENSE).
