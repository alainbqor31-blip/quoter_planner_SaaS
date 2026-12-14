# CLAUDE.md — WorkroomPlan (nombre provisional)

Este archivo lo lee Claude Code al inicio de cada sesión. Mantenlo al día: si una decisión cambia, cámbiala aquí.

## Qué es el producto

App web (SaaS) para talleres de tapicería en EE. UU. que trabajan por pedido, en especial talleres
"trade/contract" que fabrican para diseñadores de interiores. Resuelve tres cosas conectadas:

1. **Cotizar** rápido y bien (precio + mano de obra + materiales).
2. **Calcular yardaje** de tela de forma confiable y explicable.
3. **Planear la producción**: una cotización aprobada se vuelve pedido, el motor asigna tareas a
   tapiceros y fechas, y se ve en un Gantt.

Mercado objetivo: talleres de 10+ empleados. Precio objetivo: 450–1.000 USD/mes por taller.

## Fase actual

Prototipo para **un solo taller piloto** (taller que trabaja únicamente con diseñadores).
El fundador dedica ~8 h/semana. Prioridad: que el taller use algo real lo antes posible.

| Fase | Entrega | Estado |
|---|---|---|
| 1 | Recolección de datos del taller (modelos, procesos, tiempos, reglas de yardaje) | En curso |
| 2 | Cotizador: catálogo, yardaje por tabla, precio, PDF | Pendiente |
| 3 | Pedidos + motor de planeación (CP-SAT) + Gantt | Pendiente |
| 4 | Registro de avance en piso (tablet) + reprogramación | Pendiente |

### Fuera de alcance por ahora (NO construir sin que se pida explícitamente)

- Multi-tenant (varios talleres en la misma instancia)
- Suscripciones / cobro (Stripe)
- Integración con QuickBooks
- App móvil nativa
- Pagos de clientes finales
- Cálculo geométrico de cortes / nesting

## Stack

- **Python** (versión estable actual) + **Django** (LTS o estable actual)
- **PostgreSQL** (SQLite permitido solo en desarrollo local)
- **Django admin** para todas las pantallas de captura (catálogo, clientes, telas, trabajadores).
  No construir pantallas a mano si el admin sirve.
- **HTMX** + plantillas de Django para las pocas pantallas interactivas (cotizador, tablero del piso).
  No usar React ni un frontend SPA.
- **OR-Tools (CP-SAT)** para el motor de planeación
- **WeasyPrint** para el PDF de cotización
- **Frappe Gantt** para la vista Gantt
- **pytest + pytest-django** para pruebas, **ruff** para lint y formato
- Hosting (más adelante): Render, Railway o Fly.io

## Estructura de apps Django

```
config/            # settings, urls
catalog/           # FurnitureModel, Operation (plantillas de procesos), Fabric, Option
customers/         # Customer (diseñador / firma), Contact
quotes/            # Quote, QuoteLine, cálculo de yardaje y precio, PDF
orders/            # Order, OrderLine (nacen de una Quote aprobada)
scheduling/        # integración Django <-> motor; Task, ScheduleRun
  engine/          # motor puro: SIN imports de Django
shopfloor/         # pantallas de piso: iniciar / terminar tarea
data/private/      # datos reales del taller — en .gitignore, NUNCA se commitean
fixtures/          # datos de ejemplo anonimizados para pruebas y demos
```

## Modelo de dominio (borrador, se ajusta con los datos reales)

- **Customer**: diseñador o firma de diseño. Términos de pago, contacto.
- **FurnitureModel**: tipo de mueble (sofá 3 puestos, silla de comedor, cabecero, banqueta...).
  Tiene yardaje base, operaciones estándar y opciones.
- **Operation** (plantilla): paso del proceso (desarme, marco, cinchas/resortes, espuma, corte,
  costura, tapizado, acabado, inspección). Orden en la secuencia, horas estándar, habilidad requerida.
- **Worker**: tapicero / costurera. Habilidades, horas disponibles por día, días no laborables.
- **Fabric**: ancho (pulgadas), repetición vertical y horizontal (pulgadas), si se puede "railroad",
  si es COM. Precio por yarda si la suministra el taller.
- **Quote / QuoteLine**: modelo, cantidad, tela, opciones (vivos, cojines sueltos, capitoné, botones),
  yardaje calculado (con desglose), horas de mano de obra, materiales, precio.
- **Order / OrderLine**: se crea desde una Quote aprobada. Fecha de entrega comprometida,
  fecha de llegada de la tela (COM), prioridad.
- **Task**: instancia de una Operation para una OrderLine. Asignado a, inicio/fin planeado,
  inicio/fin real, estado, bloqueada (no mover).

