import streamlit as st
from langchain_ollama import ChatOllama
from langchain_core.messages import HumanMessage
import json
import re


# ─────────────────────────────────────────────
# CONFIG
# ─────────────────────────────────────────────

st.set_page_config(
    page_title="Orquestador de Sistemas Legacy con IA",
    page_icon="🏗️🔗",
    layout="wide"
)

st.title("🏗️🔗 Sistema de Orquestación de Workflows entre Sistemas Legacy")


# ─────────────────────────────────────────────
# PROMPT
# ─────────────────────────────────────────────

PROMPT_LEGACY_ORCHESTRATION = """
Eres un arquitecto de integración empresarial experto en sistemas legacy, APIs modernas, middleware y automatización con IA.

Tu tarea es diseñar workflows que conecten sistemas legacy con APIs modernas.

INSTRUCCIÓN CRÍTICA:
Responde ÚNICAMENTE con JSON válido.
Sin markdown. Sin texto adicional.

CONTEXTO DEL PROCESO:
{process_description}

SISTEMAS DISPONIBLES:
{systems_context}

OBJETIVO DE INTEGRACIÓN:
{goal}

ESTRUCTURA OBLIGATORIA:

{{
  "resumen_orquestacion": "Descripción general del flujo de integración",

  "sistemas_implicados": [
    "Sistema legacy 1",
    "API moderna 1"
  ],

  "arquitectura": {{
    "patron": "ETL / ESB / Event-driven / API Gateway / Hybrid",
    "middleware": "herramienta o capa intermedia recomendada",
    "protocolo": "SOAP / REST / FTP / DB direct / MQ"
  }},

  "flujo_ejecucion": [
    {{
      "orden": 1,
      "origen": "sistema legacy",
      "destino": "API moderna",
      "accion": "qué ocurre en este paso"
    }}
  ],

  "transformaciones_datos": [
    "mapping de campos",
    "normalización de formatos",
    "conversión de estructuras"
  ],

  "integraciones_api": [
    {{
      "endpoint": "/api/example",
      "metodo": "POST/GET",
      "descripcion": "uso del endpoint"
    }}
  ],

  "manejo_errores": [
    "reintentos",
    "cola de mensajes",
    "fallback manual"
  ],

  "riesgos": [
    "latencia entre sistemas",
    "incompatibilidad de formatos",
    "dependencia de sistemas legacy"
  ],

  "recomendaciones": [
    "mejora 1",
    "mejora 2",
    "mejora 3"
  ],

  "nivel_automatizacion": "Bajo / Medio / Alto"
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

    def safe(x):
        if isinstance(x, (dict, list)):
            return json.dumps(x, indent=2, ensure_ascii=False)
        return str(x or "")

    lines = []

    lines.append("# 🏗️🔗 Orquestación de Sistemas Legacy\n")

    lines.append("## 📌 Resumen")
    lines.append(safe(data.get("resumen_orquestacion")))

    lines.append("\n## 🧩 Sistemas implicados")
    for s in data.get("sistemas_implicados", []):
        lines.append(f"- {safe(s)}")

    lines.append("\n## 🏛️ Arquitectura")
    lines.append(safe(data.get("arquitectura")))

    lines.append("\n## 🔁 Flujo de ejecución")
    for f in data.get("flujo_ejecucion", []):
        lines.append(
            f"- {f.get('orden')} | {f.get('origen')} → {f.get('destino')} : {f.get('accion')}"
        )

    lines.append("\n## 🔄 Transformaciones de datos")
    for t in data.get("transformaciones_datos", []):
        lines.append(f"- {safe(t)}")

    lines.append("\n## 🔌 Integraciones API")
    for a in data.get("integraciones_api", []):
        lines.append(
            f"- {a.get('metodo')} {a.get('endpoint')} | {a.get('descripcion')}"
        )

    lines.append("\n## ⚠️ Manejo de errores")
    for e in data.get("manejo_errores", []):
        lines.append(f"- {safe(e)}")

    lines.append("\n## 🚨 Riesgos")
    for r in data.get("riesgos", []):
        lines.append(f"- {safe(r)}")

    lines.append("\n## 📌 Recomendaciones")
    for r in data.get("recomendaciones", []):
        lines.append(f"- {safe(r)}")

    lines.append("\n## 📊 Nivel de automatización")
    lines.append(safe(data.get("nivel_automatizacion")))

    return "\n".join(lines)


# ─────────────────────────────────────────────
# UI
# ─────────────────────────────────────────────

process_description = st.text_area(
    "Descripción del proceso legacy",
    height=200,
    placeholder="Describe el proceso entre sistemas antiguos y modernos..."
)

systems_context = st.text_area(
    "Sistemas disponibles",
    height=200,
    placeholder="Ej: AS400, SAP ECC, Oracle DB, APIs REST modernas..."
)

goal = st.selectbox(
    "Objetivo de integración",
    [
        "Migración progresiva",
        "Sincronización de datos",
        "Automatización de procesos",
        "Modernización híbrida",
        "Integración en tiempo real"
    ]
)


# ─────────────────────────────────────────────
# GENERACIÓN
# ─────────────────────────────────────────────

if st.button("🏗️ Generar orquestación", disabled=not process_description):

    llm = load_llm()

    prompt = PROMPT_LEGACY_ORCHESTRATION.format(
        process_description=process_description,
        systems_context=systems_context,
        goal=goal
    )

    response = llm.invoke([
        HumanMessage(content=prompt)
    ])

    data = parse_json(response.content)

    if not data:
        st.error("No se pudo generar la orquestación.")
        st.code(response.content)
        st.stop()

    st.success("Orquestación generada correctamente")

    # ─────────────────────────────
    # VISUALIZACIÓN
    # ─────────────────────────────

    st.subheader("📌 Resumen")
    st.write(data.get("resumen_orquestacion", ""))

    st.subheader("🧩 Sistemas")
    st.write(data.get("sistemas_implicados", []))

    st.subheader("🏛️ Arquitectura")
    st.write(data.get("arquitectura", {}))

    st.subheader("🔁 Flujo")
    st.write(data.get("flujo_ejecucion", []))

    st.subheader("⚠️ Riesgos")
    st.write(data.get("riesgos", []))

    st.subheader("📌 Recomendaciones")
    st.write(data.get("recomendaciones", []))

    # ─────────────────────────────
    # EXPORT
    # ─────────────────────────────

    md = generate_markdown(data)

    col1, col2 = st.columns(2)

    with col1:
        st.download_button(
            "📥 Descargar JSON",
            data=json.dumps(data, indent=2, ensure_ascii=False),
            file_name="orquestacion_legacy.json",
            mime="application/json"
        )

    with col2:
        st.download_button(
            "📥 Descargar Markdown",
            data=md,
            file_name="orquestacion_legacy.md",
            mime="text/markdown"
        )