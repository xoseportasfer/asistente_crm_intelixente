import streamlit as st
from langchain_ollama import ChatOllama
from langchain_core.messages import HumanMessage
import json
import re


# ─────────────────────────────────────────────
# CONFIG
# ─────────────────────────────────────────────

st.set_page_config(
    page_title="Analizador de Cláusulas Abusivas",
    page_icon="⚖️🚨",
    layout="wide"
)

st.title("⚖️🚨 Analizador de Cláusulas Abusivas en Contratos de Adhesión")


# ─────────────────────────────────────────────
# PROMPT
# ─────────────────────────────────────────────

PROMPT_ABUSIVE_CLAUSES = """
Eres un abogado experto en derecho de consumo y protección al consumidor en múltiples jurisdicciones.

Tu tarea es analizar contratos de adhesión e identificar cláusulas potencialmente abusivas.

Debes:
- detectar cláusulas abusivas o desequilibradas
- justificar cada hallazgo
- citar normativa aplicable (GDPR, Directivas UE, leyes locales de consumo)
- proponer redacción alternativa más equilibrada

INSTRUCCIÓN CRÍTICA:
Responde ÚNICAMENTE con JSON válido.
Sin markdown. Sin texto adicional.

CONTRATO:
{contract}

JURISDICCIÓN:
{jurisdiction}

ESTRUCTURA OBLIGATORIA:

{{
  "resumen_general": "visión general del contrato y nivel de riesgo",

  "nivel_riesgo_global": "Bajo / Medio / Alto / Crítico",

  "clausulas_detectadas": [
    {{
      "clausula_original": "texto literal de la cláusula",
      "tipo_problema": "limitación de responsabilidad / penalización excesiva / renuncia de derechos / falta de transparencia",
      "riesgo": "explicación del problema",
      "normativa_aplicable": [
        "Directiva 93/13/CEE",
        "Ley de consumo aplicable en la jurisdicción"
      ],
      "referencia_legal": "artículo o principio concreto",
      "redaccion_alternativa": "versión corregida más equilibrada",
      "nivel_abusividad": "Bajo / Medio / Alto / Nulo"
    }}
  ],

  "clausulas_neutrales": [
    "cláusula 1",
    "cláusula 2"
  ],

  "recomendaciones_generales": [
    "recomendación 1",
    "recomendación 2"
  ],

  "banderas_rojas": [
    "riesgo crítico 1",
    "riesgo crítico 2"
  ]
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

    lines = []

    lines.append("# ⚖️🚨 Análisis de Cláusulas Abusivas\n")

    lines.append("## 📌 Resumen general")
    lines.append(str(data.get("resumen_general", "")))

    lines.append("\n## 🚨 Nivel de riesgo global")
    lines.append(str(data.get("nivel_riesgo_global", "")))

    lines.append("\n## ⚠️ Cláusulas detectadas")

    for c in data.get("clausulas_detectadas", []):

        lines.append("\n### Cláusula")
        lines.append(c.get("clausula_original", ""))

        lines.append("**Tipo de problema:** " + str(c.get("tipo_problema", "")))
        lines.append("**Riesgo:** " + str(c.get("riesgo", "")))
        lines.append("**Normativa aplicable:** " + str(c.get("normativa_aplicable", [])))
        lines.append("**Referencia legal:** " + str(c.get("referencia_legal", "")))
        lines.append("**Redacción alternativa:** " + str(c.get("redaccion_alternativa", "")))
        lines.append("**Nivel de abusividad:** " + str(c.get("nivel_abusividad", "")))

    lines.append("\n## 📄 Cláusulas neutrales")
    for n in data.get("clausulas_neutrales", []):
        lines.append(f"- {n}")

    lines.append("\n## 📌 Recomendaciones")
    for r in data.get("recomendaciones_generales", []):
        lines.append(f"- {r}")

    lines.append("\n## 🚩 Banderas rojas")
    for b in data.get("banderas_rojas", []):
        lines.append(f"- {b}")

    return "\n".join(lines)


# ─────────────────────────────────────────────
# UI
# ─────────────────────────────────────────────

contract = st.text_area(
    "Contrato de adhesión",
    height=300,
    placeholder="Pega aquí términos de servicio, contrato de alquiler, préstamo, etc."
)

jurisdiction = st.selectbox(
    "Jurisdicción",
    ["España", "Francia", "Alemania", "México", "Argentina", "UE (general)"]
)


# ─────────────────────────────────────────────
# GENERACIÓN
# ─────────────────────────────────────────────

if st.button("⚖️ Analizar contrato", disabled=not contract):

    llm = load_llm()

    prompt = PROMPT_ABUSIVE_CLAUSES.format(
        contract=contract,
        jurisdiction=jurisdiction
    )

    response = llm.invoke([
        HumanMessage(content=prompt)
    ])

    data = parse_json(response.content)

    if not data:
        st.error("No se pudo analizar el contrato.")
        st.code(response.content)
        st.stop()

    st.success("Análisis completado correctamente")

    # ─────────────────────────────
    # VISUALIZACIÓN
    # ─────────────────────────────

    st.subheader("📌 Resumen")
    st.write(data.get("resumen_general", ""))

    st.subheader("🚨 Riesgo global")
    st.write(data.get("nivel_riesgo_global", ""))

    st.subheader("⚠️ Cláusulas detectadas")
    st.write(data.get("clausulas_detectadas", []))

    st.subheader("📄 Neutrales")
    st.write(data.get("clausulas_neutrales", []))

    st.subheader("📌 Recomendaciones")
    st.write(data.get("recomendaciones_generales", []))

    st.subheader("🚩 Banderas rojas")
    st.write(data.get("banderas_rojas", []))


    # ─────────────────────────────
    # EXPORT
    # ─────────────────────────────

    md = generate_markdown(data)

    col1, col2 = st.columns(2)

    with col1:
        st.download_button(
            "📥 Descargar JSON",
            data=json.dumps(data, indent=2, ensure_ascii=False),
            file_name="clauses_analysis.json",
            mime="application/json"
        )

    with col2:
        st.download_button(
            "📥 Descargar Markdown",
            data=md,
            file_name="clauses_analysis.md",
            mime="text/markdown"
        )