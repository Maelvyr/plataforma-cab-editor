# Pliego 3.2.1 · Editor de PDF para Windows


> **Instancia de la Plataforma C-A-B.** Este repositorio es un fork público de
> [jceronch1/editor-pdf](https://github.com/jceronch1/editor-pdf) (Pliego 3.2.1,
> licencia MIT) para usarlo como editor de boletines desde la plataforma.
> El código de esta instancia es público para cumplir con las obligaciones de
> código fuente derivadas de PyMuPDF (AGPL o licencia comercial).
>
> El flujo integrado abre un PDF de vista previa o un documento final con un
> token temporal firmado por la plataforma, permite editarlo y guardar la
> versión en el mismo objeto firmado. Ver
> [Integración con la plataforma](#integración-con-la-plataforma).


Edita texto e imágenes, organiza páginas, rellena formularios y exporta a PDF, Word, Excel, PNG, JPG o texto. Pliego abre en el navegador y procesa el PDF en tu equipo. Incluye dos documentos de ejemplo y OCR en español e inglés.

![Pliego 3.2.1 con una imagen seleccionada y la barra de herramientas visible](capturas/Imagenes.png)

## Cómo abrir Pliego en Windows

Instala **Python 3.12**, **Node.js 22.12 o posterior** y **Git**. Abre PowerShell y ejecuta:

```powershell
git clone https://github.com/jceronch1/editor-pdf.git
Set-Location editor-pdf
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
npm.cmd ci
npm.cmd run build
.\.venv\Scripts\python.exe app.py --server --port 5193
```

Abre el [ejemplo Taller de arquitectura](http://127.0.0.1:5193/?ejemplo=estructura) en el navegador. Mantén PowerShell abierto mientras editas. Pulsa **Ctrl+C** en PowerShell para cerrar el servidor.

## Edita y guarda tu primer PDF

1. Pulsa **Abrir PDF** o arrastra el archivo a la ventana.
2. Haz clic en el texto que quieres cambiar. Usa **Propiedades** para ajustar la fuente, el tamaño o el color. Pulsa **Añadir texto** para insertar un cuadro nuevo.
3. Pulsa **Vista previa** para revisar la página y **Exportar PDF** para guardar una copia con los cambios. Si vas a seguir editando después, guarda un **proyecto editable** desde el menú de exportación.

### Mover, redimensionar o eliminar imágenes

Haz clic en una imagen incrustada y arrástrala para moverla. Usa las esquinas para cambiar su tamaño o abre **Posición y tamaño** para introducir medidas. Pulsa **Supr** o **Eliminar imagen** para quitarla. Si la imagen queda detrás del texto, pulsa **Esc** y elígela en **Propiedades**. En un escaneo de página completa, puedes editar la imagen de toda la página.

### Exportar a Word, Excel, PNG, JPG o TXT

Abre la flecha junto a **Exportar PDF** y elige el formato. **Todo el documento** está seleccionado de forma predeterminada. También puedes elegir **Página actual** o **Páginas específicas** y escribir un intervalo como `1-3, 5`.

| Formato | Resultado |
| --- | --- |
| Word | Texto y tablas editables, o una imagen por página para conservar el diseño. |
| Excel | Una hoja por página, con tablas detectadas, texto y una imagen de referencia. |
| PNG o JPG | Una imagen por página. Si seleccionas varias, se agrupan en un ZIP. |
| TXT | Texto UTF-8 organizado por páginas. |

Pliego intenta reconocer el texto de los escaneos durante la exportación en los formatos editables. Puedes revisar el resultado y elegir el modo de fondo en la herramienta **OCR**.

![Exportación a Word con el selector de páginas](capturas/Exportar.png)

### Usar herramientas en el mismo documento

Desde la barra puedes unir archivos, extraer o girar páginas, numerarlas, insertar una marca de agua, proteger y comprimir. Por ejemplo, para numerar las primeras tres páginas, pulsa **Numerar páginas**, escribe `1-3` en **Páginas** y pulsa **Aplicar al PDF**. Sigue trabajando en la misma pestaña y exporta al terminar. **Ctrl+Z** deshace la última operación.

### Editar un escaneo o una foto

1. Abre el PDF escaneado. Para trabajar con un JPG o PNG, crea primero una página e insértalo con **Imagen**.
2. Pulsa **OCR**, elige la página y el idioma, y selecciona **Reconocer texto**.
3. Corrige el texto detectado y comprueba el resultado en **Vista previa**. Para rótulos sobre una foto, prueba el fondo **Fotografía o textura**.

### Probar tablas y formularios

En el ejemplo **Taller de arquitectura**, ve a la página 2 y abre **Estructura → Tablas**. Completa la celda vacía de «Vistas interiores» con `400.000` y pulsa **Aplicar cambios**. En la página 3, **Estructura → Formularios** permite cambiar el responsable y la modalidad de la reunión. Los controles compatibles siguen siendo interactivos en el PDF exportado.

### Usar el asistente de IA

Abre **Asistente IA → Configurar IA**. Con Ollama abierto, selecciona uno de los modelos instalados **En este equipo**. También puedes elegir OpenAI, Claude, Gemini, DeepSeek u OpenRouter e introducir tu propia clave. Pliego muestra el texto seleccionado y pide confirmación antes de enviarlo a un proveedor en la nube.

## Pantallazos

| Tablas editables | Formularios interactivos |
| --- | --- |
| ![Edición de un importe en una tabla](capturas/Tabla.png) | ![Formulario con campos y opciones](capturas/Formulario.png) |

| OCR sobre una imagen insertada | Herramientas aplicadas al PDF |
| --- | --- |
| ![Texto reconocido y corregido](capturas/OCR-imagen.png) | ![Opciones para añadir una marca de agua](capturas/Aplicar.png) |

## Compilar el ejecutable

Después de preparar el proyecto, ejecuta estos comandos en PowerShell. El archivo generado queda en `dist/Pliego 3.2.1.exe`.

```powershell
.\.venv\Scripts\python.exe -m pip install pyinstaller==6.22.3
.\.venv\Scripts\python.exe build.py
```

El [manual completo](docs/MANUAL.md) cubre atajos, columnas, pruebas y configuración. También puedes consultar la [investigación técnica](INVESTIGACION.md) y los [créditos de las imágenes](assets/fotos/CREDITOS.md).

## Licencias

El repositorio conserva su [licencia MIT](LICENSE). PyMuPDF, el motor PDF, se ofrece bajo AGPL o licencia comercial. Si distribuyes un ejecutable que lo incorpora, revisa las condiciones aplicables. Los datos de OCR conservan su [licencia Apache 2.0](assets/ocr/LICENSE). [Licencia de PyMuPDF](https://pymupdf.readthedocs.io/en/latest/about.html)


## Integración con la plataforma

Este fork agrega un modo de edición para la carga masiva de boletines de la
Plataforma C-A-B:

- La plataforma abre el editor en una pestaña nueva con un `previewToken`
  firmado (HMAC) que incluye la clave del preview y URLs firmadas de Cloudflare
  R2 para leer y reemplazar el PDF. El PDF nunca se expone sin token. Para
  editar un documento final, la plataforma agrega `modo=documento` con un token
  firmado cuya clave es la del documento (`documentos/<uuid>.pdf` o una clave
  PDF plana heredada).
- El frontend pide el PDF a `/api/preview/pdf` y el backend valida el token y lo
  descarga de R2. **Guardar en preview** (Ctrl+S) sube el PDF editado a la URL
  firmada de escritura del mismo objeto de preview. No se escribe en la tabla
  `documentos` hasta que la directiva confirme la carga en la plataforma. En
  modo documento el botón se llama **Guardar documento** y guarda en el mismo
  objeto final firmado, sin copia ni respaldo.
- `PLIEGO_PREVIEW_ONLY=1` obliga a que todas las APIs del editor requieran un
  token de preview válido. El editor también funciona como app local si esa
  variable no está definida.

Variables del servicio:

```env
BOLETINES_EDITOR_TOKEN_SECRET=<mismo secreto que la plataforma>
PLIEGO_PREVIEW_ONLY=1
PLIEGO_TRUSTED_HOSTS=plataforma-cab-editor.onrender.com,127.0.0.1,localhost
```

El despliegue incluido es un contenedor Docker:

```bash
docker build -t plataforma-cab-editor .
docker run --rm -p 10000:10000 \
  -e PORT=10000 \
  -e BOLETINES_EDITOR_TOKEN_SECRET=<secreto> \
  -e PLIEGO_PREVIEW_ONLY=1 \
  -e PLIEGO_TRUSTED_HOSTS=127.0.0.1,localhost \
  plataforma-cab-editor
```

`/healthz` responde `{"status":"ok"}`.

### Pruebas del editor

```bash
python -m unittest discover -s tests -v
npm ci
npm run build
```

Las pruebas nuevas de la integración están en `tests/test_preview.py`.
