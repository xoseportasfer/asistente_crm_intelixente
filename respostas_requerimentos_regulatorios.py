import streamlit as st
from langchain_ollama import ChatOllama
from langchain_core.messages import HumanMessage
import json
import re


# ─────────────────────────────────────────────
# CONFIG
# ─────────────────────────────────────────────

st.set_page_config(
    page_title="Generador de Respuestas Regulatorias",
    page_icon="🏛️📄",
    layout="wide"
)

st.title("🏛️📄 Generador de Respuestas a Requerimientos Regulatorios")


# ─────────────────────────────────────────────
# PROMPT
# ─────────────────────────────────────────────

PROMPT_REGULATORY = """
Eres un experto en derecho administrativo, compliance y relaciones con organismos reguladores.

Tu tarea es redactar respuestas formales a requerimientos de organismos como:
- AEPD (protección de datos)
- CNMV (mercados financieros)
- Banco de España
- AEAT (agencia tributaria)
- otros reguladores

Debes generar un borrador de respuesta institucional completo.

INSTRUCCIÓN CRÍTICA:
Responde ÚNICAMENTE con JSON válido.
Sin markdown. Sin texto adicional.

ORGANISMO:
{authority}

REQUERIMIENTO RECIBIDO:
{request}

CONTEXTO EMPRESA:
{context}

ESTRUCTURA OBLIGATORIA:

{{
  "resumen_requerimiento": "síntesis del requerimiento recibido",

  "tono_institucional": "formal / técnico / jurídico",

  "respuesta_formal": {{
    "introduccion": "texto de apertura formal",
    "exposicion_hechos": "descripción de hechos relevantes",
    "fundamentos_juridicos": [
      "norma 1",
      "norma 2"
    ],
    "argumentacion": "argumento principal de defensa o aclaración",
    "conclusion": "cierre formal de la respuesta"
  }},

  "documentacion_a_aportar": [
    "documento 1",
    "documento 2"
  ],

  "riesgos_detectados": [
    "riesgo 1",
    "riesgo 2"
  ],

  "acciones_recomendadas": [
    "acción correctiva 1",
    "acción correctiva 2"
  ],

  "nivel_urgencia": "Bajo / Medio / Alto / Crítico"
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

    lines.append("# 🏛️📄 Respuesta a Requerimiento Regulatorio\n")

    lines.append("## 📌 Resumen")
    lines.append(str(data.get("resumen_requerimiento", "")))

    lines.append("\n## 🏛️ Respuesta formal")

    resp = data.get("respuesta_formal", {})

    lines.append("\n### Introducción")
    lines.append(resp.get("introduccion", ""))

    lines.append("\n### Exposición de hechos")
    lines.append(resp.get("exposicion_hechos", ""))

    lines.append("\n### Fundamentos jurídicos")
    for f in resp.get("fundamentos_juridicos", []):
        lines.append(f"- {f}")

    lines.append("\n### Argumentación")
    lines.append(resp.get("argumentacion", ""))

    lines.append("\n### Conclusión")
    lines.append(resp.get("conclusion", ""))

    lines.append("\n## 📄 Documentación a aportar")
    for d in data.get("documentacion_a_aportar", []):
        lines.append(f"- {d}")

    lines.append("\n## ⚠️ Riesgos detectados")
    for r in data.get("riesgos_detectados", []):
        lines.append(f"- {r}")

    lines.append("\n## 🛠️ Acciones recomendadas")
    for a in data.get("acciones_recomendadas", []):
        lines.append(f"- {a}")

    lines.append("\n## 🚨 Nivel de urgencia")
    lines.append(str(data.get("nivel_urgencia", "")))

    return "\n".join(lines)


# ─────────────────────────────────────────────
# UI
# ─────────────────────────────────────────────

authority = st.selectbox(
    "Organismo regulador",
    ["AEPD", "CNMV", "Banco de España", "AEAT", "Otro"]
)

request = st.text_area(
    "Requerimiento recibido",
    height=250,
    placeholder="Pega aquí el requerimiento del organismo regulador..."
)

context = st.text_area(
    "Contexto de la empresa",
    height=150,
    placeholder="Sector, actividad, sistemas, incidencias previas, etc..."
)


# ─────────────────────────────────────────────
# GENERACIÓN
# ─────────────────────────────────────────────

if st.button("🏛️ Generar respuesta", disabled=not request):

    llm = load_llm()

    prompt = PROMPT_REGULATORY.format(
        authority=authority,
        request=request,
        context=context
    )

    response = llm.invoke([
        HumanMessage(content=prompt)
    ])

    data = parse_json(response.content)

    if not data:
        st.error("No se pudo generar la respuesta regulatoria.")
        st.code(response.content)
        st.stop()

    st.success("Respuesta generada correctamente")

    # ─────────────────────────────
    # VISUALIZACIÓN
    # ─────────────────────────────

    st.subheader("📌 Resumen del requerimiento")
    st.write(data.get("resumen_requerimiento", ""))

    st.subheader("🏛️ Respuesta formal")
    st.write(data.get("respuesta_formal", {}))

    st.subheader("📄 Documentación")
    st.write(data.get("documentacion_a_aportar", []))

    st.subheader("⚠️ Riesgos")
    st.write(data.get("riesgos_detectados", []))

    st.subheader("🛠️ Acciones recomendadas")
    st.write(data.get("acciones_recomendadas", []))

    st.subheader("🚨 Urgencia")
    st.write(data.get("nivel_urgencia", ""))


    # ─────────────────────────────
    # EXPORT
    # ─────────────────────────────

    md = generate_markdown(data)

    col1, col2 = st.columns(2)

    with col1:
        st.download_button(
            "📥 Descargar JSON",
            data=json.dumps(data, indent=2, ensure_ascii=False),
            file_name="respuesta_regulatoria.json",
            mime="application/json"
        )

    with col2:
        st.download_button(
            "📥 Descargar Markdown",
            data=md,
            file_name="respuesta_regulatoria.md",
            mime="text/markdown"
        )