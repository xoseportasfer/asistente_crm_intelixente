import streamlit as st
from langchain_ollama import ChatOllama
from langchain_core.messages import HumanMessage
import json
import re


# ─────────────────────────────────────────────
# CONFIG
# ─────────────────────────────────────────────

st.set_page_config(
    page_title="Copiloto de Automatización End-to-End",
    page_icon="🔁🤖",
    layout="wide"
)

st.title("🔁🤖 Copiloto de Automatización de Procesos End-to-End")


# ─────────────────────────────────────────────
# PROMPT
# ─────────────────────────────────────────────

PROMPT_E2E = """
Eres un arquitecto senior de automatización empresarial y diseño de workflows end-to-end.

Tu tarea es diseñar automatizaciones completas desde entrada de negocio hasta ejecución en sistemas reales.

INSTRUCCIÓN CRÍTICA:
Responde ÚNICAMENTE con JSON válido.
Sin markdown. Sin texto adicional.

DESCRIPCIÓN DEL PROCESO:
{process}

SISTEMAS DISPONIBLES:
{systems}

OBJETIVO DE NEGOCIO:
{objective}

ESTRUCTURA OBLIGATORIA:

{{
  "resumen_proceso": "explicación completa del workflow end-to-end",

  "entrada": {{
    "tipo": "evento / formulario / API / email / batch",
    "descripcion": "origen del proceso"
  }},

  "salidas": [
    "sistema destino 1",
    "sistema destino 2"
  ],

  "workflow": [
    {{
      "paso": 1,
      "tipo": "trigger / transformacion / decision / accion",
      "sistema": "CRM / ERP / API / DB / middleware",
      "descripcion": "qué ocurre en este paso"
    }}
  ],

  "reglas_negocio": [
    "regla 1",
    "regla 2"
  ],

  "decision_logic": [
    {{
      "condicion": "si ocurre X",
      "accion": "entonces hacer Y"
    }}
  ],

  "integraciones": [
    {{
      "sistema": "nombre",
      "tipo": "REST / SOAP / DB / Event / File",
      "accion": "qué hace la integración"
    }}
  ],

  "transformacion_datos": [
    "mapping de campos",
    "normalización",
    "validación de datos"
  ],

  "manejo_errores": [
    "reintentos automáticos",
    "fallback manual",
    "logging centralizado"
  ],

  "riesgos": [
    "riesgo técnico",
    "riesgo de negocio"
  ],

  "optimizaciones": [
    "mejora 1",
    "mejora 2"
  ],

  "nivel_automatizacion": "Baja / Media / Alta / Total"
}}
"""


# ─────────────────────────────────────────────
# LLM
# ─────────────────────────────────────────────

def load_llm():
    return ChatOllama(
        model="mistral",
        temperature=0.3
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

    lines.append("# 🔁🤖 Automatización End-to-End\n")

    lines.append("## 📌 Resumen proceso")
    lines.append(safe(data.get("resumen_proceso")))

    lines.append("\n## 📥 Entrada")
    lines.append(safe(data.get("entrada")))

    lines.append("\n## 📤 Salidas")
    for s in data.get("salidas", []):
        lines.append(f"- {s}")

    lines.append("\n## 🔁 Workflow")
    for w in data.get("workflow", []):
        lines.append(
            f"- Paso {w.get('paso')} | {w.get('tipo')} | {w.get('sistema')} → {w.get('descripcion')}"
        )

    lines.append("\n## 📊 Reglas de negocio")
    for r in data.get("reglas_negocio", []):
        lines.append(f"- {r}")

    lines.append("\n## ⚖️ Lógica de decisión")
    for d in data.get("decision_logic", []):
        lines.append(f"- IF {d.get('condicion')} THEN {d.get('accion')}")

    lines.append("\n## 🔌 Integraciones")
    for i in data.get("integraciones", []):
        lines.append(f"- {i.get('sistema')} ({i.get('tipo')}): {i.get('accion')}")

    lines.append("\n## 🔄 Transformación de datos")
    for t in data.get("transformacion_datos", []):
        lines.append(f"- {t}")

    lines.append("\n## ⚠️ Manejo de errores")
    for e in data.get("manejo_errores", []):
        lines.append(f"- {e}")

    lines.append("\n## 🚨 Riesgos")
    for r in data.get("riesgos", []):
        lines.append(f"- {r}")

    lines.append("\n## 🚀 Optimizaciones")
    for o in data.get("optimizaciones", []):
        lines.append(f"- {o}")

    lines.append("\n## 📊 Nivel de automatización")
    lines.append(safe(data.get("nivel_automatizacion")))

    return "\n".join(lines)


# ─────────────────────────────────────────────
# UI
# ─────────────────────────────────────────────

process = st.text_area(
    "Describe el proceso de negocio",
    height=200,
    placeholder="Ej: cuando llega un pedido, validar stock, crear factura y notificar..."
)

systems = st.text_area(
    "Sistemas disponibles",
    height=150,
    placeholder="CRM, ERP, APIs, email, DB, webhooks, etc."
)

objective = st.selectbox(
    "Objetivo",
    [
        "Automatización total",
        "Reducir intervención manual",
        "Optimización de procesos",
        "Integración de sistemas",
        "Digitalización end-to-end"
    ]
)


# ─────────────────────────────────────────────
# GENERACIÓN
# ─────────────────────────────────────────────

if st.button("🔁 Generar workflow E2E", disabled=not process):

    llm = load_llm()

    prompt = PROMPT_E2E.format(
        process=process,
        systems=systems,
        objective=objective
    )

    response = llm.invoke([
        HumanMessage(content=prompt)
    ])

    data = parse_json(response.content)

    if not data:
        st.error("No se pudo generar el workflow end-to-end.")
        st.code(response.content)
        st.stop()

    st.success("Workflow generado correctamente")

    # ─────────────────────────────
    # VISUALIZACIÓN
    # ─────────────────────────────

    st.subheader("📌 Resumen")
    st.write(data.get("resumen_proceso", ""))

    st.subheader("📥 Entrada")
    st.write(data.get("entrada", {}))

    st.subheader("📤 Salidas")
    st.write(data.get("salidas", []))

    st.subheader("🔁 Workflow")
    st.write(data.get("workflow", []))

    st.subheader("⚠️ Riesgos")
    st.write(data.get("riesgos", []))

    st.subheader("🚀 Optimizaciones")
    st.write(data.get("optimizaciones", []))


    # ─────────────────────────────
    # EXPORT
    # ─────────────────────────────

    md = generate_markdown(data)

    col1, col2 = st.columns(2)

    with col1:
        st.download_button(
            "📥 Descargar JSON",
            data=json.dumps(data, indent=2, ensure_ascii=False),
            file_name="workflow_e2e.json",
            mime="application/json"
        )

    with col2:
        st.download_button(
            "📥 Descargar Markdown",
            data=md,
            file_name="workflow_e2e.md",
            mime="text/markdown"
        )