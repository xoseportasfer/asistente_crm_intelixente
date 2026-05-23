# 🧠🔁 Traductor de Lógica de Negocio Legacy

## 📌 Resumen
Calcula el interés diario para las cuentas bancarias según tipo de cuenta y saldo disponible.

## 📋 Reglas desglosadas

### Regla original
IF account_balance > 0 THEN
   IF account_type = "SAVINGS"
      interest_rate = 0.02
   ELSE
      interest_rate = 0.01
   END-IF

   interest = account_balance * interest_rate
   account_balance = account_balance + interest
ELSE
   interest = 0
END-IF
**Explicación:**
Si el saldo de la cuenta es mayor a cero, se calcula el interés diario según el tipo de cuenta. Si la cuenta es de ahorros, el interés será del 2%. En caso contrario, el interés será del 1%. El interés se multiplica por el saldo y se suma al mismo.
**Pseudocódigo Python:**

if account_balance > 0:
    if account_type == "SAVINGS":
        interest_rate = 0.02
    else:
        interest_rate = 0.01
    interest = account_balance * interest_rate
    account_balance += interest
else:
    interest = 0


## 📌 Especificación funcional
- El sistema debe calcular el interés diario para cada cuenta bancaria según su tipo y saldo disponible.
- Los intereses calculados deben ser sumados al saldo de la cuenta.

## 🧪 Casos de prueba
- Cuenta corriente con saldo positivo
  - Entrada: { "account_balance": 100, "account_type": "CURRENT" }
  - Esperado: { "interest": 2.0, "account_balance": 102.0 }
- Cuenta de ahorros con saldo positivo
  - Entrada: { "account_balance": 500, "account_type": "SAVINGS" }
  - Esperado: { "interest": 10.0, "account_balance": 510.0 }
- Cuenta con saldo cero
  - Entrada: { "account_balance": 0, "account_type": "CURRENT" }
  - Esperado: { "interest": 0.0, "account_balance": 0.0 }

## 🔗 Dependencias
- Tablas de cuentas y tipos de cuenta
- Sistema contable SAP (export manual)
- Archivos planos para reporting

## ⚠️ Riesgos
- Pérdida de lógica implícita en el código COBOL
- Ambigüedad en las reglas de interés legacy

## 📌 Recomendaciones
- Refactorización del código COBOL para mejorar la legibilidad y mantenibilidad.
- Mejoras en la arquitectura del sistema, como la creación de una API.

## 📊 Nivel de complejidad
Media