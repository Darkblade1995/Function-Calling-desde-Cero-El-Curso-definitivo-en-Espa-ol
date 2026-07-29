from fastapi import FastAPI, HTTPException

from config import AGENT_MODEL
from schemas import (
    AskRequest,
    AskResponse,
    ToolInfo,
    ToolsResponse,
    HealthResponse,
    TOOLS_CATALOG,
)
from agent import run_agent
from tools import ALL_PARAMS_MAP
from pathlib import Path


app = FastAPI(
    title="functionCallingAgent",
    description="Agente con Function calling Nativo - LLaMA 3 70b via Groq.",
    version="1.0.0",
)

@app.post("/ask", response_model=AskResponse)
async def ask(request: AskRequest) -> AskResponse:
    try:
        result = await run_agent(request.prompt)
        return AskResponse(
            response=result["response"],
            tools_used=result["tools_used"],
            parallel=result["parallel"],
            latency_ms=result["latency_ms"],
        )
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Error en el agente: {str(e)}"
        )

@app.get("/tools", response_model=ToolsResponse)
async def get_tools() -> ToolsResponse:
    examples = {
        "get_weather": "¿Como esta el clima en Barranquilla?",
        "get_exchange_rate": "¿A cuanto esta el dolar hoy en pesos",
        "get_crypto_price": "¿Cuanto vale Bitcoin y Ethereum?",
        "get_superhero_info": "¿Cuales son los poderes de Batman?",
        "consultar_clima_avanzado": "Dame temperatura en Bogota (lat 4.71, lon -74.07)",
    }

    tools = [
        ToolInfo(
            name=tool["function"]["name"],
            description=tool["function"]["description"],
            parameters=list(
                tool["function"]["parameters"]["properties"].keys()
            ),
            example=examples.get(
                tool["function"]["name"],
                "Sin ejemplo"
            ),
        )
        for tool in TOOLS_CATALOG
    ]

    return ToolsResponse(tools=tools, total=len(tools))



@app.get("/params")
async def get_all_params():
    resultado = {}
    for tool_name, params in ALL_PARAMS_MAP.items():
        llama ={}
        codigo = {}
        for param_name, param_info in params.items():
            if param_info["origen"] == "LLaMA":
                llama[param_name] = param_info
            else:
                codigo[param_name] = param_info
        resultado[tool_name] = {
            "llama_decide": llama,
            "codigo_inyecta": codigo,
        }
    return {
        "total_tools": len(resultado),
        "params": resultado,
    }


@app.get("/logs")
async def get_logs():
    log_path = Path("functionCallingAgent.log")
    if not log_path.exists():
        raise HTTPException(
            status_code=404,
            detail="Archivo de log no encontrado"
        )
    lineas = log_path.read_text(encoding="utf-8", errors="ignore").splitlines()
    lineas = lineas[-50:]
    return {
        "total": len(lineas),
        "entries": lineas
    }



@app.get("/health", response_model=HealthResponse)
async def health() -> HealthResponse:
    return HealthResponse(status="ok", model=AGENT_MODEL)


