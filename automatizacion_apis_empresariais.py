import streamlit as st
from langchain_ollama import ChatOllama
from langchain_core.messages import HumanMessage
import json
import re


# ─────────────────────────────────────────────
# CONFIG
# ─────────────────────────────────────────────

st.set_page_config(
    page_title="Motor GenAI para APIs Empresariales",
    page_icon="🔗🤖",
    layout="wide"
)

st.title("🔗🤖 Motor GenAI para Automatización de APIs Empresariales")


# ─────────────────────────────────────────────
# PROMPT
# ─────────────────────────────────────────────

PROMPT_API_ENGINE = """
Eres un ingeniero senior experto en APIs REST y GraphQL y automatización empresarial.

Tu tarea es convertir instrucciones en lenguaje natural en llamadas API estructuradas y ejecutables.

INSTRUCCIÓN CRÍTICA:
Responde ÚNICAMENTE con JSON válido.
Sin markdown. Sin texto adicional.

DESCRIPCIÓN EN LENGUAJE NATURAL:
{instruction}

CONTEXTO DE SISTEMA:
{context}

ESTRUCTURA OBLIGATORIA:

{{
  "intencion": "qué quiere hacer el usuario",

  "tipo_api": "REST / GraphQL",

  "endpoint_principal": "/api/ejemplo",

  "metodo": "GET / POST / PUT / DELETE",

  "payload": {{
    "param1": "valor",
    "param2": "valor"
  }},

  "query_graphql": "query o mutation si aplica",

  "headers": {{
    "Authorization": "Bearer TOKEN",
    "Content-Type": "application/json"
  }},

  "pasos_ejecucion": [
    "paso 1",
    "paso 2",
    "paso 3"
  ],

  "validaciones": [
    "validación 1",
    "validación 2"
  ],

  "riesgos": [
    "riesgo de ejecución 1",
    "riesgo de seguridad 2"
  ],

  "respuesta_esperada": "qué debería devolver la API"
}}
"""


# ─────────────────────────────────────────────
# LLM
# ─────────────────────────────────────────────

def load_llm():
    return ChatOllama(
        model="mistral",
        temperature=0.2
    )


# ─────────────────────────────────────────────
# PARSER JSON
# ─────────────────────────────────────────────

def parse_json(raw: str):
    try:
        clean = raw.strip()

        if "```" in clean:
            clean = max(clean.split("```"), key=len)

        start = clean.find("{")
        end = clean.rfind("}") + 1

        if start == -1 or end <= 0:
            return {}

        clean = clean[start:end]

        clean = re.sub(r",\s*}", "}", clean)
        clean = re.sub(r",\s*]", "]", clean)

        return json.loads(clean)

    except Exception:
        return {}


# ─────────────────────────────────────────────
# MARKDOWN EXPORT
# ─────────────────────────────────────────────

def generate_markdown(data: dict):

    def safe(obj):
        """Convierte cualquier cosa a string seguro para markdown"""
        if isinstance(obj, (dict, list)):
            return json.dumps(obj, indent=2, ensure_ascii=False)
        return str(obj) if obj is not None else ""

    lines = []

    lines.append("# 🔗🤖 API GenAI Engine\n")

    lines.append("## 🎯 Intención")
    lines.append(safe(data.get("intencion")))

    lines.append("\n## ⚙️ Tipo de API")
    lines.append(safe(data.get("tipo_api")))

    lines.append("\n## 🌐 Endpoint")
    lines.append(safe(data.get("endpoint_principal")))

    lines.append("\n## 📡 Método")
    lines.append(safe(data.get("metodo")))

    lines.append("\n## 📦 Payload")
    lines.append(safe(data.get("payload")))

    lines.append("\n## 🔎 Query GraphQL")
    lines.append(safe(data.get("query_graphql")))

    lines.append("\n## 📋 Pasos de ejecución")
    for p in data.get("pasos_ejecucion", []):
        lines.append(f"- {safe(p)}")

    lines.append("\n## ✅ Validaciones")
    for v in data.get("validaciones", []):
        lines.append(f"- {safe(v)}")

    lines.append("\n## ⚠️ Riesgos")
    for r in data.get("riesgos", []):
        lines.append(f"- {safe(r)}")

    lines.append("\n## 📤 Respuesta esperada")
    lines.append(safe(data.get("respuesta_esperada")))

    return "\n".join(lines)


# ─────────────────────────────────────────────
# UI
# ─────────────────────────────────────────────

instruction = st.text_area(
    "Instrucción en lenguaje natural",
    height=200,
    placeholder="Ej: crea un cliente en el CRM, actualiza su email y asigna un vendedor..."
)

context = st.text_area(
    "Contexto de sistema (APIs disponibles)",
    height=200,
    placeholder="Ej: CRM API, ERP API, endpoints disponibles, autenticación..."
)


# ─────────────────────────────────────────────
# GENERACIÓN
# ─────────────────────────────────────────────

if st.button("🔗 Generar llamada API", disabled=not instruction):

    llm = load_llm()

    prompt = PROMPT_API_ENGINE.format(
        instruction=instruction,
        context=context
    )

    response = llm.invoke([
        HumanMessage(content=prompt)
    ])

    data = parse_json(response.content)

    if not data:
        st.error("No se pudo generar la llamada API.")
        st.code(response.content)
        st.stop()

    st.success("API generada correctamente")

    # ─────────────────────────────
    # VISUALIZACIÓN
    # ─────────────────────────────

    st.subheader("🎯 Intención")
    st.write(data.get("intencion", ""))

    st.subheader("🌐 Endpoint")
    st.write(data.get("endpoint_principal", ""))

    st.subheader("📡 Método")
    st.write(data.get("metodo", ""))

    st.subheader("📦 Payload")
    st.json(data.get("payload", {}))

    st.subheader("🔎 GraphQL")
    st.write(data.get("query_graphql", ""))

    st.subheader("⚠️ Riesgos")
    st.write(data.get("riesgos", []))

    st.subheader("📋 Pasos")
    st.write(data.get("pasos_ejecucion", []))

    # ─────────────────────────────
    # EXPORT
    # ─────────────────────────────

    md = generate_markdown(data)

    col1, col2 = st.columns(2)

    with col1:
        st.download_button(
            "📥 Descargar JSON",
            data=json.dumps(data, indent=2, ensure_ascii=False),
            file_name="api_call.json",
            mime="application/json"
        )

    with col2:
        st.download_button(
            "📥 Descargar Markdown",
            data=md,
            file_name="api_call.md",
            mime="text/markdown"
        )