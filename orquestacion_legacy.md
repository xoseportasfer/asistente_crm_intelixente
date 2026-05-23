# 🏗️🔗 Orquestación de Sistemas Legacy

## 📌 Resumen
Flujo de integración para automatizar el proceso de facturación de pedidos en AS/400, sincronización de datos de clientes entre Oracle y CRM, y envío automático de datos a SAP ECC.

## 🧩 Sistemas implicados
- AS/400
- Oracle DB
- CRM moderno (API REST)
- SAP ECC

## 🏛️ Arquitectura
{
  "patron": "Event-driven",
  "middleware": "Apache Kafka",
  "protocolo": "FTP"
}

## 🔁 Flujo de ejecución
- 1 | AS/400 → FTP interno corporativo : Exportación diaria de pedidos en formato CSV
- 2 | FTP interno corporativo → Apache Kafka : Lectura y procesamiento del archivo CSV
- 3 | Apache Kafka → Oracle DB : Actualización de datos de clientes
- 4 | Apache Kafka → CRM moderno (API REST) : Sincronización de datos de clientes
- 5 | Apache Kafka → SAP ECC : Envío automático de datos para facturación

## 🔄 Transformaciones de datos
- Mapping de campos
- Normalización de formatos
- Conversión de estructuras

## 🔌 Integraciones API
- PUT /api/clientes | Actualización de datos de clientes en CRM moderno

## ⚠️ Manejo de errores
- Reintentos
- Cola de mensajes
- Fallback manual

## 🚨 Riesgos
- Latencia entre sistemas
- Incompatibilidad de formatos
- Dependencia de sistemas legacy

## 📌 Recomendaciones
- Implementar un proceso de validación de datos antes de la sincronización
- Monitorizar el flujo de integración para detectar errores y retrasos
- Optimizar el procesamiento de datos en Apache Kafka

## 📊 Nivel de automatización
Alto