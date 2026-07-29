# Mini Agente FC — Function Calling Nativo

Agente de IA construido con **LLaMA 3.3 70B** (vía Groq) y **FastAPI**, capaz de decidir de forma autónoma qué herramientas usar, construir sus propios parámetros a partir de lenguaje natural, ejecutar múltiples consultas en paralelo, y responder con datos reales en tiempo real.

Este proyecto es la base del tutorial en el canal **Programando con Lucho**.

---

## ¿Qué hace este proyecto?

En lugar de responder con datos de entrenamiento (que pueden estar desactualizados), el agente:

1. Lee tu pregunta en español.
2. Decide de forma autónoma qué herramienta necesita.
3. Construye los parámetros de la herramienta a partir del lenguaje natural.
4. Ejecuta una o varias herramientas — en paralelo si es necesario.
5. Genera una respuesta en español con datos reales del momento exacto en que preguntas.

---

## Arquitectura


mini_agent/
│
├── .env GROQ_API_KEY + AGENT_MODEL
├── config.py URLs base, timeout, logging
├── schemas.py Modelos Pydantic + TOOLS_CATALOG
├── tools.py Las 5 tools — funciones async que llaman APIs externas
├── agent.py Pipeline de 8 pasos — orquesta LLM y tools
├── main.py FastAPI — endpoints HTTP
├── pyproject.toml Dependencias
└── uv.lock Versiones exactas

---

## Las 5 Herramientas

| Tool | API | Patrón que demuestra |
|---|---|---|
| `get_weather` | wttr.in | Caso base — 1 parámetro simple |
| `get_exchange_rate` | frankfurter.dev | Parámetro opcional + lógica condicional |
| `get_crypto_price` | CoinGecko | Lista de items en una sola llamada |
| `get_superhero_info` | superhero-api | Múltiples parámetros con combinación autónoma |
| `consultar_clima_avanzado` | Open-Meteo | Dict libre + capas de seguridad inyectadas |

---

## Stack Tecnológico

- **Modelo:** LLaMA 3.3 70B vía [Groq](https://groq.com)
- **Framework:** FastAPI + Python 3.12
- **Cliente HTTP:** httpx (async)
- **Validación:** Pydantic v2
- **Concurrencia:** asyncio (`gather()` para ejecución paralela)
- **Gestión de dependencias:** [uv](https://github.com/astral-sh/uv)

---

## Instalación

### 1. Instalar uv

**Linux / macOS:**
```bash
curl -LsSf https://astral.sh/uv/install.sh | sh
```

**Windows (PowerShell):**
```powershell
powershell -ExecutionPolicy ByPass -c "irm https://astral.sh/uv/install.ps1 | iex"
```

### 2. Clonar el repositorio

```bash
git clone https://github.com/tu-usuario/mini-agent-fc.git
cd mini-agent-fc
```

### 3. Instalar dependencias

```bash
uv sync
```

### 4. Configurar variables de entorno

Crea un archivo `.env` en la raíz del proyecto:

```dotenv
GROQ_API_KEY=gsk_tu_key_aqui
AGENT_MODEL=llama-3.3-70b-versatile
```

Obtén tu API Key gratuita en [console.groq.com](https://console.groq.com).

### 5. Arrancar el servidor

```bash
uv run uvicorn main:app --reload --port 8000
```

Abre Swagger en tu navegador:

http://127.0.0.1:8000/docs

---

## Endpoints

| Endpoint | Método | Descripción |
|---|---|---|
| `/ask` | POST | Ejecuta el agente — recibe un prompt, devuelve la respuesta |
| `/tools` | GET | Lista todas las herramientas disponibles |
| `/params` | GET | Muestra qué parámetros decide el LLM vs cuáles inyecta el código |
| `/logs` | GET | Últimas 50 líneas del log — evidencia de las decisiones del modelo |
| `/health` | GET | Estado del servidor y modelo activo |

---

## Ejemplos de uso

```json
{"prompt": "¿Cómo está el clima en Barranquilla?"}
```

```json
{"prompt": "¿Cuánto vale Bitcoin y qué temperatura hace en Manizales?"}
```

```json
{"prompt": "Dame los poderes de Batman"}
```

```json
{"prompt": "Dame el clima avanzado de Bogotá, latitud 4.71, longitud -74.07, con temperatura y viento"}
```

---

## El patrón de seguridad

La quinta herramienta (`consultar_clima_avanzado`) demuestra el patrón de separación entre **parámetros de negocio** (que decide el LLM) y **parámetros de seguridad** (que inyecta el código):

```python
async def consultar_clima_avanzado(
    query_params: dict,   # El LLM lo arma libremente
    usuario_id:   str     # Inyectado por el código — el LLM nunca lo ve
) -> str:
```

El modelo nunca controla `usuario_id`. Aunque el usuario intente manipular el prompt, ese parámetro siempre lo inyecta `execute_tool()` después de que el LLM ya construyó sus argumentos.

---

## Licencia

MIT

---

## Autor

**Fernando Agamez** — Programando con Lucho

