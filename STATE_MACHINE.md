# Máquina de Estados: Solicitud de Materiales por WhatsApp

## 1. Estados Definidos

```
START
  ↓
ASK_NAME (Q1)
  ↓
ASK_WHEN (Q2)
  ↓
ASK_LOCATION (Q3)
  ↓
COLLECT_MATERIALS (Q4)
  ↓
CONFIRM_SAVED
  ↓
[FIN] (estado eliminado de Redis)

Transiciones especiales:
- Cualquier estado → CANCELLED (si usuario escribe "CANCELAR")
- Cualquier estado → REINICIAR (si usuario escribe "REINICIAR")
- Cualquier estado → EXPIRED (si pasan 10 minutos sin completar)
```

## 2. Definición de Estados

### START
**Descripción**: Estado inicial. Usuario envía primer mensaje.

**Acciones**:
- Crear ticket con: phone, timestamp_inicio
- Iniciar timer de 10 minutos
- Guardar en Redis con TTL 600s

**Respuesta del sistema**:
```
¡Hola! 👋 Bienvenido a Thermowall.
Voy a ayudarte a registrar tu solicitud de materiales.

¿Cuál es tu nombre y apellido?
```

**Transición**:
- Mensaje válido (no vacío) → ASK_NAME
- "CANCELAR" → CANCELLED
- "REINICIAR" → START (reinicia)

---

### ASK_NAME
**Descripción**: Esperando nombre del solicitante.

**Datos esperados**: Nombre y apellido (texto libre)

**Validaciones**:
- No vacío
- Mínimo 3 caracteres
- Máximo 100 caracteres

**Acciones**:
- Guardar: `ticket.nombre = mensaje`
- Actualizar timestamp_ultima_actividad
- Renovar TTL en Redis

**Respuesta del sistema**:
```
Gracias, {nombre}.

¿Para cuándo necesitas los materiales?
(Ej: hoy, mañana, 15/01/2026, 15/01/2026 14:00)
```

**Transición**:
- Mensaje válido → ASK_WHEN
- "CANCELAR" → CANCELLED
- "REINICIAR" → START
- Timeout (10 min) → EXPIRED

---

### ASK_WHEN
**Descripción**: Esperando fecha/hora requerida.

**Datos esperados**: Fecha y/u hora (texto flexible)

**Validaciones**:
- No vacío
- Intentar parsear a formato ISO (si falla, guardar como texto literal)

**Acciones**:
- Guardar: `ticket.para_cuando = mensaje` (o fecha parseada)
- Actualizar timestamp_ultima_actividad
- Renovar TTL en Redis

**Respuesta del sistema**:
```
Perfecto. Anotado: {para_cuando}

¿En qué obra o ubicación?
(Ej: Obra Centro, Providencia)
```

**Transición**:
- Mensaje válido → ASK_LOCATION
- "CANCELAR" → CANCELLED
- "REINICIAR" → START
- Timeout → EXPIRED

---

### ASK_LOCATION
**Descripción**: Esperando obra/ubicación.

**Datos esperados**: Nombre de obra + comuna/ciudad

**Validaciones**:
- No vacío
- Mínimo 3 caracteres

**Acciones**:
- Guardar: `ticket.ubicacion = mensaje`
- Actualizar timestamp_ultima_actividad
- Renovar TTL en Redis

**Respuesta del sistema**:
```
Anotado: {ubicacion}

Ahora, escribe el detalle de los materiales.
Formato ideal: cantidad - unidad - descripción
Ej: 20 - sacos - cemento

Puedes enviar varios mensajes. Cuando termines, escribe: LISTO
```

**Transición**:
- "LISTO" (después de al menos 1 mensaje de material) → CONFIRM_SAVED
- Mensaje de material válido → COLLECT_MATERIALS (acumula)
- "CANCELAR" → CANCELLED
- "REINICIAR" → START
- Timeout → EXPIRED

---

### COLLECT_MATERIALS
**Descripción**: Recopilando detalle de materiales (puede ser múltiples mensajes).

**Datos esperados**: Líneas de materiales o "LISTO"

