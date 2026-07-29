import os
from dotenv import load_dotenv
import logging


load_dotenv()

GROQ_API_KEY: str = os.getenv("GROQ_API_KEY", "")

if not GROQ_API_KEY:
    raise ValueError(
        "\n\n GROQ_API_KEY no esta definida.\n"
        " Agregala al archivo .env\n"
        " GROQ_API_KEY=gsk_tu_key_aqui\n"
    )

AGENT_MODEL: str = os.getenv(
    "AGENT_MODEL",
    "llama-3.3-70b-versatile"
)


HTTP_TIMEOUT: int = 10

WTTR_BASE_URL: str = "https://wttr.in"
FRANKFURTER_BASE_URL: str = "https://api.frankfurter.dev/v1"
COINGECKO_BASE_URL: str = "https://api.coingecko.com/api/v3"
SUPERHERO_BASE_URL: str = "https://cdn.jsdelivr.net/gh/akabab/superhero-api@0.3.0/api"


logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s | %(levelname)s | %(name)s | %(message)s",
    datefmt="%H:%M:%S",
    handlers=[
        logging.StreamHandler(),
        logging.FileHandler("functionCallingAgent.log", encoding="utf-8")
    ]
)