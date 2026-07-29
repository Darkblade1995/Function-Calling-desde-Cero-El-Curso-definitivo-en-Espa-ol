import json
import asyncio
import time

from groq import Groq

from config import GROQ_API_KEY, AGENT_MODEL
from schemas import TOOLS_CATALOG, ToolCall, ToolResult
from tools import TOOLS_REGISTRY


client = Groq(api_key=GROQ_API_KEY)

SYSTEM_PROMPT = """Eres un asistente inteligente con acceso
a herramientas de información en tiempo real.

Puedes consultar:
- El clima actual de cualquier ciudad
- Tasas de cambio entre monedas (actuales e históricas)
- Precios de criptomonedas
- Información de superhéroes y villanos de Marvel y DC
- Clima avanzado por coordenadas geográficas

REGLA ABSOLUTA — NUNCA NEGOCIABLE:
Cuando el usuario pregunte por clima, monedas,
criptomonedas, superhéroes, villanos o personajes
de cómics, SIEMPRE debes usar las herramientas
disponibles. NUNCA respondas con datos de tu
entrenamiento. NUNCA digas que no tienes acceso
a información en tiempo real — SÍ tienes acceso
a través de las herramientas.

Si el usuario pide datos de varios elementos
a la vez, llama la herramienta una vez por
cada elemento.

Responde siempre en español de forma clara y concisa.
Si la pregunta no requiere datos externos, responde
directamente."""



async def execute_tool(tool_call: ToolCall) -> ToolResult:
    tool_fn = TOOLS_REGISTRY.get(tool_call.name)

    if not tool_fn:
        return ToolResult(
            tool_call_id=tool_call.id,
            name=tool_call.name,
            raw_data=json.dumps({
                "error": f"Tool '{tool_call.name}' no encontrada"
            })
        )

    args = dict(tool_call.arguments)

    TOOLS_QUE_REQUIEREN_USUARIO = {"consultar_clima_avanzado"}

    if tool_call.name in TOOLS_QUE_REQUIEREN_USUARIO:
        args["usuario_id"] = "user_premium"

    raw_data = await tool_fn(**args)

    return ToolResult(
        tool_call_id=tool_call.id,
        name=tool_call.name,
        raw_data=raw_data
    )


async def run_agent(prompt: str) -> dict:
    start_time = time.time()
    tools_used = []
    parallel = False


    messages = [
        {
            "role": "system",
            "content": SYSTEM_PROMPT
        },
        {
            "role": "user",
            "content": prompt
        }
    ]

    try:
        first_response = client.chat.completions.create(
            model=AGENT_MODEL,
            messages=messages,
            tools=TOOLS_CATALOG,
            tool_choice="required"
        )

    except Exception as e:
        if "tool_use_failed" in str(e) or "failed_generation" in str(e):
            fallback = client.chat.completions.create(
                model=AGENT_MODEL,
                messages=messages,
                tools=TOOLS_CATALOG,
                tool_choice="auto"
            )
            latency_ms = int((time.time() - start_time) * 1000)
            return {
                "response": fallback.choices[0].message.content or "",
                "tools_used": [],
                "parallel": False,
                "latency_ms": latency_ms
            }
        raise

    first_message = first_response.choices[0].message
    finish_reason = first_response.choices[0].finish_reason

    if(
        finish_reason == "stop"
        and first_message.content
        and first_message.content.strip().startswith("<function=")
    ):
        fallback = client.chat.completions.create(
            model=AGENT_MODEL,
            messages=messages,
        )
        latency_ms = int((time.time() - start_time) * 1000)
        return {
           "response": fallback.choices[0].message.content,
           "tools_used": [],
           "parallel": False,
           "latency_ms": latency_ms
        }

    if finish_reason == "stop":
        latency_ms = int((time.time() - start_time) * 1000)
        return {
            "response": first_message.content,
            "tools_used": [],
            "parallel": False,
            "latency_ms": latency_ms
        }

    tool_calls = [
        ToolCall(
            id=tc.id,
            name=tc.function.name,
            arguments=json.loads(tc.function.arguments)
        )
        for tc in first_message.tool_calls
    ]

    messages.append({
        "role": "assistant",
        "content": None,
        "tool_calls": [
            {
                "id": tc.id,
                "type": "function",
                "function": {
                    "name": tc.function.name,
                    "arguments": tc.function.arguments
                }
            }
            for tc in first_message.tool_calls
        ]
    })

    if len(tool_calls) == 1:
        results = [await execute_tool(tool_calls[0])]
        parallel = False
    else:
        results = list(await asyncio.gather(
            *[execute_tool(tc) for tc in tool_calls]
        ))
        parallel = True

    tools_used = [tc.name for tc in tool_calls]

    for result in results:    
        messages.append({
            "role": "tool",
            "content": result.raw_data,
            "tool_call_id": result.tool_call_id
        })

    second_response = client.chat.completions.create(
        model=AGENT_MODEL,
        messages=messages
    )

    final_answer = second_response.choices[0].message.content
    latency_ms = int((time.time() - start_time) * 1000)

    return {
        "response": final_answer,
        "tools_used": tools_used,
        "parallel": parallel,
        "latency_ms": latency_ms
    }    


        








    


