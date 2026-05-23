import streamlit as st
from langchain_ollama import ChatOllama
from langchain_core.messages import HumanMessage
import json
import re


# ─────────────────────────────────────────────
# CONFIG
# ─────────────────────────────────────────────

st.set_page_config(
    page_title="Asistente de Troubleshooting de Integraciones",
    page_icon="🧩🛠️",
    layout="wide"
)

st.title("🧩🛠️ Asistente de Troubleshooting de Integraciones")


# ─────────────────────────────────────────────
# PROMPT
# ─────────────────────────────────────────────

PROMPT_TROUBLESHOOT = """
Eres un ingeniero senior experto en integración de sistemas, APIs, ETL, middleware y debugging de flujos de datos.

Tu tarea es analizar problemas de integración y proponer:
1. causa raíz probable
2. diagnóstico paso a paso
3. solución técnica
4. código corregido si aplica

INSTRUCCIÓN CRÍTICA:
Responde ÚNICAMENTE con JSON válido.
Sin markdown. Sin texto adicional.

PROBLEMA DESCRITO:
{problem}

CONTEXTO DE INTEGRACIÓN:
{context}

ESTRUCTURA OBLIGATORIA:

{{
  "resumen_problema": "explicación corta del problema detectado",

  "causa_raiz_probable": [
    "causa 1",
    "causa 2"
  ],

  "diagnostico_paso_a_paso": [
    "paso 1",
    "paso 2",
    "paso 3"
  ],

  "impacto": [
    "qué sistemas afecta",
    "qué datos se pierden o alteran"
  ],

  "solucion_propuesta": [
    "acción correctiva 1",
    "acción correctiva 2"
  ],

  "codigo_corregido": "ejemplo de código o configuración corregida",

  "mejoras_recomendadas": [
    "logging",
    "retry logic",
    "validación de schema"
  ],

  "nivel_criticidad": "Bajo / Medio / Alto / Crítico"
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
        text = raw.strip()

        if "```" in text:
            text = max(text.split("```"), key=len)

        matches = re.findall(r"\{.*\}", text, re.DOTALL)

        if not matches:
            return {}

        json_str = max(matches, key=len)

        json_str = re.sub(r",\s*}", "}", json_str)
        json_str = re.sub(r",\s*]", "]", json_str)

        return json.loads(json_str)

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

    lines.append("# 🧩🛠️ Troubleshooting de Integraciones\n")

    lines.append("## 📌 Resumen del problema")
    lines.append(safe(data.get("resumen_problema")))

    lines.append("\n## 🔍 Causa raíz")
    for c in data.get("causa_raiz_probable", []):
        lines.append(f"- {c}")

    lines.append("\n## 🧪 Diagnóstico paso a paso")
    for d in data.get("diagnostico_paso_a_paso", []):
        lines.append(f"- {d}")

    lines.append("\n## ⚠️ Impacto")
    for i in data.get("impacto", []):
        lines.append(f"- {i}")

    lines.append("\n## 🛠️ Solución propuesta")
    for s in data.get("solucion_propuesta", []):
        lines.append(f"- {s}")

    lines.append("\n## 💻 Código corregido")
    lines.append(safe(data.get("codigo_corregido")))

    lines.append("\n## 🚀 Mejoras recomendadas")
    for m in data.get("mejoras_recomendadas", []):
        lines.append(f"- {m}")

    lines.append("\n## 📊 Criticidad")
    lines.append(safe(data.get("nivel_criticidad")))

    return "\n".join(lines)


# ─────────────────────────────────────────────
# UI
# ─────────────────────────────────────────────

problem = st.text_area(
    "Describe el problema de integración",
    height=200,
    placeholder="Ej: los datos no llegan a Salesforce desde el API, algunos campos vienen vacíos..."
)

context = st.text_area(
    "Contexto de integración",
    height=150,
    placeholder="Ej: API REST, Kafka, ETL, Zapier, n8n, bases de datos, microservicios..."
)


# ─────────────────────────────────────────────
# GENERACIÓN
# ─────────────────────────────────────────────

if st.button("🛠️ Analizar problema", disabled=not problem):

    llm = load_llm()

    prompt = PROMPT_TROUBLESHOOT.format(
        problem=problem,
        context=context
    )

    response = llm.invoke([
        HumanMessage(content=prompt)
    ])

    data = parse_json(response.content)

    if not data:
        st.error("No se pudo analizar el problema de integración.")
        st.code(response.content)
        st.stop()

    st.success("Diagnóstico generado correctamente")

    # ─────────────────────────────
    # VISUALIZACIÓN
    # ─────────────────────────────

    st.subheader("📌 Resumen")
    st.write(data.get("resumen_problema", ""))

    st.subheader("🔍 Causa raíz")
    st.write(data.get("causa_raiz_probable", []))

    st.subheader("🧪 Diagnóstico")
    st.write(data.get("diagnostico_paso_a_paso", []))

    st.subheader("🛠️ Solución")
    st.write(data.get("solucion_propuesta", []))

    st.subheader("💻 Código corregido")
    st.code(data.get("codigo_corregido", ""))

    st.subheader("🚀 Mejoras")
    st.write(data.get("mejoras_recomendadas", []))


    # ─────────────────────────────
    # EXPORT
    # ─────────────────────────────

    md = generate_markdown(data)

    col1, col2 = st.columns(2)

    with col1:
        st.download_button(
            "📥 Descargar JSON",
            data=json.dumps(data, indent=2, ensure_ascii=False),
            file_name="troubleshooting.json",
            mime="application/json"
        )

    with col2:
        st.download_button(
            "📥 Descargar Markdown",
            data=md,
            file_name="troubleshooting.md",
            mime="text/markdown"
        )