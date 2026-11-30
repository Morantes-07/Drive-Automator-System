# Organizador de Drive

Aplicación de escritorio para **clasificar y mover automáticamente archivos de Google Drive** en subcarpetas, a partir de programas definidos por el usuario, patrones de nombre de archivo y una carpeta destino.

La aplicación permite administrar **varias cuentas de Google**, cada una con sus propias credenciales, sesión, programas y patrones, y trabaja por defecto en **modo de simulación (dry run)**: primero muestra qué haría y solo mueve archivos cuando el usuario deshabilita ese modo antes de ejecutar.

---

## Características

- **Interfaz gráfica** de escritorio con CustomTkinter (tema oscuro), organizada en tres pestañas:
  - **Gestión de programas**: alta, edición y eliminación de programas.
  - **Organización**: escaneo de Drive, plan de acción, creación de carpetas y movimiento de archivos.
  - **Cuentas**: importación, conexión y mantenimiento de cuentas de Google.
- **Soporte multi-cuenta**: cada perfil guarda su `credentials.json`, su `token.json` y sus `programs.json` de forma aislada, los `profiles.json` se generan automáticamente a partir de las credenciales que proporciona el usuario.
- **Patrones con placeholders** (`{número}`, `{letra}`, `{palabra}`) y autocompletado en el formulario.
- **Selector visual de carpetas** de Drive para elegir el destino.
- **Filtros por tipo de archivo**: videos, imágenes, audio, documentos, hojas de cálculo, presentaciones, PDF, Markdown, comprimidos, texto/código y otros.
- **Plan previo a cualquier cambio**, con estados por archivo:
  - `Listo`: la subcarpeta existe y el archivo se puede mover.
  - `Falta carpeta`: la subcarpeta todavía no existe.
  - `Ya está`: el archivo ya se encuentra en su subcarpeta.
  - `Ambiguo`: el nombre coincide con más de un programa.
  - `Sin patrón`: el nombre no coincide con ningún programa.
  - `Error`: problema de datos o de Drive.
- **Creación automática de carpetas faltantes** y movimiento de los archivos.
- **Modo simulación activado por defecto**, con confirmación explícita antes de ejecutar cambios reales. Después de una ejecución real, la aplicación vuelve sola al modo seguro.
- **Procesos en segundo plano**: la autenticación, el escaneo y la organización no bloquean la interfaz.

---

## Requisitos

- **Windows** (la detección de navegadores usa el registro de Windows y la interfaz usa Tkinter).
- **Python 3.14.7** (versión usada por el entorno del proyecto).
- Un **proyecto de Google Cloud** con la API de Google Drive habilitada y un cliente OAuth de tipo **Aplicación de escritorio**. Opcionalmente, la API de Google Sheets
- Permisos (Scopes) de Google Drive y opcionalmente Google Sheets:

  ```python
  SCOPES = [
      "https://www.googleapis.com/auth/drive",
      "https://www.googleapis.com/auth/spreadsheets",
  ]
  ```

> Si cambias `SCOPES` en `src/config.py`, elimina el `token.json` del perfil para forzar una nueva autorización.

---

## Instalación de entorno para desarrollo

Desde la raíz del repositorio:

```bat
python -m venv venv
venv\Scripts\pip install -r requirements.txt
```

> `requirements.txt` está codificado en **UTF-16LE**; edítalo respetando esa codificación.

---

## Configuración de Google Cloud

