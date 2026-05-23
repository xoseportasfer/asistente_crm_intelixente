import streamlit as st
from langchain_ollama import ChatOllama
from langchain_core.messages import HumanMessage
import json
import re

# ─────────────────────────────────────────────
# CONFIG
# ─────────────────────────────────────────────

st.set_page_config(
    page_title="Copiloto de Configuración ERP",
    page_icon="🏢⚙️",
    layout="wide"
)

st.title("🏢⚙️ Copiloto de Configuración de ERP")

# ─────────────────────────────────────────────
# PROMPT
# ─────────────────────────────────────────────

PROMPT_ERP = """
Eres un consultor senior de ERP especializado en SAP, Odoo y Microsoft Dynamics.

Tu tarea es transformar procesos de negocio descritos en lenguaje natural en una guía completa de configuración ERP.

INSTRUCCIÓN CRÍTICA:
Responde ÚNICAMENTE con JSON válido.
Sin markdown. Sin texto adicional.

ERP OBJETIVO:
{erp_system}

PROCESO DE NEGOCIO:
{process}

CONTEXTO EMPRESA:
{context}

DEBES GENERAR:

{{
  "resumen_proceso": "síntesis del proceso de negocio",

  "modulos_erp_involucrados": [
    "Ventas",
    "Compras",
    "Finanzas"
  ],

  "configuracion_paso_a_paso": [
    {{
      "paso": 1,
      "descripcion": "qué configurar",
      "menu_erp": "ruta en el ERP",
      "parametros": [
        "parametro 1",
        "parametro 2"
      ]
    }}
  ],

  "parametros_clave": [
    "parametro importante 1",
    "parametro importante 2"
  ],

  "tablas_afectadas": [
    "tabla_ventas",
    "tabla_clientes"
  ],

  "reglas_de_negocio": [
    "regla 1",
    "regla 2"
  ],

  "casos_de_uso_prueba": [
    {{
      "caso": "Caso de prueba 1",
      "entrada": "datos de ejemplo",
      "resultado_esperado": "resultado esperado"
    }}
  ],

  "riesgos_configuracion": [
    "riesgo 1",
    "riesgo 2"
  ],

  "recomendaciones": [
    "recomendación 1",
    "recomendación 2"
  ],

  "nivel_complejidad": "Bajo / Medio / Alto / Crítico"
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

# ─────────────────────────────────────────────
# UI
# ─────────────────────────────────────────────

erp_system = st.selectbox(
    "Sistema ERP",
    ["SAP", "Odoo", "Microsoft Dynamics", "Oracle ERP"]
)

process = st.text_area(
    "Proceso de negocio a configurar",
    height=200,
    placeholder="Ej: proceso de ventas con descuentos por cliente, aprobación de pedidos, facturación automática..."
)

context = st.text_area(
    "Contexto de la empresa",
    height=150,
    placeholder="Sector, tamaño, países, complejidad operativa, etc..."
)

# ─────────────────────────────────────────────
# GENERACIÓN
# ─────────────────────────────────────────────

if st.button("⚙️ Generar configuración ERP", disabled=not process):

    llm = load_llm()

    prompt = PROMPT_ERP.format(
        erp_system=erp_system,
        process=process,
        context=context
    )

    response = llm.invoke([
        HumanMessage(content=prompt)
    ])

    data = parse_json(response.content)

    if not data:
        st.error("No se pudo generar la configuración ERP.")
        st.code(response.content)
        st.stop()

    st.success("Configuración generada correctamente")

    # ─────────────────────────────
    # VISUALIZACIÓN
    # ─────────────────────────────

    st.subheader("📌 Resumen del proceso")
    st.write(data.get("resumen_proceso", ""))

    st.subheader("🏢 Módulos ERP involucrados")
    st.write(data.get("modulos_erp_involucrados", []))

    st.subheader("⚙️ Configuración paso a paso")
    st.write(data.get("configuracion_paso_a_paso", []))

    st.subheader("🔑 Parámetros clave")
    st.write(data.get("parametros_clave", []))

    st.subheader("🗄️ Tablas afectadas")
    st.write(data.get("tablas_afectadas", []))

    st.subheader("📋 Reglas de negocio")
    st.write(data.get("reglas_de_negocio", []))

    st.subheader("🧪 Casos de prueba")
    st.write(data.get("casos_de_uso_prueba", []))

    st.subheader("⚠️ Riesgos")
    st.write(data.get("riesgos_configuracion", []))

    st.subheader("🛠️ Recomendaciones")
    st.write(data.get("recomendaciones", []))

    st.subheader("🚨 Complejidad")
    st.write(data.get("nivel_complejidad", ""))

# ─────────────────────────────────────────────
# EXPORT (opcional simple)
# ─────────────────────────────────────────────

    st.download_button(
        "📥 Descargar JSON",
        data=json.dumps(data, indent=2, ensure_ascii=False),
        file_name="configuracion_erp.json",
        mime="application/json"
    )