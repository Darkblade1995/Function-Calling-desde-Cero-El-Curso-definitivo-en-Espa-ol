import json
import httpx
import logging

from config import(
    WTTR_BASE_URL,
    FRANKFURTER_BASE_URL,
    COINGECKO_BASE_URL,
    SUPERHERO_BASE_URL,
    HTTP_TIMEOUT,
)


logger = logging.getLogger(__name__)


async def get_weather(city: str) -> str:
    logger.info(f"get_weather llamada con city={city}")
    try:
        async with httpx.AsyncClient(
            timeout=HTTP_TIMEOUT,
            follow_redirects=True
        ) as client:
            response = await client.get(
                f"{WTTR_BASE_URL}/{city}?format=j1"
            )
            response.raise_for_status()
            data = response.json()

            current = data["current_condition"][0]

            raw_data = {
                "city": city,
                "temp_c": current["temp_C"],
                "feels_like_c": current["FeelsLikeC"],
                "condition": current["weatherDesc"][0]["value"],
                "humidity": current["humidity"],
                "wind_kmh": current["windspeedKmph"]
            }
            return json.dumps(raw_data, ensure_ascii=False)
    except httpx.TimeoutException:
        return json.dumps({
            "error": f"Timeout al consultar el clima de {city}",
            "city": city
        })
    except Exception as e:
        return json.dumps({
           "error": f"No se pudo obtener el clima de {city}: {str(e)}",
           "city": city
        })


GET_WEATHER_PARAMS = {
    "city": {
        "origen": "LLaMA",
        "tipo": "str",
        "obligatorio": True,
        "ejemplo": "Barranquilla",
        "description": "Ciudad. El modelo la extrae del prompt"
    },
    "format": {
        "origen": "codigo",
        "tipo": "str",
        "obligatorio": True,
        "valor_fijo": "j1",
        "description": "Formato de respuesta de wttr.in. Siempre JSON. El modelo nunca lo decide."
    }
}    

async def get_exchange_rate(
        base: str,
        targets: list[str],
        date: str | None = None        
) -> str:
    try:
        endpoint = date if date else "latest"
        symbols = ",".join(targets)

        logger.info(
            f"get_exchange_rate llamada con base={base} "
            f"targets={targets} date={date} -> endopoint={endpoint}"
        )

        async with httpx.AsyncClient(
            timeout=HTTP_TIMEOUT,
            follow_redirects=True,
        ) as client:
            response = await client.get(
                f"{FRANKFURTER_BASE_URL}/{endpoint}",
                params={"base": base, "currencies": symbols}
            )
            response.raise_for_status()
            data = response.json()

            raw_data = {
                "base": data["base"],
                "date": data["date"],
                "rates": data["rates"],
            }
            return json.dumps(raw_data, ensure_ascii=False)
    except httpx.TimeoutException:
        return json.dumps({
            "error": f"Timeout al consultar tasas de {base}"
        })
    except Exception as e:
        return json.dumps({
            "error": f"No se pudo obtener la tasa de cambio: {str(e)}"
        })

GET_EXCHANGE_RATE_PARAMS = {
    "base": {
        "origen":      "LLaMA",
        "tipo":        "str",
        "obligatorio": True,
        "ejemplo":     "USD",
        "descripcion": "Moneda base. El modelo la extrae del prompt."
    },
    "targets": {
        "origen":      "LLaMA",
        "tipo":        "list[str]",
        "obligatorio": True,
        "ejemplo":     ["EUR", "GBP"],
        "descripcion": "Monedas destino. El modelo puede pasar varias."
    },
    "date": {
        "origen":      "LLaMA",
        "tipo":        "str | None",
        "obligatorio": False,
        "default":     None,
        "ejemplo":     "2025-01-01",
        "descripcion": "Fecha histórica. Opcional — si el modelo no la incluye, se usa la tasa actual."
    },
    "endpoint": {
        "origen":       "código",
        "tipo":         "str",
        "obligatorio":  True,
        "calculado_de": "date",
        "descripcion":  "Se construye internamente: 'latest' si no hay date, o la fecha exacta si la hay. El modelo nunca decide este valor."
    }
}



async def get_crypto_price(coins: list[str]) -> str:
    try:
        ids = ",".join(coins)

        logger.info(
            f"get_crypto_price llamada con coins={coins} ids={ids}"
        )

        async with httpx.AsyncClient(
            timeout=HTTP_TIMEOUT,
            follow_redirects=True
        ) as client:
            response = await client.get(
                f"{COINGECKO_BASE_URL}/simple/price",
                params={
                    "ids": ids,
                    "vs_currencies": "usd",
                }
            )
            response.raise_for_status()
            data = response.json()

            if not data:
                return json.dumps({
                    "error": f"No se encontraron precios para: {ids}"
                })
            return json.dumps(data, ensure_ascii=False)

    except httpx.TimeoutException:
        return json.dumps({
            "error": "Timeout al consultor precios de crypto"
        })
    except Exception as e:
        return json.dumps({
            "error": f"No se pudo obtener el precio: {str(e)}"
        })

