# 🧩🛠️ Troubleshooting de Integraciones

## 📌 Resumen del problema
Los datos enviados desde un formulario web no llegan a Salesforce

## 🔍 Causa raíz
- Falta de validación estricta de schema en los datos enviados
- Error en el mapeo de campos entre middleware y Salesforce

## 🧪 Diagnóstico paso a paso
- Verificar la estructura del JSON enviado desde el frontend
- Comparar la estructura del JSON recibido en el middleware con la esperada por Salesforce
- Analizar los logs de CloudWatch para ver si hay errores durante la transformación de datos

## ⚠️ Impacto
- Los leads no se registran correctamente en Salesforce
- Se pierden o alteran datos importantes

## 🛠️ Solución propuesta
- Agregar validación estricta de schema en los datos enviados desde el frontend
- Revisar y corregir el mapeo de campos entre middleware y Salesforce

## 💻 Código corregido
No aplica, se requiere revisión manual del código

## 🚀 Mejoras recomendadas
- Implementar logging para verificar los datos enviados y recibidos en cada servicio
- Agregar lógica de retry para evitar errores transitorios
- Validación de schema estricta en todos los puntos de entrada de datos

## 📊 Criticidad
Alto