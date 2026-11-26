import json
import os
from pathlib import Path
from typing import Any, Callable, Optional
from dotenv import load_dotenv
from openai import OpenAI
import pandas as pd

from src import metrics

BASE_DIR = Path(__file__).resolve().parent.parent
ENV_PATH = BASE_DIR / ".env"

OPENROUTER_BASE_URL = "https://openrouter.ai/api/v1"
DEFAULT_MODEL = "openrouter/free"


def _get_openrouter_settings() -> tuple[str, str]:
    load_dotenv(ENV_PATH, override=True)
    api_key = os.getenv("OPENROUTER_API_KEY", "").strip().strip('"').strip("'")
    model = (
        os.getenv("OPENROUTER_MODEL", DEFAULT_MODEL)
        .strip()
        .strip('"')
        .strip("'")
        or DEFAULT_MODEL
    )
    return api_key, model


def _get_client(api_key: str) -> OpenAI:
    if not api_key:
        raise ValueError(
            "OPENROUTER_API_KEY não encontrada. Verifique o arquivo .env na raiz do projeto."
        )
    return OpenAI(
        base_url=OPENROUTER_BASE_URL,
        api_key=api_key,
        timeout=30.0,
    )

TOOLS_SCHEMA: list[dict[str, Any]] = [
    {
        "type": "function",
        "function": {
            "name": "get_total_revenue",
            "description": "Retorna a receita total de pedidos concluídos, opcionalmente filtrada por categorias e canais de venda.",
            "parameters": {
                "type": "object",
                "properties": {
                    "categories": {"type": "array", "items": {"type": "string"}},
                    "channels": {"type": "array", "items": {"type": "string"}},
                },
                "required": [],
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "get_total_orders",
            "description": "Retorna a quantidade total de pedidos concluídos.",
            "parameters": {
                "type": "object",
                "properties": {
                    "categories": {"type": "array", "items": {"type": "string"}},
                    "channels": {"type": "array", "items": {"type": "string"}},
                },
                "required": [],
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "get_average_ticket",
            "description": "Retorna o ticket médio (receita média por pedido) dos pedidos concluídos.",
            "parameters": {
                "type": "object",
                "properties": {
                    "categories": {"type": "array", "items": {"type": "string"}},
                    "channels": {"type": "array", "items": {"type": "string"}},
                },
                "required": [],
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "get_unique_customers",
            "description": "Retorna o número de clientes únicos em pedidos concluídos.",
            "parameters": {
                "type": "object",
                "properties": {
                    "categories": {"type": "array", "items": {"type": "string"}},
                    "channels": {"type": "array", "items": {"type": "string"}},
                },
                "required": [],
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "get_cancellation_rate",
            "description": "Retorna a taxa de cancelamento (%) e contagem de pedidos cancelados sobre o total de pedidos.",
            "parameters": {
                "type": "object",
                "properties": {
                    "categories": {"type": "array", "items": {"type": "string"}},
                    "channels": {"type": "array", "items": {"type": "string"}},
                },
                "required": [],
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "get_average_revenue_by_city",
            "description": "Retorna a receita média por cidade considerando pedidos concluídos.",
            "parameters": {
                "type": "object",
                "properties": {
                    "categories": {"type": "array", "items": {"type": "string"}},
                    "channels": {"type": "array", "items": {"type": "string"}},
                },
                "required": [],
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "get_revenue_by_channel",
            "description": "Retorna a receita total agrupada por canal de venda para pedidos concluídos.",
            "parameters": {
                "type": "object",
                "properties": {
                    "categories": {"type": "array", "items": {"type": "string"}},
                    "channels": {"type": "array", "items": {"type": "string"}},
                },
                "required": [],
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "get_revenue_by_month",
            "description": "Retorna a evolução da receita mês a mês (year_month) para pedidos concluídos.",
            "parameters": {
                "type": "object",
                "properties": {
                    "categories": {"type": "array", "items": {"type": "string"}},
                    "channels": {"type": "array", "items": {"type": "string"}},
                },
                "required": [],
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "get_top_cities_by_revenue",
            "description": "Retorna as cidades com maior receita total em pedidos concluídos.",
            "parameters": {
                "type": "object",
                "properties": {
                    "top_n": {"type": "integer", "default": 5},
                    "categories": {"type": "array", "items": {"type": "string"}},
                    "channels": {"type": "array", "items": {"type": "string"}},
                },
                "required": [],
            },
        },
    },

    {
    "type": "function",
    "function": {
        "name": "get_sales_summary",
        "description": "Retorna os principais indicadores consolidados de vendas (receita total, pedidos concluídos, ticket médio, clientes únicos e taxa de cancelamento), opcionalmente filtrados por categorias e canais.",
        "parameters": {
            "type": "object",
            "properties": {
                "categories": {"type": "array", "items": {"type": "string"}},
                "channels": {"type": "array", "items": {"type": "string"}},
            },
            "required": [],
        },
    },
},

]


def _build_tool_registry(df: pd.DataFrame) -> dict[str, Callable[..., Any]]:
    return {
        "get_total_revenue": lambda **kw: metrics.get_total_revenue(df, **kw),
        "get_total_orders": lambda **kw: metrics.get_total_orders(df, **kw),
        "get_average_ticket": lambda **kw: metrics.get_average_ticket(df, **kw),
        "get_unique_customers": lambda **kw: metrics.get_unique_customers(df, **kw),
        "get_cancellation_rate": lambda **kw: metrics.get_cancellation_rate(df, **kw),
        "get_average_revenue_by_city": lambda **kw: metrics.get_average_revenue_by_city(df, **kw),
        "get_revenue_by_channel": lambda **kw: metrics.get_revenue_by_channel(df, **kw),
        "get_revenue_by_month": lambda **kw: metrics.get_revenue_by_month(df, **kw),
        "get_top_cities_by_revenue": lambda **kw: metrics.get_top_cities_by_revenue(df, **kw),
        "get_sales_summary": metrics.get_sales_summary,
    }


def ask_data_pilot(
    question: str,
    df: pd.DataFrame,
    active_categories: Optional[list[str]] = None,
    active_channels: Optional[list[str]] = None,
) -> tuple[str, list[str]]:
    api_key, model = _get_openrouter_settings()
    if not api_key:
        return (
            "Chave `OPENROUTER_API_KEY` não encontrada no arquivo `.env`. Configure sua chave para usar o chat.",
            [],
        )

    client = _get_client(api_key)

    registry = _build_tool_registry(df)

    filter_note = ""
    if active_categories or active_channels:
        filter_note = (
            f" Filtros ativos no painel: categorias={active_categories or 'todas'}, "
            f"canais={active_channels or 'todos'}."
        )

    messages: list[dict[str, Any]] = [
        {
            "role": "system",
            "content": (
                "Você é o assistente analítico do Data Pilot. "
                "NUNCA calcule ou invente números sozinho: chame sempre as ferramentas disponíveis "
                "para obter os valores exatos calculados em Python e responda em português claro e objetivo."
                + filter_note
            ),
        },
        {"role": "user", "content": question},
    ]

    called_tools: list[str] = []

    response = client.chat.completions.create(
        model=model,
        messages=messages,
        tools=TOOLS_SCHEMA,
        tool_choice="auto",
    )

    msg = response.choices[0].message
    tool_calls = msg.tool_calls or []

    if tool_calls:
        messages.append(msg.model_dump())
        for call in tool_calls:
            fn_name = call.function.name
            called_tools.append(fn_name)
            raw_args = call.function.arguments or "{}"
            try:
                args = json.loads(raw_args)
            except json.JSONDecodeError:
                args = {}

            # Se o usuário não especificou categoria/canal na pergunta mas há filtro ativo no painel, aplica se não vier explícito
            if active_categories and "categories" not in args:
                args["categories"] = active_categories
            if active_channels and "channels" not in args:
                args["channels"] = active_channels

            handler = registry.get(fn_name)
            tool_result = handler(**args) if handler else {"erro": f"Ferramenta '{fn_name}' não encontrada."}

            messages.append(
                {
                    "role": "tool",
                    "tool_call_id": call.id,
                    "content": json.dumps(tool_result, ensure_ascii=False),
                }
            )

        second_response = client.chat.completions.create(
            model=model,
            messages=messages,
        )
        final_text = second_response.choices[0].message.content or "Não foi possível gerar a explicação."
        return final_text, called_tools

    return msg.content or "Não foi possível responder à pergunta.", called_tools