GET_CRYPTO_PRICE_PARAMS = {
    "coins": {
        "origen":      "LLaMA",
        "tipo":        "list[str]",
        "obligatorio": True,
        "ejemplo":     ["bitcoin", "ethereum"],
        "descripcion": "IDs de CoinGecko. El modelo puede pasar varios en una sola llamada."
    },
    "vs_currencies": {
        "origen":      "código",
        "tipo":        "str",
        "obligatorio": True,
        "valor_fijo":  "usd",
        "descripcion": "Moneda de referencia. Siempre USD. El modelo nunca lo decide."
    }
}



SECCIONES_VALIDAS = {
    "powerstats", "biography",
    "appearence", "work", "connections"
}

async def get_superhero_info(
    name: str,
    secciones: list[str] | None = None,
    publisher: str | None = None,
    alignment: str | None = None,
) -> str:
    logger.info(
        f"get_superhero_info llamada con "
        f"name={name}, secciones={secciones}, "
        f"publisher={publisher}, alignment={alignment}"
    )
    try:
       async with httpx.AsyncClient(
           timeout=HTTP_TIMEOUT,
           follow_redirects=True
       ) as client:
            response = await client.get(
                f"{SUPERHERO_BASE_URL}/all.json"
            )
            response.raise_for_status()
            all_heroes = response.json()
       nombre_lower = name.lower()
       coincidencias = [
           h for h in all_heroes
           if nombre_lower in h.get("name", "").lower()
       ]

       if not coincidencias:
           return json.dumps({
               "error": f"No se encontro ningun personaje con el nombre ' {name} "
           }, ensure_ascii=False)

       if publisher:
           publisher_lower = publisher.lower()
           coincidencias = [
               h for h in coincidencias
               if publisher_lower in
                  h.get("biography", {})
                   .get("publisher", "").lower()
           ]
           if not coincidencias:
               return json.dumps({
                   "error": f"No se encontro '{name}' en la editorial '{publisher} "
               }, ensure_ascii=False)

       if alignment:
           alignment_lower = alignment.lower()
           coincidencias = [
               h for h in coincidencias
               if h.get("biography", {})
                   .get("alignment", "").lower()
                  == alignment_lower 
           ]
           if not coincidencias:
               return json.dumps({
                   "error": f"No se encontro '{name}' con alineacion '{alignment}' "
               }, ensure_ascii=False)

       heroe = coincidencias[0]

       if secciones:
           secciones_perdidas = set(secciones) & SECCIONES_VALIDAS
       else:
           secciones_perdidas = SECCIONES_VALIDAS

       raw_data = {
            "name": heroe.get("name"),
            "publisher": heroe.get("biography", {}).get("publisher"),
            "alignment": heroe.get("biography", {}).get("alignment"),
        }

       for seccion in secciones_perdidas:
           if seccion in heroe:
               raw_data[seccion] = heroe[seccion]

       if len(coincidencias) > 1:
           raw_data["aviso"] = (
               f"Se encontraron {len(coincidencias)} "
               f"personajes con '{name}'."
               f"Mostrando el primero: {heroe.get('name')}."              
           )

       return json.dumps(raw_data, ensure_ascii=False)
    except httpx.TimeoutException:
        return json.dumps({
            "error": "Timeout al consultar la base de superheroes"
        })
    except Exception as e:
        return json.dumps({
            "error": f"No se pudo obtener info de '{name}': {str(e)}" 
        })

GET_SUPERHERO_INFO_PARAMS = {
    "name": {
        "origen":      "LLaMA",
        "tipo":        "str",
        "obligatorio": True,
        "ejemplo":     "Batman",
        "descripcion": "Nombre del personaje. Búsqueda parcial: 'bat' encuentra 'Batman', 'Batgirl', etc."
    },
    "secciones": {
        "origen":      "LLaMA",
        "tipo":        "list[str] | None",
        "obligatorio": False,
        "default":     None,
        "ejemplo":     ["powerstats", "biography"],
        "descripcion": "Secciones a devolver: powerstats, biography, appearance, work, connections. Si no se especifica: devuelve todas."
    },
    "publisher": {
        "origen":      "LLaMA",
        "tipo":        "str | None",
        "obligatorio": False,
        "default":     None,
        "ejemplo":     "DC Comics",
        "descripcion": "Editorial. Filtro opcional. Búsqueda parcial: 'Marvel' encuentra 'Marvel Comics'."
    },
    "alignment": {
        "origen":      "LLaMA",
        "tipo":        "str | None",
        "obligatorio": False,
        "default":     None,
        "ejemplo":     "good",
        "descripcion": "Alineación moral. Filtro opcional. Valores: 'good', 'bad', 'neutral'."
    }
}

