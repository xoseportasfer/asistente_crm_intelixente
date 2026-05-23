import streamlit as st
from langchain_ollama import ChatOllama
from langchain_core.messages import HumanMessage
import json
import re


# ─────────────────────────────────────────────
# CONFIG
# ─────────────────────────────────────────────

st.set_page_config(
    page_title="Asistente IA para CRM Inteligente",
    page_icon="📊🤖",
    layout="wide"
)

st.title("📊🤖 Asistente IA para CRM Inteligente")


# ─────────────────────────────────────────────
# PROMPT
# ─────────────────────────────────────────────

PROMPT_CRM = """
Eres un experto en ventas B2B, CRM y estrategia comercial.

Tu tarea es analizar clientes y oportunidades para sugerir acciones de ventas, seguimiento y cierre.

INSTRUCCIÓN CRÍTICA:
Responde ÚNICAMENTE con JSON válido.
Sin markdown. Sin texto adicional.

DATOS DEL CLIENTE / CRM:
{crm_data}

OBJETIVO COMERCIAL:
{goal}

ESTRUCTURA OBLIGATORIA:

{{
  "resumen_cliente": "Perfil resumido del cliente",

  "estado_oportunidad": "Frío / Tibio / Caliente / Cierre próximo",

  "probabilidad_cierre": "0-100%",

  "insights_principales": [
    "insight 1",
    "insight 2",
    "insight 3"
  ],

  "acciones_recomendadas": [
    {{
      "accion": "contactar / demo / seguimiento / propuesta",
      "descripcion": "qué hacer exactamente",
      "prioridad": "Alta / Media / Baja"
    }}
  ],

  "riesgos_perdida": [
    "riesgo de pérdida 1",
    "riesgo de pérdida 2"
  ],

  "oportunidades_detectadas": [
    "upsell",
    "cross-sell",
    "expansión"
  ],

  "mensaje_sugerido_cliente": "mensaje comercial recomendado",

  "proximo_paso": "acción concreta inmediata"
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
# PARSER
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

    lines = []

    lines.append("# 📊🤖 CRM Inteligente - Análisis de Cliente\n")

    lines.append("## 📌 Resumen cliente")
    lines.append(data.get("resumen_cliente", ""))

    lines.append("\n## 📈 Estado de oportunidad")
    lines.append(data.get("estado_oportunidad", ""))

    lines.append("\n## 🎯 Probabilidad de cierre")
    lines.append(str(data.get("probabilidad_cierre", "")))

    lines.append("\n## 🧠 Insights")
    for i in data.get("insights_principales", []):
        lines.append(f"- {i}")

    lines.append("\n## 🚀 Acciones recomendadas")
    for a in data.get("acciones_recomendadas", []):
        lines.append(
            f"- {a.get('accion','')} | {a.get('descripcion','')} "
            f"(Prioridad: {a.get('prioridad','')})"
        )

    lines.append("\n## ⚠️ Riesgos de pérdida")
    for r in data.get("riesgos_perdida", []):
        lines.append(f"- {r}")

    lines.append("\n## 💡 Oportunidades")
    for o in data.get("oportunidades_detectadas", []):
        lines.append(f"- {o}")

    lines.append("\n## ✉️ Mensaje sugerido")
    lines.append(data.get("mensaje_sugerido_cliente", ""))

    lines.append("\n## 📌 Próximo paso")
    lines.append(data.get("proximo_paso", ""))

    return "\n".join(lines)


# ─────────────────────────────────────────────
# UI
# ─────────────────────────────────────────────

crm_data = st.text_area(
    "Datos del CRM / Cliente",
    height=300,
    placeholder="Ej: empresa, sector, interacciones, emails, pipeline..."
)

goal = st.selectbox(
    "Objetivo comercial",
    [
        "Cerrar venta",
        "Hacer upsell",
        "Recuperar cliente",
        "Generar reunión",
        "Reducir churn"
    ]
)


# ─────────────────────────────────────────────
# GENERACIÓN
# ─────────────────────────────────────────────

if st.button("📊 Analizar cliente CRM", disabled=not crm_data):

    llm = load_llm()

    prompt = PROMPT_CRM.format(
        crm_data=crm_data,
        goal=goal
    )

    response = llm.invoke([
        HumanMessage(content=prompt)
    ])

    data = parse_json(response.content)

    if not data:
        st.error("No se pudo generar el análisis CRM.")
        st.code(response.content)
        st.stop()

    st.success("Análisis CRM generado correctamente")

    # ─────────────────────────────
    # VISUALIZACIÓN
    # ─────────────────────────────

    st.subheader("📌 Resumen cliente")
    st.write(data.get("resumen_cliente", ""))

    st.subheader("📈 Estado")
    st.write(data.get("estado_oportunidad", ""))

    st.subheader("🎯 Probabilidad de cierre")
    st.write(data.get("probabilidad_cierre", ""))

    st.subheader("🧠 Insights")
    st.write(data.get("insights_principales", []))

    st.subheader("🚀 Acciones")
    st.write(data.get("acciones_recomendadas", []))

    st.subheader("⚠️ Riesgos")
    st.write(data.get("riesgos_perdida", []))

    st.subheader("💡 Oportunidades")
    st.write(data.get("oportunidades_detectadas", []))

    st.subheader("✉️ Mensaje sugerido")
    st.write(data.get("mensaje_sugerido_cliente", ""))

    st.subheader("📌 Próximo paso")
    st.write(data.get("proximo_paso", ""))


    # ─────────────────────────────
    # EXPORT
    # ─────────────────────────────

    md = generate_markdown(data)

    col1, col2 = st.columns(2)

    with col1:
        st.download_button(
            "📥 Descargar JSON",
            data=json.dumps(data, indent=2, ensure_ascii=False),
            file_name="crm_analysis.json",
            mime="application/json"
        )

    with col2:
        st.download_button(
            "📥 Descargar Markdown",
            data=md,
            file_name="crm_analysis.md",
            mime="text/markdown"
        )