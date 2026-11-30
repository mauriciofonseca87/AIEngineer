# AIEngineer · Estimador CAG

Proyecto del Máster AI Engineer que genera estimaciones iniciales de desarrollo de software a partir de una transcripción o un resumen de una reunión con el cliente. La estimación puede incluir el desglose de tareas, el esfuerzo en horas, el equipo, la duración y los supuestos del proyecto.

La API combina el texto recibido con ejemplos de estimaciones mediante el enfoque **CAG (Cache-Augmented Generation)** del ejercicio. En esta implementación, los ejemplos se incorporan directamente al prompt de sistema en cada solicitud. El servicio llama a OpenAI y puede devolver el resultado completo en JSON o enviarlo como texto a medida que se genera.

La interfaz de Streamlit tiene dos páginas. **Chat AI** permite enviar una transcripción y leer el resultado en directo. **Context** muestra el modelo y el proveedor configurados, junto con los ejemplos que sirven de referencia. El historial del chat se conserva en la sesión de Streamlit y se puede borrar desde el panel lateral.

## Estructura del proyecto

| Ruta | Responsabilidad |
| --- | --- |
| [`app/main.py`](app/main.py) | Aplicación FastAPI, registro de rutas y comprobación `/health`. |
| [`app/config.py`](app/config.py) | Configuración de la aplicación y lectura de `.env`. |
| [`app/routers/estimations.py`](app/routers/estimations.py) | Endpoints de estimación en JSON y por streaming. |
| [`app/schemas/estimation.py`](app/schemas/estimation.py) | Validación de la entrada y esquema de la respuesta JSON. |
| [`app/services/llm_service.py`](app/services/llm_service.py) | Construcción del prompt y llamadas al modelo de OpenAI. |
| [`app/context/examples.py`](app/context/examples.py) | Ejemplos de reuniones y sus estimaciones de referencia (`ESTIMATION_EXAMPLES`). |
| [`streamlit_app.py`](streamlit_app.py) | Punto de entrada y navegación de Streamlit. |
| [`views/chatbot.py`](views/chatbot.py) | Chat, consumo del flujo de texto e historial de sesión. |
| [`views/context.py`](views/context.py) | Visualización de la configuración y los ejemplos en Markdown. |
| [`pyproject.toml`](pyproject.toml) y [`uv.lock`](uv.lock) | Dependencias declaradas y versiones resueltas por `uv`. |

## Librerías y herramientas

| Librería o herramienta | Uso |
| --- | --- |
| FastAPI | API HTTP, validación de solicitudes y documentación OpenAPI. |
| Uvicorn | Servidor ASGI para ejecutar la API. |
| OpenAI SDK | Solicitudes al modelo y recepción de la respuesta por fragmentos. |
| Streamlit | Interfaz web del chat y la página de contexto. |
| HTTPX | Cliente HTTP de Streamlit para leer el flujo de respuesta. |
| Pydantic y Pydantic Settings | Modelos de entrada y salida y lectura de la configuración. |
| `uv` | Gestión del entorno virtual y de las dependencias. |

## Instalación y ejecución local

Se requiere Python 3.11 o superior, `uv` y una clave de API de OpenAI. Ejecuta los siguientes comandos desde la raíz del proyecto en PowerShell.

```powershell
uv sync --locked
if (-not (Test-Path .env)) { Copy-Item .env.example .env }
```

Completa `OPENAI_API_KEY` con tu clave y, si el `.env` incluye `ANTHROPIC_API_KEY`, elimina esa línea. La configuración actual usa el cliente OpenAI y valida las variables del archivo. Guarda la clave únicamente en tu configuración local.

| Variable | Valor de referencia | Uso |
| --- | --- | --- |
| `OPENAI_API_KEY` | Obligatoria | Credencial para llamar a OpenAI. |
| `LLM_MODEL` | `gpt-4o-mini` | Modelo utilizado para generar la estimación. |
| `LLM_PROVIDER` | `openai` | Identificador mostrado en la interfaz y devuelto por la API JSON. |
| `ESTIMATOR_API_BASE_URL` | `http://localhost:8000` | URL base que usa Streamlit para conectarse a FastAPI. |
| `APP_ENV` | `development` | Valor de entorno leído por la configuración. |
| `LOG_LEVEL` | `DEBUG` | Valor de nivel de registro leído por la configuración. |

1. Inicia FastAPI en una terminal.

   ```powershell
   .\.venv\Scripts\python.exe -m uvicorn app.main:app --reload
   ```

2. Inicia Streamlit en otra terminal.

   ```powershell
   .\.venv\Scripts\python.exe -m streamlit run streamlit_app.py
   ```

3. Abre el [chat en Streamlit](http://localhost:8501), pega una transcripción y envíala. Puedes comprobar la API en [Swagger UI](http://127.0.0.1:8000/docs) y con la ruta [`/health`](http://127.0.0.1:8000/health).

Los comandos usan directamente el Python de `.venv`, por lo que funcionan sin activar el entorno ni añadir `streamlit` o `uvicorn` al `PATH`. Si falla la recarga automática en Windows, ejecuta el comando de Uvicorn sin `--reload`.

## API de estimaciones

| Método y ruta | Respuesta |
| --- | --- |
| `GET /health` | JSON con `{"status":"healthy"}` si la aplicación responde. |
| `POST /api/v1/estimate` | JSON con `estimation`, `model` y `provider`. |
| `POST /api/v1/estimate_stream` | Fragmentos de texto con `Content-Type: text/plain`. |

Ambos endpoints `POST` requieren un cuerpo JSON con `transcription` de al menos 50 caracteres. En Postman, selecciona **Body → raw → JSON** y envía un cuerpo como este.

```json
{
  "transcription": "Necesitamos una aplicacion web para gestionar el inventario de tres tiendas, registrar traslados y recibir alertas por stock bajo."
}
```

Si recibes un `422`, revisa el campo `detail` de la respuesta. Asegúrate de que `transcription` esté en el cuerpo JSON y cumpla la longitud mínima.

Para ver el texto a medida que llega en PowerShell, usa `curl.exe -N`.

```powershell
$body = @{ transcription = 'Necesitamos una aplicacion web para gestionar inventario, registrar traslados y enviar alertas.' } | ConvertTo-Json -Compress
$body | curl.exe -N -H 'Content-Type: application/json' --data-binary '@-' 'http://127.0.0.1:8000/api/v1/estimate_stream'
```
