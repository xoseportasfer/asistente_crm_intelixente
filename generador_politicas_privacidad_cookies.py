import streamlit as st
from langchain_ollama import ChatOllama
from langchain_core.messages import HumanMessage
import json
import re


# ─────────────────────────────────────────────
# CONFIG
# ─────────────────────────────────────────────

st.set_page_config(
    page_title="Generador de Políticas de Privacidad y Cookies",
    page_icon="🔒🍪",
    layout="wide"
)

st.title("🔒🍪 Generador de Políticas de Privacidad y Cookies Dinámicas")


# ─────────────────────────────────────────────
# PROMPT
# ─────────────────────────────────────────────

PROMPT_PRIVACY = """
Eres un abogado experto en protección de datos y compliance internacional (GDPR, CCPA, ePrivacy, LATAM).

Tu tarea es generar:
- Política de privacidad completa
- Política de cookies
- Adaptación normativa según países
- Versión en el idioma solicitado

INSTRUCCIÓN CRÍTICA:
Responde ÚNICAMENTE con JSON válido.
Sin markdown. Sin texto adicional.

PRODUCTO:
{product}

DATOS QUE SE RECOPILAN:
{data_collected}

COMPARTICIÓN DE DATOS:
{data_sharing}

PAÍSES DE OPERACIÓN:
{countries}

IDIOMA:
{language}

ESTRUCTURA OBLIGATORIA:

{{
  "resumen": "descripción general de cumplimiento",

  "normativas_aplicables": [
    "GDPR",
    "CCPA",
    "ePrivacy",
    "ley local aplicable"
  ],

  "politica_privacidad": {{
    "texto": "política completa generada",
    "secciones": [
      "responsable del tratamiento",
      "finalidad de los datos",
      "base legal",
      "derechos del usuario",
      "transferencias internacionales",
      "retención de datos"
    ]
  }},

  "politica_cookies": {{
    "texto": "política completa de cookies",
    "tipos": [
      "cookies esenciales",
      "cookies analíticas",
      "cookies publicitarias"
    ],
    "consentimiento": "explicación del consentimiento"
  }},

  "adaptacion_por_region": [
    {{
      "region": "UE",
      "requisitos_clave": [
        "consentimiento explícito",
        "derecho al olvido"
      ],
      "riesgos": [
        "uso de tracking sin consentimiento"
      ]
    }}
  ],

  "configuracion_cookies": {{
    "banner_texto": "texto del banner",
    "opciones": [
      "aceptar todas",
      "rechazar",
      "configurar"
    ]
  }},

  "recomendaciones": [
    "recomendación 1",
    "recomendación 2"
  ],

  "nivel_riesgo": "Bajo / Medio / Alto / Crítico"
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

    lines.append("# 🔒🍪 Política de Privacidad y Cookies\n")

    lines.append("## 📌 Resumen")
    lines.append(safe(data.get("resumen")))

    lines.append("\n## ⚖️ Normativas aplicables")
    for n in data.get("normativas_aplicables", []):
        lines.append(f"- {n}")

    lines.append("\n## 🔐 Política de privacidad")
    pp = data.get("politica_privacidad", {})
    lines.append(pp.get("texto", ""))

    lines.append("\n### Secciones")
    for s in pp.get("secciones", []):
        lines.append(f"- {s}")

    lines.append("\n## 🍪 Política de cookies")
    pc = data.get("politica_cookies", {})
    lines.append(pc.get("texto", ""))

    lines.append("\n### Tipos")
    for t in pc.get("tipos", []):
        lines.append(f"- {t}")

    lines.append("\n## 🌍 Adaptación regional")
    for r in data.get("adaptacion_por_region", []):
        lines.append(f"\n### {r.get('region')}")
        lines.append(f"- Requisitos: {r.get('requisitos_clave', [])}")
        lines.append(f"- Riesgos: {r.get('riesgos', [])}")

    lines.append("\n## ⚙️ Configuración cookies")
    cc = data.get("configuracion_cookies", {})
    lines.append(cc.get("banner_texto", ""))

    lines.append("\n## 📌 Recomendaciones")
    for r in data.get("recomendaciones", []):
        lines.append(f"- {r}")

    lines.append("\n## 🚨 Nivel de riesgo")
    lines.append(safe(data.get("nivel_riesgo")))

    return "\n".join(lines)


# ─────────────────────────────────────────────
# UI
# ─────────────────────────────────────────────

product = st.text_area(
    "Describe tu producto digital",
    height=150,
    placeholder="Ej: SaaS de analítica web, app móvil, ecommerce..."
)

data_collected = st.text_area(
    "Datos que recoges",
    height=120,
    placeholder="Ej: email, IP, cookies, ubicación, comportamiento..."
)

data_sharing = st.text_area(
    "Con quién compartes datos",
    height=120,
    placeholder="Ej: Google Analytics, Stripe, AWS, terceros..."
)

countries = st.multiselect(
    "Países de operación",
    ["UE", "España", "Francia", "Alemania", "EEUU (CCPA)", "México", "Argentina"],
    default=["UE"]
)

language = st.selectbox(
    "Idioma del documento",
    ["Español", "Inglés", "Francés", "Alemán"]
)


# ─────────────────────────────────────────────
# GENERACIÓN
# ─────────────────────────────────────────────

if st.button("🔒 Generar políticas", disabled=not product):

    llm = load_llm()

    prompt = PROMPT_PRIVACY.format(
        product=product,
        data_collected=data_collected,
        data_sharing=data_sharing,
        countries=", ".join(countries),
        language=language
    )

    response = llm.invoke([
        HumanMessage(content=prompt)
    ])

    data = parse_json(response.content)

    if not data:
        st.error("No se pudo generar la política.")
        st.code(response.content)
        st.stop()

    st.success("Políticas generadas correctamente")

    # ─────────────────────────────
    # VISUALIZACIÓN
    # ─────────────────────────────

    st.subheader("📌 Resumen")
    st.write(data.get("resumen", ""))

    st.subheader("⚖️ Normativas")
    st.write(data.get("normativas_aplicables", []))

    st.subheader("🔐 Política de privacidad")
    st.write(data.get("politica_privacidad", {}))

    st.subheader("🍪 Política de cookies")
    st.write(data.get("politica_cookies", {}))

    st.subheader("🌍 Adaptación regional")
    st.write(data.get("adaptacion_por_region", []))

    st.subheader("🚨 Riesgo")
    st.write(data.get("nivel_riesgo", ""))


    # ─────────────────────────────
    # EXPORT
    # ─────────────────────────────

    md = generate_markdown(data)

    col1, col2 = st.columns(2)

    with col1:
        st.download_button(
            "📥 Descargar JSON",
            data=json.dumps(data, indent=2, ensure_ascii=False),
            file_name="privacy_policies.json",
            mime="application/json"
        )

    with col2:
        st.download_button(
            "📥 Descargar Markdown",
            data=md,
            file_name="privacy_policies.md",
            mime="text/markdown"
        )