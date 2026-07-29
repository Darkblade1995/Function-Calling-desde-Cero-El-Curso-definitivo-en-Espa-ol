from pydantic import BaseModel, Field


class AskRequest(BaseModel):
    prompt: str = Field(
        ...,
        min_length=1,
        max_length=1000,
        description="La pregunta del usuario al agente"
    )


class AskResponse(BaseModel):
    response: str
    tools_used: list[str]
    parallel: bool
    latency_ms: int

class ToolInfo(BaseModel):
    name: str
    description: str
    parameters: list[str]
    example: str

class ToolsResponse(BaseModel):
    tools: list[ToolInfo]
    total: int

class HealthResponse(BaseModel):
    status: str
    model: str

class ToolCall(BaseModel):
    id: str
    name: str 
    arguments: dict


class ToolResult(BaseModel):
    tool_call_id: str
    name: str
    raw_data: str



TOOLS_CATALOG = [
    {
        "type": "function",
        "function": {
            "name": "get_weather",
            "description": (
                "Obtiene el clima actual de una ciudad. "
                "Usar cuando el usuario pregunte por temperatura, "
                "clima, tiempo, lluvia o condiciones atmosfericas."
            ),
            "parameters": {
                "type": "object",
                "properties": {
                    "city": {
                        "type": "string",
                        "description": (
                            "Nombre de la ciudad. "
                            "Ejemplos: 'Barranquilla', 'Bogota', 'Miami'"
                        )
                    }
                },
                "required": ["city"]
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "get_exchange_rate",
            "description": (
                "Obtiene la tasa de cambio entre monedas. "
                "Usar cuando el usuario pregunte por el precio "
                "del dolar, euro, libra u otras monedas. "
                "Tambien sirve para tasas historicas con fecha."
            ),
            "parameters": {
                "type": "object",
                "properties": {
                    "base": {
                        "type": "string",
                        "description": (
                            "Moneda base en codigo ISO 4217. "
                            "Ejemplos: 'USD', 'EUR', 'GBP'"
                        )
                    },
                    "targets": {
                        "type": "array",
                        "items": {"type": "string"},
                        "description": (
                            "Lista de monedas destino. "
                            "Ejemplos: ['EUR', 'GBP', 'JPY']"
                        )
                    },
                    "date": {
                        "type": "string",
                        "description": (
                            "Fecha en formato YYYY-MM-DD. "
                            "Opcional. Si no se pasa: usa tasa actual."
                        )
                    }
                },
                "required": ["base", "targets"]
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "get_crypto_price",
            "description": (
                "Obtiene el precio actual en USD de una o mas "
                "criptomonedas. Usar cuando el usuario pregunte "
                "por Bitcoin, Ethereum, Solana u otras cryptos."
            ),
            "parameters": {
                "type": "object",
                "properties": {
                    "coins": {
                        "type": "array",
                        "items": {"type": "string"},
                        "description": (
                            "Lista de IDs de CoinGecko. "
                            "Ejemplos: ['bitcoin', 'ethereum', 'solana']"
                        )
                    }
                },
                "required": ["coins"]
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "get_superhero_info",
            "description": (
                "Busca informacion de superheroes y villanos "
                "de Marvel, DC y otros universos. "
                "Usar cuando el usuario pregunte por poderes, "
                "biografia, apariencia, trabajo o conexiones "
                "de cualquier personaje de comics. "
                "Permite filtrar por editorial y alineacion moral. "
                "Permite elegir que secciones de informacion devolver."
            ),
            "parameters": {
                "type": "object",
                "properties": {
                    "name": {
                        "type": "string",
                        "description": (
                            "Nombre del personaje a buscar. "
                            "Ejemplos: 'Batman', 'Spider-Man', "
                            "'Joker', 'Iron Man', 'Wonder Woman'"
                        )
                    },
                    "secciones": {
                        "type": "array",
                        "items": {"type": "string"},
                        "description": (
                            "Secciones de informacion a devolver. "
                            "Opciones: 'powerstats', 'biography', "
                            "'appearance', 'work', 'connections'. "
                            "Si no se especifica: devuelve todas."
                        )
                    },
                    "publisher": {
                        "type": "string",
                        "description": (
                            "Editorial del personaje. Opcional. "
                            "Ejemplos: 'Marvel Comics', 'DC Comics'"
                        )
                    },
                    "alignment": {
                        "type": "string",
                        "description": (
                            "Alineacion moral. Opcional. "
                            "Valores posibles: 'good', 'bad', 'neutral'"
                        )
                    }
                },
                "required": ["name"]
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "consultar_clima_avanzado",
            "description": (
                "Consulta clima detallado con parametros completamente "
                "dinamicos. El modelo arma query_params libremente "
                "incluyendo coordenadas y variables climaticas. "
                "El sistema aplica filtros de seguridad automaticamente. "
                "Usar cuando el usuario pida datos especificos de clima "
                "como viento, humedad, precipitacion, presion, o cuando "
                "proporcione coordenadas. "
                "IMPORTANTE: usuario_id es gestionado internamente, "
                "no lo incluyas como argumento."
            ),
            "parameters": {
                "type": "object",
                "properties": {
                    "query_params": {
                        "type": "object",
                        "description": (
                            "Diccionario completamente libre que el modelo arma. "
                            "Debe incluir latitude, longitude, y las variables "
                            "climaticas que el usuario pida. "
                            "Ejemplo: "
                            "{\"latitude\": 4.71, \"longitude\": -74.07, "
                            "\"hourly\": \"temperature_2m,windspeed_10m\"}"
                        )
                    }
                },
                "required": ["query_params"]
            }
        }
    },
]




          