**Validaciones**:
- Cada línea no vacía
- Mínimo 1 línea de material antes de "LISTO"

**Acciones**:
- Si mensaje != "LISTO":
  - Concatenar: `ticket.materiales += "\n" + mensaje`
  - Actualizar timestamp_ultima_actividad
  - Renovar TTL en Redis
  - Responder: "Anotado. Continúa o escribe LISTO cuando termines."
- Si mensaje == "LISTO":
  - Marcar como listo
  - Pasar a CONFIRM_SAVED

**Respuesta del sistema**:
```
✓ Anotado.
Continúa agregando materiales o escribe LISTO cuando termines.
```

(Al escribir LISTO):
```
Perfecto. Voy a guardar tu solicitud...
```

**Transición**:
- "LISTO" → CONFIRM_SAVED
- Mensaje de material → COLLECT_MATERIALS (se queda)
- "CANCELAR" → CANCELLED
- "REINICIAR" → START
- Timeout → EXPIRED

---

### CONFIRM_SAVED
**Descripción**: Solicitud completada y guardada en Google Sheets.

**Acciones**:
- Generar ID único: `SOLICITUD_{timestamp}_{phone_hash}`
- Guardar fila en Google Sheets:
  - A: ID
  - B: Fecha (YYYY-MM-DD)
  - C: Hora (HH:MM:SS)
  - D: Teléfono
  - E: Nombre
  - F: Para cuándo
  - G: Ubicación
  - H: Materiales
  - I: COMPLETADO
  - J: Timestamp ISO
- Enviar resumen por WhatsApp
- Eliminar estado de Redis (TTL expira)

**Respuesta del sistema**:
```
✅ Solicitud registrada exitosamente:

📋 Resumen:
• Nombre: {nombre}
• Para cuándo: {para_cuando}
• Obra: {ubicacion}
• Materiales:
{materiales}

🔢 ID: {id_solicitud}

Si necesitas agregar otra solicitud, escribe: SOLICITAR
```

**Transición**:
- Automático → [FIN] (estado eliminado)
- Próximo mensaje con "SOLICITAR" → START
- Próximo mensaje genérico → START

---

### CANCELLED
**Descripción**: Usuario canceló el proceso.

**Acciones**:
- Guardar en Google Sheets con Estado = CANCELADO
- Enviar confirmación
- Eliminar estado de Redis

**Respuesta del sistema**:
```
❌ Solicitud cancelada.

Si deseas crear una nueva solicitud, escribe: SOLICITAR
```

**Transición**:
- Automático → [FIN]
- Próximo mensaje → START

---

### EXPIRED
**Descripción**: Se venció el plazo de 10 minutos.

**Acciones**:
- Guardar en Google Sheets con Estado = EXPIRADO
- Enviar notificación
- Eliminar estado de Redis

**Respuesta del sistema**:
```
⏱️ Se venció el tiempo de 10 minutos para completar la solicitud.

Para crear una nueva solicitud, escribe: SOLICITAR
o envía cualquier mensaje para comenzar de nuevo.
```

**Transición**:
- Automático → [FIN]
- Próximo mensaje → START

---

## 3. Estructura de Datos del Ticket (Redis)

```json
{
  "phone": "+56912345678",
  "estado": "ASK_LOCATION",
  "timestamp_inicio": "2026-01-10T14:30:00Z",
  "timestamp_ultima_actividad": "2026-01-10T14:32:15Z",
  "nombre": "Juan Pérez",
  "para_cuando": "15/01/2026 14:00",
  "ubicacion": "Obra Centro, Providencia",
  "materiales": "20 - sacos - cemento\n15 - metros - tubo PVC",
  "materiales_listo": false
}
```

**Clave en Redis**: `ticket:{phone}` (Ej: `ticket:+56912345678`)
**TTL**: 600 segundos (10 minutos)

---

## 4. Transiciones Especiales

### Comando "CANCELAR"
- **Disponible en**: Cualquier estado excepto START
- **Efecto**: Ir a CANCELLED
- **Nota**: Se guarda en Sheets con Estado = CANCELADO

