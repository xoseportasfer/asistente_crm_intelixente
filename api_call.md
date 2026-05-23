# 🔗🤖 API GenAI Engine

## 🎯 Intención
Crear un nuevo cliente y consultar sus últimos pedidos

## ⚙️ Tipo de API
REST

## 🌐 Endpoint
/api

## 📡 Método
POST / POST / GET

## 📦 Payload
{
  "client": {
    "name": "TechNova Solutions",
    "email": "contacto@technova.com",
    "phone": "+34 600 123 123"
  }
}

## 🔎 Query GraphQL


## 📋 Pasos de ejecución
- Crear el cliente con los datos proporcionados
- Asignar el cliente al comercial Juan Pérez
- Etiquetar el cliente como lead caliente
- Consultar los últimos pedidos del cliente
- Verificar si tiene al menos un pedido en los últimos 30 días
- Si es así, actualizar el estado de los pedidos a 'activo'

## ✅ Validaciones
- El cliente se ha creado correctamente
- El cliente se ha asignado al comercial Juan Pérez
- El cliente se ha etiquetado como lead caliente
- Los últimos pedidos del cliente se han obtenido correctamente
- El cliente tiene al menos un pedido en los últimos 30 días
- El estado de los pedidos se ha actualizado correctamente

## ⚠️ Riesgos
- Error al crear el cliente
- Error al asignar el cliente al comercial Juan Pérez
- Error al etiquetar el cliente como lead caliente
- Error al consultar los últimos pedidos del cliente
- Error al verificar si tiene al menos un pedido en los últimos 30 días
- Error al actualizar el estado de los pedidos

## 📤 Respuesta esperada
Respuestas correctas en cada paso de la ejecución