USUARIOS_SIMULADOS = {
    "user_basico": "basico",
    "user_premium": "premium",
}

VARIABLES_PERMITIDAS_POR_NIVEL = {
    "basico": {"temperature_2m", "weathercode"},
    "premium": {
        "temperature_2m", "weathercode",
        "windspeed_10m", "relative_humidity_2m",
        "precipitation", "pressure_msl"
    },
}

OPENMETEO_BASE_URL = "https://api.open-meteo.com/v1/forecast"


async def consultar_clima_avanzado(
    query_params: dict,
    usuario_id: str        
) -> str:
    logger.info(
        f"consultar_clima_avanzado llamada con "
        f"query_params={query_params}, "
        f"usuario_id={usuario_id}"
    )

    nivel_acceso = USUARIOS_SIMULADOS.get(usuario_id)
    if nivel_acceso is None:
        return json.dumps({
            "error": f"Usuario '{usuario_id}' no reconocido"
        })


    PARAMS_PROHIBIDOS = {
        "apikey", "key", "token",
        "usuario_id", "user_id",
        "admin", "debug", "internal"
    }

    params_sospechosos = set(query_params.keys() & PARAMS_PROHIBIDOS)
    if params_sospechosos:
        return json.dumps({
            "error": f"Parametros no permitidos detectados: {list(params_sospechosos)}"
        })

    params_finales = dict(query_params)
    variables_omitidas = []

    if "hourly" in params_finales:
        permitidas = VARIABLES_PERMITIDAS_POR_NIVEL[nivel_acceso]
        solicitadas = set(str(params_finales["hourly"]).split(","))
        validas = solicitadas & permitidas
        rechazadas = solicitadas - permitidas

        if not validas:
            return json.dumps({
                "error": f"Ninguna variable permitida para nivel '{nivel_acceso}'",
                "variables_rechazadas": list(rechazadas)
            })

        params_finales["hourly"] = ",".join(validas)
        variables_omitidas = list(rechazadas)

    try:
        async with httpx.AsyncClient(
            timeout=HTTP_TIMEOUT,
            follow_redirects=True
        ) as client:
            response = await client.get(
                OPENMETEO_BASE_URL,
                params=params_finales
            )
            response.raise_for_status()
            data = response.json()

        resultado = {
            "usuario": usuario_id,
            "nivel_acceso": nivel_acceso,
            "query_params_recibidos": query_params,
            "query_enviados": params_finales,
            "datos": data.get("hourly", data)
        }

        if variables_omitidas:
            resultado["aviso"] = f"Variables omitidas por permisos: {variables_omitidas}"

        return json.dumps(resultado, ensure_ascii=False)

    except httpx.TimeoutException:
        return json.dumps({"error": "Timeout al consultar clima avanzado"})
    except Exception as e:
        return json.dumps({"error": f"Error consultando clima: {str(e)}"})


GET_CLIMA_AVANZADO_PARAMS = {
    "query_params": {
        "origen":      "LLaMA",
        "tipo":        "dict",
        "obligatorio": True,
        "ejemplo": {
            "latitude":  4.7110,
            "longitude": -74.0721,
            "hourly":    "temperature_2m,windspeed_10m"
        },
        "descripcion": (
            "Diccionario completamente libre que el modelo arma. "
            "Incluye latitude, longitude, y cualquier variable climática. "
            "El desarrollador no anticipa cada combinación. "
            "El código filtra con 3 capas de seguridad."
        )
    },
    "usuario_id": {
        "origen":      "código",
        "tipo":        "str",
        "obligatorio": True,
        "descripcion": (
            "Parámetro de seguridad. Nunca aparece en TOOLS_CATALOG. "
            "Inyectado por execute_tool() después de que el modelo ya armó sus argumentos."
        )
    }
}

TOOLS_REGISTRY: dict = {
    "get_weather": get_weather,
    "get_exchange_rate": get_exchange_rate,
    "get_crypto_price": get_crypto_price,
    "get_superhero_info": get_superhero_info,
    "consultar_clima_avanzado": consultar_clima_avanzado,
}


ALL_PARAMS_MAP: dict =  {
    "get_weather": GET_WEATHER_PARAMS,
    "get_exchange_rate": GET_EXCHANGE_RATE_PARAMS,
    "get_crypto_price": GET_CRYPTO_PRICE_PARAMS,
    "get_superhero_info": GET_SUPERHERO_INFO_PARAMS,
    "consultar_clima_avanzado": GET_CLIMA_AVANZADO_PARAMS,       
}
    



            

              


        



    

    
    
    

              
                 
            
              
           
                













            