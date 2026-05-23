import streamlit as st
from langchain_ollama import ChatOllama
from langchain_core.messages import HumanMessage
import json
import re


# ─────────────────────────────────────────────
# CONFIG
# ─────────────────────────────────────────────

st.set_page_config(
    page_title="Traductor de Lógica de Negocio Legacy",
    page_icon="🧠🔁",
    layout="wide"
)

st.title("🧠🔁 Traductor de Lógica de Negocio entre Sistemas")


# ─────────────────────────────────────────────
# PROMPT
# ─────────────────────────────────────────────

PROMPT_LOGIC_TRANSLATOR = """
Eres un arquitecto senior experto en ingeniería de software, modernización de sistemas legacy y análisis de lógica de negocio.

Tu tarea es traducir reglas de negocio de sistemas legacy (COBOL, RPG, PL/SQL) a tres formatos:
1. Especificación funcional en lenguaje natural
2. Pseudocódigo en Python
3. Casos de prueba

INSTRUCCIÓN CRÍTICA:
Responde ÚNICAMENTE con JSON válido.
Sin markdown. Sin texto adicional.

REGLAS LEGACY:
{legacy_rules}

CONTEXTO DEL SISTEMA:
{context}

ESTRUCTURA OBLIGATORIA:

{{
  "resumen_reglas": "explicación general de la lógica de negocio",

  "reglas_desglosadas": [
    {{
      "regla_original": "regla legacy",
      "explicacion_natural": "explicación en lenguaje humano",
      "pseudocodigo_python": "equivalente en Python simplificado"
    }}
  ],

  "especificacion_funcional": [
    "requisito funcional 1",
    "requisito funcional 2"
  ],

  "casos_de_prueba": [
    {{
      "caso": "nombre del test",
      "entrada": "datos de entrada",
      "salida_esperada": "resultado esperado"
    }}
  ],

  "dependencias": [
    "tablas",
    "sistemas externos",
    "reglas auxiliares"
  ],

  "riesgos_migracion": [
    "pérdida de lógica implícita",
    "ambigüedad en reglas legacy"
  ],

  "recomendaciones": [
    "refactorización sugerida",
    "mejora de arquitectura"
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
        import json
        import re

        # 1. limpiar espacios
        text = raw.strip()

        # 2. quitar markdown si existe
        text = re.sub(r"```json|```", "", text)

        # 3. extraer SOLO el bloque JSON más grande
        matches = re.findall(r"\{.*\}", text, re.DOTALL)

        if not matches:
            return {}

        json_str = max(matches, key=len)

        # 4. limpieza básica
        json_str = re.sub(r",\s*}", "}", json_str)
        json_str = re.sub(r",\s*]", "]", json_str)

        return json.loads(json_str)

    except Exception as e:
        print("PARSE ERROR:", e)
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

    lines.append("# 🧠🔁 Traductor de Lógica de Negocio Legacy\n")

    lines.append("## 📌 Resumen")
    lines.append(safe(data.get("resumen_reglas")))

    lines.append("\n## 📋 Reglas desglosadas")
    for r in data.get("reglas_desglosadas", []):
        lines.append(f"\n### Regla original")
        lines.append(r.get("regla_original", ""))

        lines.append("**Explicación:**")
        lines.append(r.get("explicacion_natural", ""))

        lines.append("**Pseudocódigo Python:**")
        lines.append(r.get("pseudocodigo_python", ""))

    lines.append("\n## 📌 Especificación funcional")
    for e in data.get("especificacion_funcional", []):
        lines.append(f"- {e}")

    lines.append("\n## 🧪 Casos de prueba")
    for c in data.get("casos_de_prueba", []):
        lines.append(f"- {c.get('caso')}")
        lines.append(f"  - Entrada: {c.get('entrada')}")
        lines.append(f"  - Esperado: {c.get('salida_esperada')}")

    lines.append("\n## 🔗 Dependencias")
    for d in data.get("dependencias", []):
        lines.append(f"- {d}")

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

legacy_rules = st.text_area(
    "Reglas de negocio legacy (COBOL / RPG / PL-SQL)",
    height=220,
    placeholder="Describe reglas antiguas del sistema..."
)

context = st.text_area(
    "Contexto del sistema",
    height=150,
    placeholder="Tablas, sistemas, dependencias, módulos..."
)


# ─────────────────────────────────────────────
# GENERACIÓN
# ─────────────────────────────────────────────

if st.button("🧠 Traducir lógica de negocio", disabled=not legacy_rules):

    llm = load_llm()

    prompt = PROMPT_LOGIC_TRANSLATOR.format(
        legacy_rules=legacy_rules,
        context=context
    )

    response = llm.invoke([
        HumanMessage(content=prompt)
    ])

    data = parse_json(response.content)

    if not data:
        st.error("No se pudo traducir la lógica de negocio.")
        st.code(response.content)
        st.stop()

    st.success("Traducción completada correctamente")

    # ─────────────────────────────
    # VISUALIZACIÓN
    # ─────────────────────────────

    st.subheader("📌 Resumen")
    st.write(data.get("resumen_reglas", ""))

    st.subheader("📋 Reglas")
    st.write(data.get("reglas_desglosadas", []))

    st.subheader("📌 Funcional")
    st.write(data.get("especificacion_funcional", []))

    st.subheader("🧪 Test cases")
    st.write(data.get("casos_de_prueba", []))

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
            file_name="logic_translation.json",
            mime="application/json"
        )

    with col2:
        st.download_button(
            "📥 Descargar Markdown",
            data=md,
            file_name="logic_translation.md",
            mime="text/markdown"
        )