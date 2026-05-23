import streamlit as st
from langchain_ollama import ChatOllama
from langchain_core.messages import HumanMessage
import json
import re

# ─────────────────────────────────────────────
# CONFIG
# ─────────────────────────────────────────────

st.set_page_config(
    page_title="Monitor de Cambios Normativos",
    page_icon="📊🏛️",
    layout="wide"
)

st.title("📊🏛️ Sistema de Monitorización de Cambios Normativos")

# ─────────────────────────────────────────────
# PROMPT
# ─────────────────────────────────────────────

PROMPT_REGULATORY_IMPACT = """
Eres un experto en compliance, regulación tecnológica y gestión de riesgos normativos.

Tu tarea es analizar el impacto de cambios regulatorios recientes en una organización y generar un informe estructurado.

INSTRUCCIÓN CRÍTICA:
Responde ÚNICAMENTE con JSON válido.
Sin markdown. Sin texto adicional.

SECTOR DE LA ORGANIZACIÓN:
{sector}

NORMATIVAS A ANALIZAR:
{regulations}

CONTEXTO DE LA ORGANIZACIÓN:
{context}

NORMATIVAS RELEVANTES (ejemplos):
- NIS2 (ciberseguridad)
- AI Act (regulación de IA)
- Reglamento de IA de la UE
- Nueva Ley General Tributaria (LGT)
- GDPR / RGPD

ESTRUCTURA OBLIGATORIA:

{{
  "resumen_cambios_normativos": "síntesis de los cambios regulatorios relevantes",

  "impacto_general": "impacto global sobre la organización",

  "analisis_detallado": {{
    "procesos_afectados": [
      "proceso 1",
      "proceso 2"
    ],
    "documentos_a_actualizar": [
      "política de privacidad",
      "manual de seguridad"
    ],
    "sistemas_afectados": [
      "sistema 1",
      "sistema 2"
    ]
  }},

  "impacto_por_normativa": [
    {{
      "normativa": "NIS2 / AI Act / LGT / etc",
      "impacto": "descripción del impacto específico",
      "nivel_riesgo": "Bajo / Medio / Alto / Crítico"
    }}
  ],

  "acciones_recomendadas": [
    "acción 1",
    "acción 2"
  ],

  "plazos_implementacion": {{
    "corto_plazo": "0-3 meses",
    "medio_plazo": "3-9 meses",
    "largo_plazo": "9-18 meses"
  }},

  "prioridad_global": "Baja / Media / Alta / Crítica"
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

        matches = re.findall(r"\{.*\}", text, re.DOTALL)
        if not matches:
            return {}

        json_str = max(matches, key=len)

        json_str = re.sub(r",\s*}", "}", json_str)
        json_str = re.sub(r",\s*]", "]", json_str)

        return json.loads(json_str)

    except Exception:
        return {}
    
def generate_markdown(data: dict):

    lines = []

    lines.append("# 📊 Informe de Impacto Normativo\n")

    lines.append("## 📌 Resumen cambios normativos")
    lines.append(str(data.get("resumen_cambios_normativos", "")))

    lines.append("\n## ⚠️ Impacto general")
    lines.append(str(data.get("impacto_general", "")))

    lines.append("\n## 🧩 Análisis detallado")
    analisis = data.get("analisis_detallado", {})

    lines.append("\n### Procesos afectados")
    for p in analisis.get("procesos_afectados", []):
        lines.append(f"- {p}")

    lines.append("\n### Documentos a actualizar")
    for d in analisis.get("documentos_a_actualizar", []):
        lines.append(f"- {d}")

    lines.append("\n### Sistemas afectados")
    for s in analisis.get("sistemas_afectados", []):
        lines.append(f"- {s}")

    lines.append("\n## 📊 Impacto por normativa")
    for n in data.get("impacto_por_normativa", []):
        lines.append(f"- **{n.get('normativa','')}**: {n.get('impacto','')} ({n.get('nivel_riesgo','')})")

    lines.append("\n## 🛠️ Acciones recomendadas")
    for a in data.get("acciones_recomendadas", []):
        lines.append(f"- {a}")

    lines.append("\n## ⏱️ Plazos de implementación")
    plazos = data.get("plazos_implementacion", {})
    for k, v in plazos.items():
        lines.append(f"- {k}: {v}")

    lines.append("\n## 🚨 Prioridad global")
    lines.append(str(data.get("prioridad_global", "")))

    return "\n".join(lines)

# ─────────────────────────────────────────────
# UI
# ─────────────────────────────────────────────

sector = st.text_input(
    "Sector de la organización",
    placeholder="Ej: fintech, salud, SaaS, banca, telecomunicaciones..."
)

regulations = st.text_area(
    "Normativas a analizar",
    placeholder="Ej: NIS2, AI Act, RGPD, LGT...",
    height=120
)

context = st.text_area(
    "Contexto de la organización",
    placeholder="Infraestructura, datos tratados, servicios digitales, nivel de madurez compliance...",
    height=180
)

# ─────────────────────────────────────────────
# GENERACIÓN
# ─────────────────────────────────────────────

if st.button("📊 Analizar impacto normativo", disabled=not sector):

    llm = load_llm()

    prompt = PROMPT_REGULATORY_IMPACT.format(
        sector=sector,
        regulations=regulations,
        context=context
    )

    response = llm.invoke([
        HumanMessage(content=prompt)
    ])

    data = parse_json(response.content)

    if not data:
        st.error("No se pudo generar el informe normativo.")
        st.code(response.content)
        st.stop()

    st.success("Informe generado correctamente")

    # ─────────────────────────────
    # VISUALIZACIÓN
    # ─────────────────────────────

    st.subheader("📌 Resumen cambios normativos")
    st.write(data.get("resumen_cambios_normativos", ""))

    st.subheader("⚠️ Impacto general")
    st.write(data.get("impacto_general", ""))

    st.subheader("🧩 Análisis detallado")
    st.write(data.get("analisis_detallado", {}))

    st.subheader("📊 Impacto por normativa")
    st.write(data.get("impacto_por_normativa", []))

    st.subheader("🛠️ Acciones recomendadas")
    st.write(data.get("acciones_recomendadas", []))

    st.subheader("⏱️ Plazos de implementación")
    st.write(data.get("plazos_implementacion", {}))

    st.subheader("🚨 Prioridad global")
    st.write(data.get("prioridad_global", ""))


# ─────────────────────────────
# EXPORTACIÓN
# ─────────────────────────────


    md = generate_markdown(data)

    col1, col2 = st.columns(2)

    with col1:
        st.download_button(
            "📥 Descargar JSON",
            data=json.dumps(data, indent=2, ensure_ascii=False),
            file_name="informe_normativo.json",
            mime="application/json"
        )

    with col2:
        st.download_button(
            "📥 Descargar Markdown",
            data=md,
            file_name="informe_normativo.md",
            mime="text/markdown"
        )




