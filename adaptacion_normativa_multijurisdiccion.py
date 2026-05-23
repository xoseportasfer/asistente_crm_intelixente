import streamlit as st
from langchain_ollama import ChatOllama
from langchain_core.messages import HumanMessage
import json
import re


# ─────────────────────────────────────────────
# CONFIG
# ─────────────────────────────────────────────

st.set_page_config(
    page_title="Adaptación Normativa Multi-Jurisdicción",
    page_icon="⚖️🌍",
    layout="wide"
)

st.title("⚖️🌍 Asistente de Adaptación Normativa Multi-Jurisdicción")


# ─────────────────────────────────────────────
# PROMPT
# ─────────────────────────────────────────────

PROMPT_MULTI_JURISDICTION = """
Eres un abogado internacional experto en adaptación normativa y compliance multi-jurisdicción.

Tu tarea es analizar un documento legal y adaptarlo simultáneamente a las jurisdicciones seleccionadas.

Debes:
- detectar incompatibilidades legales
- identificar cláusulas faltantes
- proponer modificaciones
- adaptar terminología jurídica
- indicar riesgos regulatorios

INSTRUCCIÓN CRÍTICA:
Responde ÚNICAMENTE con JSON válido.
Sin markdown. Sin texto adicional.

TIPO DOCUMENTO:
{document_type}

DOCUMENTO:
{document}

JURISDICCIONES:
{jurisdictions}

ESTRUCTURA OBLIGATORIA:

{{
  "resumen_documento": "explicación general del documento",

  "analisis_global": [
    "hallazgo general 1",
    "hallazgo general 2"
  ],

  "adaptaciones_por_jurisdiccion": [
    {{
      "jurisdiccion": "España",

      "compatibilidad": "Alta / Media / Baja",

      "cambios_necesarios": [
        "cambio 1",
        "cambio 2"
      ],

      "clausulas_faltantes": [
        "cláusula 1",
        "cláusula 2"
      ],

      "riesgos_legales": [
        "riesgo 1",
        "riesgo 2"
      ],

      "version_adaptada": "fragmento legal adaptado"
    }}
  ],

  "comparativa_normativa": [
    {{
      "tema": "protección de datos",
      "España": "GDPR + LOPDGDD",
      "Francia": "GDPR + CNIL",
      "Alemania": "BDSG",
      "México": "LFPDPPP",
      "Argentina": "Ley 25.326"
    }}
  ],

  "recomendaciones": [
    "recomendación 1",
    "recomendación 2"
  ],

  "nivel_riesgo_global": "Bajo / Medio / Alto / Crítico"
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

    lines.append("# ⚖️🌍 Adaptación Normativa Multi-Jurisdicción\n")

    lines.append("## 📌 Resumen")
    lines.append(str(data.get("resumen_documento", "")))

    lines.append("\n## 🌐 Análisis global")
    for a in data.get("analisis_global", []):
        lines.append(f"- {a}")

    lines.append("\n## ⚖️ Adaptaciones por jurisdicción")

    for j in data.get("adaptaciones_por_jurisdiccion", []):

        lines.append(f"\n### {j.get('jurisdiccion')}")

        lines.append(f"**Compatibilidad:** {j.get('compatibilidad')}")

        lines.append("\n#### Cambios necesarios")
        for c in j.get("cambios_necesarios", []):
            lines.append(f"- {c}")

        lines.append("\n#### Cláusulas faltantes")
        for c in j.get("clausulas_faltantes", []):
            lines.append(f"- {c}")

        lines.append("\n#### Riesgos legales")
        for r in j.get("riesgos_legales", []):
            lines.append(f"- {r}")

        lines.append("\n#### Versión adaptada")
        lines.append(j.get("version_adaptada", ""))

    lines.append("\n## 📊 Comparativa normativa")

    for c in data.get("comparativa_normativa", []):
        lines.append(f"\n### {c.get('tema')}")

        for k, v in c.items():
            if k != "tema":
                lines.append(f"- **{k}:** {v}")

    lines.append("\n## 📌 Recomendaciones")

    for r in data.get("recomendaciones", []):
        lines.append(f"- {r}")

    lines.append("\n## 🚨 Nivel de riesgo global")
    lines.append(str(data.get("nivel_riesgo_global", "")))

    return "\n".join(lines)


# ─────────────────────────────────────────────
# UI
# ─────────────────────────────────────────────

document_type = st.selectbox(
    "Tipo de documento",
    [
        "Contrato",
        "Política de privacidad",
        "Términos de servicio",
        "Acuerdo NDA",
        "Contrato SaaS",
        "Documento corporativo"
    ]
)

document = st.text_area(
    "Documento legal",
    height=300,
    placeholder="Pega aquí el documento legal..."
)

jurisdictions = st.multiselect(
    "Jurisdicciones objetivo",
    [
        "España",
        "Francia",
        "Alemania",
        "México",
        "Argentina"
    ],
    default=["España"]
)


# ─────────────────────────────────────────────
# GENERACIÓN
# ─────────────────────────────────────────────

if st.button(
    "⚖️ Adaptar documento",
    disabled=not document or not jurisdictions
):

    llm = load_llm()

    prompt = PROMPT_MULTI_JURISDICTION.format(
        document_type=document_type,
        document=document,
        jurisdictions=", ".join(jurisdictions)
    )

    response = llm.invoke([
        HumanMessage(content=prompt)
    ])

    data = parse_json(response.content)

    if not data:
        st.error("No se pudo adaptar el documento.")
        st.code(response.content)
        st.stop()

    st.success("Documento adaptado correctamente")

    # ─────────────────────────────
    # VISUALIZACIÓN
    # ─────────────────────────────

    st.subheader("📌 Resumen")
    st.write(data.get("resumen_documento", ""))

    st.subheader("🌐 Análisis global")
    st.write(data.get("analisis_global", []))

    st.subheader("⚖️ Adaptaciones")

    for j in data.get("adaptaciones_por_jurisdiccion", []):

        with st.expander(f"🌍 {j.get('jurisdiccion')}"):

            st.write("### Compatibilidad")
            st.write(j.get("compatibilidad"))

            st.write("### Cambios necesarios")
            st.write(j.get("cambios_necesarios", []))

            st.write("### Cláusulas faltantes")
            st.write(j.get("clausulas_faltantes", []))

            st.write("### Riesgos legales")
            st.write(j.get("riesgos_legales", []))

            st.write("### Versión adaptada")
            st.write(j.get("version_adaptada", ""))

    st.subheader("📊 Comparativa normativa")
    st.write(data.get("comparativa_normativa", []))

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
            file_name="adaptacion_multi_jurisdiccion.json",
            mime="application/json"
        )

    with col2:
        st.download_button(
            "📥 Descargar Markdown",
            data=md,
            file_name="adaptacion_multi_jurisdiccion.md",
            mime="text/markdown"
        )