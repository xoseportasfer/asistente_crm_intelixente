import streamlit as st
from langchain_ollama import ChatOllama
from langchain_core.messages import HumanMessage
import json
import re


# ─────────────────────────────────────────────
# CONFIG
# ─────────────────────────────────────────────

st.set_page_config(
    page_title="Asistente de Migración Legacy → Moderno",
    page_icon="🏗️➡️☁️",
    layout="wide"
)

st.title("🏗️➡️☁️ Asistente de Migración de Sistemas Legacy")


# ─────────────────────────────────────────────
# PROMPT
# ─────────────────────────────────────────────

PROMPT_MIGRATION = """
Eres un arquitecto senior experto en modernización de sistemas legacy, cloud computing y refactorización de arquitectura.

Tu tarea es traducir lógica de sistemas antiguos a arquitectura moderna (microservicios, APIs, event-driven, cloud-native).

INSTRUCCIÓN CRÍTICA:
Responde ÚNICAMENTE con JSON válido.
Sin markdown. Sin texto adicional.

SISTEMA LEGACY:
{legacy_system}

TECNOLOGÍAS DESTINO:
{target_stack}

OBJETIVO:
{goal}

ESTRUCTURA OBLIGATORIA:

{{
  "resumen_migracion": "explicación de la estrategia de migración",

  "arquitectura_origen": "cómo funciona el sistema legacy",

  "arquitectura_destino": "cómo sería en arquitectura moderna",

  "mapa_componentes": [
    {{
      "legacy": "componente antiguo",
      "moderno": "equivalente moderno",
      "tecnologia": "ej: microservicio / API / event bus"
    }}
  ],

  "estrategia_migracion": [
    "paso 1",
    "paso 2",
    "paso 3"
  ],

  "refactorizacion_logica": [
    "regla legacy → regla moderna"
  ],

  "apis_sugeridas": [
    {{
      "endpoint": "/api/example",
      "metodo": "GET/POST",
      "descripcion": "qué reemplaza del legacy"
    }}
  ],

  "eventos_sugeridos": [
    "evento creado",
    "evento actualizado"
  ],

  "riesgos_migracion": [
    "riesgo 1",
    "riesgo 2"
  ],

  "recomendaciones": [
    "recomendación 1",
    "recomendación 2"
  ],

  "nivel_complejidad": "Baja / Media / Alta / Crítica"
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

    lines.append("# 🏗️➡️☁️ Migración Legacy → Moderno\n")

    lines.append("## 📌 Resumen migración")
    lines.append(safe(data.get("resumen_migracion")))

    lines.append("\n## 🏛️ Arquitectura origen")
    lines.append(safe(data.get("arquitectura_origen")))

    lines.append("\n## ☁️ Arquitectura destino")
    lines.append(safe(data.get("arquitectura_destino")))

    lines.append("\n## 🔄 Mapa de componentes")
    for m in data.get("mapa_componentes", []):
        lines.append(
            f"- {m.get('legacy')} → {m.get('moderno')} ({m.get('tecnologia')})"
        )

    lines.append("\n## 🧭 Estrategia de migración")
    for s in data.get("estrategia_migracion", []):
        lines.append(f"- {s}")

    lines.append("\n## 🔧 Refactorización lógica")
    for r in data.get("refactorizacion_logica", []):
        lines.append(f"- {r}")

    lines.append("\n## 🔌 APIs sugeridas")
    for a in data.get("apis_sugeridas", []):
        lines.append(f"- {a.get('metodo')} {a.get('endpoint')} | {a.get('descripcion')}")

    lines.append("\n## 📡 Eventos sugeridos")
    for e in data.get("eventos_sugeridos", []):
        lines.append(f"- {e}")

    lines.append("\n## ⚠️ Riesgos")
    for r in data.get("riesgos_migracion", []):
        lines.append(f"- {r}")

    lines.append("\n## 📌 Recomendaciones")
    for r in data.get("recomendaciones", []):
        lines.append(f"- {r}")

    lines.append("\n## 📊 Nivel de complejidad")
    lines.append(safe(data.get("nivel_complejidad")))

    return "\n".join(lines)


# ─────────────────────────────────────────────
# UI
# ─────────────────────────────────────────────

legacy_system = st.text_area(
    "Sistema legacy",
    height=200,
    placeholder="Describe el sistema antiguo (COBOL, AS/400, batch, etc.)"
)

target_stack = st.text_area(
    "Stack moderno",
    height=150,
    placeholder="Ej: microservicios, Kubernetes, AWS, APIs REST, Kafka..."
)

goal = st.selectbox(
    "Objetivo de migración",
    [
        "Lift & shift",
        "Reescritura completa",
        "Migración progresiva",
        "Híbrido legacy-cloud",
        "Modernización orientada a microservicios"
    ]
)


# ─────────────────────────────────────────────
# GENERACIÓN
# ─────────────────────────────────────────────

if st.button("🏗️ Generar migración", disabled=not legacy_system):

    llm = load_llm()

    prompt = PROMPT_MIGRATION.format(
        legacy_system=legacy_system,
        target_stack=target_stack,
        goal=goal
    )

    response = llm.invoke([
        HumanMessage(content=prompt)
    ])

    data = parse_json(response.content)

    if not data:
        st.error("No se pudo generar la migración.")
        st.code(response.content)
        st.stop()

    st.success("Migración generada correctamente")

    # ─────────────────────────────
    # VISUALIZACIÓN
    # ─────────────────────────────

    st.subheader("📌 Resumen")
    st.write(data.get("resumen_migracion", ""))

    st.subheader("🏛️ Origen")
    st.write(data.get("arquitectura_origen", ""))

    st.subheader("☁️ Destino")
    st.write(data.get("arquitectura_destino", ""))

    st.subheader("🔄 Componentes")
    st.write(data.get("mapa_componentes", []))

    st.subheader("⚠️ Riesgos")
    st.write(data.get("riesgos_migracion", []))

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
            file_name="migration_legacy.json",
            mime="application/json"
        )

    with col2:
        st.download_button(
            "📥 Descargar Markdown",
            data=md,
            file_name="migration_legacy.md",
            mime="text/markdown"
        )