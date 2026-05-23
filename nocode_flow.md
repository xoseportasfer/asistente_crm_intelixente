# 🧩⚡ Automatización No-Code Inteligente

## 📌 Resumen
Cuando un cliente rellena un formulario en la web de contacto, se crea automáticamente un lead en HubSpot con una puntuación alta si tiene un email corporativo. Se envía una notificación a Slack al equipo de ventas, se cree una fila en Google Sheets con los datos del lead, se envía un email automático de bienvenida desde Gmail. Si el lead no abre el email en 3 días, se crea una tarea de seguimiento en HubSpot.

## ⚡ Plataforma recomendada
Zapier

## 🚀 Trigger
{
  "tipo": "webhook",
  "descripcion": "Formulario web de contacto"
}

## 🔁 Flujo
- Paso 1 | action | HubSpot CRM → Crear un lead
- Paso 2 | condition | HubSpot CRM → Si el email no es Gmail o Hotmail, asignar una puntuación alta
- Paso 3 | action | HubSpot CRM → Añadir el lead a la lista de clientes potenciales calientes
- Paso 4 | action | Slack → Enviar notificación al equipo de ventas
- Paso 5 | action | Google Sheets → Crear una fila con los datos del lead
- Paso 6 | action | Gmail → Enviar email automático de bienvenida
- Paso 7 | delay | None → None
- Paso 8 | action | HubSpot CRM → Crear una tarea de seguimiento

## 🔀 Condiciones
- El lead tiene un email corporativo
- El lead no ha abierto el email de bienvenida en los últimos 3 días

## 🔄 Transformaciones de datos
- Mapping de campos entre formulario web y HubSpot CRM

## 🔌 Integraciones
- HubSpot
- Slack
- Google Sheets
- Gmail

## ⚠️ Manejo de errores
- Reintento automático del email de bienvenida
- Notificación fallback en caso de error en Slack o Google Sheets
- Log de errores en Zapier

## 💡 Mejoras sugeridas
- Añadir un paso para enviar una notificación al equipo de marketing si el lead tiene un email corporativo
- Optimizar la puntuación del lead según otros criterios adicionales

## 📊 Nivel de complejidad
Media