1. Crea un proyecto en [Google Cloud Console](https://console.cloud.google.com/).
2. Habilita la **Google Drive API** (opcionalmente también **Google Sheets API** para posibles actualizaciones futuras).
3. Configura la pantalla de consentimiento OAuth y añade tu cuenta como usuario de prueba si el proyecto está en modo de prueba.
4. Crea una credencial **ID de cliente OAuth → Aplicación de escritorio**.
5. Descarga el JSON y guárdalo preferiblemente con la nomenclatura `credentials_{cuenta}.json` (NO es obligatorio).

El archivo debe tener la clave `installed` (cliente de escritorio). Los clientes web no son compatibles porque el flujo usa un servidor local.

---

## Primer arranque y cuentas

La aplicación puede trabajar de dos formas:

### Importación automática de las credenciales de la raíz

Si todavía no existe ningún perfil y hay un `credentials.json` en la raíz del proyecto, al arrancar se importa como la cuenta **"Predeterminada"**. Si también existe un `token.json` en la raíz, se copia para no tener que iniciar sesión de nuevo. Los archivos originales **nunca se modifican ni se eliminan**, se guardan copias correspondientes internamente en la aplicación.

### Importación manual desde la pestaña Cuentas

1. Abre la pestaña **Cuentas**.
2. Importa un .json con las credenciales.
3. Pulsa **Conectar** y elige el navegador en el modal.
4. Autoriza la cuenta en Google manualmente en el navegador.

Cada cuenta se guarda en:

```text
data/
├── profiles.json
└── profiles/
    └── <uuid>/
        ├── credentials.json
        ├── token.json
        └── programs.json
```

`data/profiles.json` solo contiene metadatos (nombre, correo, proyecto, fechas); nunca incluye secretos.

---

## Uso

```bat
venv\Scripts\python -m src.main
```

1. **Cuentas**: importa y conecta la cuenta que quieras usar.
2. **Gestión de programas**: define cada programa con:
   - **Nombre** del programa (por ejemplo, `Power BI`).
   - **Patrón** del nombre de archivo (por ejemplo, `G{número}-Power BI`).
   - **Carpeta destino**, escrita a mano o elegida con el Explorador de carpetas.
3. **Organización**:
   - Marca los tipos de archivo que quieres incluir (sin selección = todos).
   - Pulsa **Escanear archivos**.
   - Revisa el plan de movimientos en la tabla.
   - Pulsa **Organizar** para mover los archivos listos o **Crear carpetas y mover** para crear antes las subcarpetas faltantes según cada patrón.
4. Usa el interruptor de **modo simulación** para simular o aplicar los cambios. Al desactivarlo, la aplicación pide confirmación.

> Ejecuta siempre la aplicación como módulo (`-m src.main`). Ejecutar `python src/main.py` rompe las importaciones `src.*`.

---

## Patrones de nombre

Un patrón combina **texto literal** con **placeholders** entre llaves. La búsqueda no distingue mayúsculas y coincide con cualquier parte del nombre del archivo.

| Placeholder | Captura | Ejemplo |
|---|---|---|
| `{número}` / `{numero}` | Uno o más dígitos (`0-9`) | `12` |
| `{letra}` | Una letra ASCII (sin ñ ni tildes) | `B` |
| `{palabra}` | Letras y números Unicode, sin guiones ni `_` | `Lección` |

Ejemplo:

- Patrón: `G{número}-Power BI`
- Archivo: `G2-Power BI ventas.xlsx`
- Subcarpeta generada: `G2-Power BI`

Reglas:

- El nombre del programa debe ser único (sin distinguir mayúsculas).
- El patrón no puede estar vacío ni contener `/` o `\`.
- Un placeholder no puede repetirse dentro del mismo patrón.
- Si un archivo coincide con varios programas, queda como **ambiguo** y no se mueve.
- Si no coincide con ninguno, queda como **sin patrón**.
- La carpeta destino debe existir en Drive; si no existe, el archivo queda pendiente.

---

## Modo simulación

El valor inicial se toma de `src/config.py`:

```python
DRY_RUN = True
```

Con `DRY_RUN = True`:

- No se crea ninguna carpeta.
- No se mueve ningún archivo.
- El reporte indica qué se habría hecho.

El interruptor de la pestaña **Organización** cambia el modo en caliente, pero **el modo real nunca se guarda en disco**: cada arranque vuelve al valor configurado. Al terminar una ejecución real, la aplicación vuelve automáticamente a la simulación.

---

## Estructura del proyecto

```text
Drive-Automator-System/
├── src/
│   ├── main.py                 # Punto de entrada de la interfaz gráfica
│   ├── config.py               # SCOPES y DRY_RUN
│   ├── runtime_settings.py     # Ajustes mutables de la sesión
│   ├── authentication/
│   │   ├── auth.py             # OAuth, tokens y rutas por perfil
│   │   └── browsers.py         # Detección de navegadores en Windows
│   ├── drive/
│   │   ├── drive_client.py     # Listado, creación y movimiento en Drive
│   │   ├── queries.py          # Consultas reutilizables
│   │   ├── folder_tree.py      # Modelo en memoria del árbol de carpetas
│   │   └── file_types.py       # Categorías y filtros por tipo
│   ├── patterns/
│   │   ├── placeholders.py     # Catálogo de placeholders
│   │   ├── compiler.py         # Compilación a expresiones regulares
│   │   ├── matcher.py          # Coincidencia archivo → programa
│   │   └── suggestions.py      # Autocompletado de placeholders
│   ├── programs/
│   │   ├── models.py           # ProgramDefinition
│   │   ├── store.py            # Registro en memoria y validación
│   │   └── persistence.py      # programs.json por cuenta
│   ├── profiles/
│   │   ├── models.py           # AccountProfile
│   │   ├── paths.py            # Rutas seguras por perfil
│   │   ├── credentials.py      # Validación de credentials.json
│   │   ├── store.py            # profiles.json
│   │   └── service.py          # Importar, conectar y eliminar cuentas
│   ├── workflow/
│   │   └── organizer.py        # Plan, creación de carpetas y ejecución
│   ├── ui/
│   │   ├── app.py              # Ventana principal
│   │   ├── theme.py            # Tema oscuro
│   │   ├── accounts_tab.py     # Pestaña Cuentas
│   │   ├── programs_tab.py     # Pestaña Gestión de programas
│   │   ├── organize_tab.py     # Pestaña Organización
│   │   ├── folder_picker.py    # Selector de carpetas
│   │   ├── folder_explorer.py  # Explorador del árbol
│   │   ├── browser_picker.py   # Selector de navegador
│   │   ├── suggestion_box.py   # Sugerencias de placeholders
│   │   └── icon.py             # Icono y AppUserModelID
│   └── utils/
│       ├── path_management.py  # Localización de la raíz
│       └── json_io.py          # Lectura/escritura JSON segura
├── tests/                      # Suite de pytest
├── assets/                     # Iconos
├── data/                       # Datos de cuentas (ignorado por git)
├── AGENTS.md                   # Reglas para agentes y colaboradores
└── requirements.txt
```

---

## Datos y seguridad

- `credentials.json` y `token.json` **nunca deben commitearse**; están en `.gitignore`.
- `data/` está excluido de git porque contiene tokens y credenciales por cuenta.
- Los archivos originales que el usuario importa no se modifican ni se eliminan.
- La escritura de JSON es atómica y los archivos corruptos se respaldan antes de continuar.
- No se registran contenidos de credenciales ni tokens en logs.

---

## Pruebas

```bat
venv\Scripts\python -m pytest
```

La suite cubre autenticación, perfiles, programas, patrones, árbol de carpetas, tipos de archivo, planificación, ejecución y componentes de la interfaz (451 casos al escribir este README).

---

## Limitaciones y trabajo pendiente

- Los archivos **ambiguos** no se resuelven automáticamente: se reportan para que el usuario ajuste los patrones.
- La aplicación está pensada para **Windows**; la detección de navegadores depende del registro y de rutas típicas de instalación.

---

## Contribuir

- Lee `AGENTS.md` antes de cambiar código.
- Los comentarios y docstrings van en **español**; las variables, funciones y clases en **inglés**.
- Cada función nueva debe estar cubierta por pruebas en `tests/`.
- No hagas commit sin confirmación.
- Ejecuta la aplicación y las pruebas como módulo (`-m src.main`, `-m pytest`).