## Glosario del oficio (inglés / español)

| Término | Significado |
|---|---|
| Yardage | Yardaje: yardas de tela necesarias |
| COM (Customer's Own Material) | Tela que envía el cliente/diseñador; el taller no la vende pero depende de su llegada |
| COL (Customer's Own Leather) | Igual, en cuero (se mide en pies cuadrados / pieles) |
| Pattern repeat (vertical / horizontal) | Repetición del estampado; aumenta el yardaje para hacer coincidir el dibujo |
| Railroading | Usar la tela girada 90° (el ancho del rollo corre a lo largo del mueble) |
| Welting / piping | Vivos (cordón forrado en las costuras) |
| Self-welt / contrast welt | Vivo en la misma tela / en tela de contraste |
| Loose vs. attached cushions | Cojines sueltos vs. fijos |
| Tufting | Capitoné |
| Frame | Estructura / armazón |
| Webbing / springs | Cinchas / resortes |
| Muslin | Tela de forro previa al tapizado final |
| Workroom | Taller (en especial el que trabaja para diseñadores) |
| Lead time | Tiempo de entrega |

## Reglas de negocio

### Yardaje
- Primera versión: **por tabla**, no geométrico. Yardaje base por modelo (definido para tela lisa
  de 54" de ancho) + ajustes por: ancho de la tela, repetición vertical/horizontal, railroading,
  vivos, cojines, opciones.
- Todos los factores y valores son **configurables por el taller** (en la base de datos), nunca
  constantes en el código.
- El cálculo siempre devuelve un **desglose** legible (base + cada ajuste), no solo el total.
- Redondear hacia arriba al 1/4 de yarda (configurable).
- Si falta un dato necesario (p. ej. repetición desconocida), **marcarlo como advertencia**;
  nunca suponer un valor en silencio.

### Dinero y unidades
- Dinero con `Decimal`, nunca `float`.
- Unidades de EE. UU.: pulgadas, yardas, pies cuadrados para cuero. Horas en decimal.
- Moneda: USD.

### Motor de planeación (`scheduling/engine/`)
- Código **puro**: entra un objeto de datos (dataclasses), sale un plan. Sin Django, sin base de datos.
  Debe poder probarse aislado.
- Restricciones: precedencia de operaciones dentro de cada pieza, habilidad del trabajador,
  capacidad diaria por trabajador, calendario laboral, fecha de llegada de COM (no se corta antes),
  tareas bloqueadas o ya iniciadas no se mueven.
- Objetivo: minimizar el retraso ponderado (por prioridad) y luego el makespan.
- Fechas de entrega como restricción **blanda** (con penalización), para que siempre haya solución.
- Límite de tiempo de resolución configurable (por defecto 20 s) y semilla fija (resultados reproducibles).
- Mantener una **heurística base** (EDD: primero la fecha de entrega más próxima) para comparar
  y como respaldo si el solver no encuentra solución a tiempo.
- El resultado debe poder **explicar** por qué un pedido queda tarde (cuello de botella, habilidad, COM).

## Convenciones de código

- Código, nombres de variables, modelos y commits en **inglés**. Documentación interna puede ir en español.
- Interfaz en inglés, con i18n de Django preparada; las pantallas del piso también en español.
- Type hints en funciones nuevas.
- Pruebas **obligatorias** para el cálculo de yardaje, el cálculo de precio y el motor de planeación.
- Commits pequeños y descriptivos.
- `ruff check` y `ruff format` limpios antes de dar una tarea por terminada.

## Comandos (actualizar cuando exista el repositorio)

```bash
# entorno
python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt

# desarrollo
python manage.py migrate
python manage.py runserver

# pruebas y lint
pytest
ruff check . && ruff format .
```

## Cómo trabajar con Claude en este repositorio

1. **Plan primero.** Para cualquier tarea que toque más de un archivo, proponer un plan corto y
   esperar aprobación antes de editar.
2. **Tareas pequeñas** con un criterio claro de "terminado".
3. **Correr las pruebas** antes de dar una tarea por terminada.
4. **Avisar antes de cambiar modelos o crear migraciones** que alteren datos existentes.
5. **Nunca inventar datos del taller** (tiempos, yardajes, precios). Si falta, preguntar o usar un
   valor de ejemplo marcado claramente como `# PLACEHOLDER`.
6. **Respetar el alcance**: si algo parece necesario pero está en "Fuera de alcance", proponerlo,
   no construirlo.
7. Al terminar una sesión, **agregar una entrada a `PROGRESO.md`**: qué se hizo, qué quedó
   pendiente y cuál es el siguiente paso.
8. Ver `PROGRESO.md` al inicio de cada sesión para saber dónde quedó el trabajo.