### Comando "REINICIAR"
- **Disponible en**: Cualquier estado
- **Efecto**: Volver a START (borra datos previos)
- **Nota**: No se guarda en Sheets

### Comando "SOLICITAR"
- **Disponible en**: Después de CONFIRM_SAVED, CANCELLED o EXPIRED
- **Efecto**: Iniciar nuevo flujo (ir a START)
- **Nota**: Crea nuevo ticket con nuevo timestamp

### Expiración por Timeout
- **Condición**: `now - timestamp_inicio > 600 segundos`
- **Detección**: Al recibir mensaje o por job de limpieza
- **Efecto**: Ir a EXPIRED
- **Nota**: Se guarda en Sheets con Estado = EXPIRADO

---

## 5. Matriz de Transiciones

| Estado Actual | Entrada | Validación | Siguiente Estado |
|---|---|---|---|
| START | Cualquier texto | No vacío | ASK_NAME |
| START | CANCELAR | - | CANCELLED |
| ASK_NAME | Texto ≥ 3 caracteres | Válido | ASK_WHEN |
| ASK_NAME | CANCELAR | - | CANCELLED |
| ASK_NAME | REINICIAR | - | START |
| ASK_WHEN | Texto no vacío | Válido | ASK_LOCATION |
| ASK_WHEN | CANCELAR | - | CANCELLED |
| ASK_WHEN | REINICIAR | - | START |
| ASK_LOCATION | Texto ≥ 3 caracteres | Válido | COLLECT_MATERIALS |
| ASK_LOCATION | CANCELAR | - | CANCELLED |
| ASK_LOCATION | REINICIAR | - | START |
| COLLECT_MATERIALS | Texto no vacío | Válido | COLLECT_MATERIALS |
| COLLECT_MATERIALS | LISTO | ≥ 1 línea material | CONFIRM_SAVED |
| COLLECT_MATERIALS | CANCELAR | - | CANCELLED |
| COLLECT_MATERIALS | REINICIAR | - | START |
| Cualquier | Timeout (>600s) | - | EXPIRED |

---

## 6. Manejo de Errores

| Error | Acción |
|---|---|
| Redis no disponible | Reintentar 3 veces, luego responder: "Error temporal. Intenta de nuevo." |
| Google Sheets API error | Registrar en log, responder: "Error al guardar. Contacta a soporte." |
| Teléfono inválido | Rechazar webhook, registrar en log |
| Mensaje muy largo | Truncar a 1000 caracteres, avisar al usuario |
| Rate limit (WhatsApp) | Encolar mensaje, reintentar con backoff exponencial |

---

## 7. Diagrama de Transiciones (ASCII)

```
                    ┌─────────────────────────────────┐
                    │          START                  │
                    │  "¿Cuál es tu nombre?"          │
                    └────────────┬────────────────────┘
                                 │
                    ┌────────────▼────────────────────┐
                    │        ASK_NAME                 │
                    │  "¿Para cuándo lo necesitas?"   │
                    └────────────┬────────────────────┘
                                 │
                    ┌────────────▼────────────────────┐
                    │       ASK_WHEN                  │
                    │  "¿En qué obra/ubicación?"      │
                    └────────────┬────────────────────┘
                                 │
                    ┌────────────▼────────────────────┐
                    │     ASK_LOCATION                │
                    │  "Detalle de materiales"        │
                    └────────────┬────────────────────┘
                                 │
                    ┌────────────▼────────────────────┐
                    │   COLLECT_MATERIALS             │
                    │  (múltiples mensajes)           │
                    │  Escribe LISTO cuando termines  │
                    └────────────┬────────────────────┘
                                 │
                    ┌────────────▼────────────────────┐
                    │     CONFIRM_SAVED               │
                    │  Guardar en Sheets              │
                    │  Enviar resumen                 │
                    └────────────┬────────────────────┘
                                 │
                    ┌────────────▼────────────────────┐
                    │  [FIN] - Eliminar de Redis      │
                    └─────────────────────────────────┘

Desde cualquier estado:
- "CANCELAR" → CANCELLED → [FIN]
- "REINICIAR" → START
- Timeout (10 min) → EXPIRED → [FIN]
```
