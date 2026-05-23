import streamlit as st
from langchain_ollama import ChatOllama
from langchain_core.messages import HumanMessage
import json
import re


# ─────────────────────────────────────────────
# CONFIG
# ─────────────────────────────────────────────

st.set_page_config(
    page_title="Generador de Integraciones No-Code Inteligentes",
    page_icon="🧩⚡",
    layout="wide"
)

st.title("🧩⚡ Generador de Integraciones No-Code Inteligentes (Zapier / n8n)")


# ─────────────────────────────────────────────
# PROMPT
# ─────────────────────────────────────────────

PROMPT_NOCODE = """
Eres un arquitecto experto en automatización no-code (Zapier, n8n, Make).

Tu tarea es transformar una necesidad de negocio en un flujo de automatización visual.

INSTRUCCIÓN CRÍTICA:
Responde ÚNICAMENTE con JSON válido.
Sin markdown. Sin texto adicional.

NECESIDAD DEL USUARIO:
{idea}

HERRAMIENTAS DISPONIBLES:
{tools}

ESTRUCTURA OBLIGATORIA:

{{
  "resumen_automatizacion": "explicación del flujo",

  "plataforma_recomendada": "Zapier / n8n / Make",

  "trigger": {{
    "tipo": "evento disparador",
    "descripcion": "qué inicia el flujo"
  }},

  "flujo": [
    {{
      "paso": 1,
      "tipo": "trigger / action / condition",
      "herramienta": "Gmail / CRM / Slack / Webhook / DB",
      "accion": "qué hace este nodo"
    }}
  ],

  "condiciones": [
    "condición lógica 1",
    "condición lógica 2"
  ],

  "transformaciones_datos": [
    "mapping de campos",
    "normalización",
    "filtrado"
  ],

  "integraciones": [
    "Slack",
    "Google Sheets",
    "HubSpot"
  ],

  "manejo_errores": [
    "reintento automático",
    "notificación fallback",
    "log de errores"
  ],

  "mejoras_sugeridas": [
    "optimización 1",
    "optimización 2"
  ],

  "nivel_complejidad": "Baja / Media / Alta"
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

    def safe(x):
        if isinstance(x, (dict, list)):
            return json.dumps(x, indent=2, ensure_ascii=False)
        return str(x or "")

    lines = []

    lines.append("# 🧩⚡ Automatización No-Code Inteligente\n")

    lines.append("## 📌 Resumen")
    lines.append(safe(data.get("resumen_automatizacion")))

    lines.append("\n## ⚡ Plataforma recomendada")
    lines.append(safe(data.get("plataforma_recomendada")))

    lines.append("\n## 🚀 Trigger")
    lines.append(safe(data.get("trigger")))

    lines.append("\n## 🔁 Flujo")
    for f in data.get("flujo", []):
        lines.append(
            f"- Paso {f.get('paso')} | {f.get('tipo')} | {f.get('herramienta')} → {f.get('accion')}"
        )

    lines.append("\n## 🔀 Condiciones")
    for c in data.get("condiciones", []):
        lines.append(f"- {c}")

    lines.append("\n## 🔄 Transformaciones de datos")
    for t in data.get("transformaciones_datos", []):
        lines.append(f"- {t}")

    lines.append("\n## 🔌 Integraciones")
    for i in data.get("integraciones", []):
        lines.append(f"- {i}")

    lines.append("\n## ⚠️ Manejo de errores")
    for e in data.get("manejo_errores", []):
        lines.append(f"- {e}")

    lines.append("\n## 💡 Mejoras sugeridas")
    for m in data.get("mejoras_sugeridas", []):
        lines.append(f"- {m}")

    lines.append("\n## 📊 Nivel de complejidad")
    lines.append(safe(data.get("nivel_complejidad")))

    return "\n".join(lines)


# ─────────────────────────────────────────────
# UI
# ─────────────────────────────────────────────

idea = st.text_area(
    "Describe tu automatización",
    height=200,
    placeholder="Ej: cuando llegue un email con factura, guardarlo en Drive y notificar en Slack..."
)

tools = st.text_area(
    "Herramientas disponibles",
    height=150,
    placeholder="Ej: Gmail, Slack, Google Sheets, HubSpot, Webhooks, APIs..."
)


# ─────────────────────────────────────────────
# GENERACIÓN
# ─────────────────────────────────────────────

if st.button("🧩 Generar flujo no-code", disabled=not idea):

    llm = load_llm()

    prompt = PROMPT_NOCODE.format(
        idea=idea,
        tools=tools
    )

    response = llm.invoke([
        HumanMessage(content=prompt)
    ])

    data = parse_json(response.content)

    if not data:
        st.error("No se pudo generar el flujo no-code.")
        st.code(response.content)
        st.stop()

    st.success("Flujo generado correctamente")

    # ─────────────────────────────
    # VISUALIZACIÓN
    # ─────────────────────────────

    st.subheader("📌 Resumen")
    st.write(data.get("resumen_automatizacion", ""))

    st.subheader("⚡ Plataforma")
    st.write(data.get("plataforma_recomendada", ""))

    st.subheader("🚀 Trigger")
    st.write(data.get("trigger", {}))

    st.subheader("🔁 Flujo")
    st.write(data.get("flujo", []))

    st.subheader("⚠️ Errores")
    st.write(data.get("manejo_errores", []))

    st.subheader("💡 Mejoras")
    st.write(data.get("mejoras_sugeridas", []))

    # ─────────────────────────────
    # EXPORT
    # ─────────────────────────────

    md = generate_markdown(data)

    col1, col2 = st.columns(2)

    with col1:
        st.download_button(
            "📥 Descargar JSON",
            data=json.dumps(data, indent=2, ensure_ascii=False),
            file_name="nocode_flow.json",
            mime="application/json"
        )

    with col2:
        st.download_button(
            "📥 Descargar Markdown",
            data=md,
            file_name="nocode_flow.md",
            mime="text/markdown"
        )