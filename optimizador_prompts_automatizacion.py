import streamlit as st
from langchain_ollama import ChatOllama
from langchain_core.messages import HumanMessage
import json
import re


# ─────────────────────────────────────────────
# CONFIG
# ─────────────────────────────────────────────

st.set_page_config(
    page_title="Optimizador de Prompts para Automatización",
    page_icon="🧠⚙️",
    layout="wide"
)

st.title("🧠⚙️ Optimizador de Prompts para Automatización Empresarial")


# ─────────────────────────────────────────────
# PROMPT
# ─────────────────────────────────────────────

PROMPT_OPTIMIZER = """
Eres un experto en ingeniería de prompts para automatización empresarial (Make, n8n, Power Automate, Zapier y LLM workflows).

Tu tarea es analizar un prompt existente y mejorarlo para hacerlo:
- más claro
- menos ambiguo
- más estructurado
- más eficiente para IA en flujos automatizados

INSTRUCCIÓN CRÍTICA:
Responde ÚNICAMENTE con JSON válido.
Sin markdown. Sin texto adicional.

PROMPT ORIGINAL:
{prompt}

CONTEXTO DE AUTOMATIZACIÓN:
{context}

ESTRUCTURA OBLIGATORIA:

{{
  "analisis_problemas": [
    "problema 1",
    "problema 2"
  ],

  "ambiguedades_detectadas": [
    "ambigüedad 1",
    "ambigüedad 2"
  ],

  "versiones_mejoradas": [
    {{
      "enfoque": "Precisión técnica",
      "prompt": "versión mejorada 1",
      "mejoras": [
        "mejora 1",
        "mejora 2"
      ]
    }},
    {{
      "enfoque": "Optimización para LLM",
      "prompt": "versión mejorada 2",
      "mejoras": [
        "mejora 1",
        "mejora 2"
      ]
    }},
    {{
      "enfoque": "Automatización estructurada",
      "prompt": "versión mejorada 3",
      "mejoras": [
        "mejora 1",
        "mejora 2"
      ]
    }}
  ],

  "recomendaciones_generales": [
    "recomendación 1",
    "recomendación 2"
  ],

  "nivel_calidad_prompt": "Bajo / Medio / Alto / Optimizado"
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

    lines.append("# 🧠⚙️ Optimizador de Prompts Empresariales\n")

    lines.append("## 🔍 Problemas detectados")
    for p in data.get("analisis_problemas", []):
        lines.append(f"- {p}")

    lines.append("\n## ⚠️ Ambigüedades")
    for a in data.get("ambiguedades_detectadas", []):
        lines.append(f"- {a}")

    lines.append("\n## 🚀 Versiones mejoradas")

    for v in data.get("versiones_mejoradas", []):
        lines.append(f"\n### {v.get('enfoque')}")
        lines.append(v.get("prompt", ""))

        lines.append("**Mejoras:**")
        for m in v.get("mejoras", []):
            lines.append(f"- {m}")

    lines.append("\n## 📌 Recomendaciones")
    for r in data.get("recomendaciones_generales", []):
        lines.append(f"- {r}")

    lines.append("\n## 📊 Calidad del prompt")
    lines.append(safe(data.get("nivel_calidad_prompt")))

    return "\n".join(lines)


# ─────────────────────────────────────────────
# UI
# ─────────────────────────────────────────────

prompt_input = st.text_area(
    "Prompt actual",
    height=220,
    placeholder="Escribe aquí el prompt que usas en Make / n8n / Power Automate..."
)

context = st.text_area(
    "Contexto de automatización",
    height=150,
    placeholder="Ej: CRM, API, email automation, workflows, bots, etc."
)


# ─────────────────────────────────────────────
# GENERACIÓN
# ─────────────────────────────────────────────

if st.button("🧠 Optimizar prompt", disabled=not prompt_input):

    llm = load_llm()

    prompt = PROMPT_OPTIMIZER.format(
        prompt=prompt_input,
        context=context
    )

    response = llm.invoke([
        HumanMessage(content=prompt)
    ])

    data = parse_json(response.content)

    if not data:
        st.error("No se pudo optimizar el prompt.")
        st.code(response.content)
        st.stop()

    st.success("Prompt optimizado correctamente")

    # ─────────────────────────────
    # VISUALIZACIÓN
    # ─────────────────────────────

    st.subheader("🔍 Problemas")
    st.write(data.get("analisis_problemas", []))

    st.subheader("⚠️ Ambigüedades")
    st.write(data.get("ambiguedades_detectadas", []))

    st.subheader("🚀 Versiones mejoradas")
    st.write(data.get("versiones_mejoradas", []))

    st.subheader("📌 Recomendaciones")
    st.write(data.get("recomendaciones_generales", []))


    # ─────────────────────────────
    # EXPORT
    # ─────────────────────────────

    md = generate_markdown(data)

    col1, col2 = st.columns(2)

    with col1:
        st.download_button(
            "📥 Descargar JSON",
            data=json.dumps(data, indent=2, ensure_ascii=False),
            file_name="optimized_prompt.json",
            mime="application/json"
        )

    with col2:
        st.download_button(
            "📥 Descargar Markdown",
            data=md,
            file_name="optimized_prompt.md",
            mime="text/markdown"
        )