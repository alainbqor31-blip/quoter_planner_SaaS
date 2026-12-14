# PROGRESO

Bitácora del proyecto. Una entrada por sesión, la más reciente arriba.
Formato: fecha, horas, qué se hizo, qué quedó pendiente, siguiente paso (una sola acción concreta).

---

## 2026-12-14 — Proyecto Django base

**Hecho**
- Proyecto Django 5.2 LTS (`config/`) con las apps vacías del CLAUDE.md: `catalog`, `customers`,
  `quotes`, `orders`, `scheduling` (con `engine/` puro) y `shopfloor`.
- Settings: `SECRET_KEY`, `DEBUG` y `ALLOWED_HOSTS` por variables de entorno; SQLite en desarrollo;
  i18n en inglés con español preparado; zona horaria America/New_York.
- `pyproject.toml` con pytest-django y ruff (E, F, I, UP, B, DJ; línea de 100).
- Pruebas de humo: el login del admin carga y `scheduling.engine` no importa Django.
- `.gitignore` excluye `data/private/`, `.env`, `db.sqlite3` y `.venv/`.

**Pendiente**
- Configurar PostgreSQL (cuando haya hosting o el primer modelo real).
- Agregar OR-Tools y WeasyPrint en las fases que los usen.

**Siguiente paso**
- Pedir al dueño del taller 10–20 cotizaciones pasadas (con su yardaje real) y la lista de tapiceros
  con sus especialidades.

---

## 2026-12-14 — 1 h

**Hecho**
- Definidos alcance, stack y fases del prototipo.
- Creados `CLAUDE.md`, `PROGRESO.md` e instrucciones del Project en Claude.

**Pendiente**
- Crear el repositorio y el proyecto Django vacío.
- Reunir con el taller piloto: lista de modelos de mueble, procesos y tiempos, cotizaciones pasadas,
  reglas de yardaje que usan hoy.
- Acordar por escrito con el taller: propiedad del software (de la LLC) y uso de sus datos.

**Siguiente paso**
- Pedir al dueño del taller 10–20 cotizaciones pasadas (con su yardaje real) y la lista de tapiceros
  con sus especialidades.

---

<!-- Plantilla para nuevas entradas:

## AAAA-MM-DD — X h

**Hecho**
-

**Pendiente**
-

**Siguiente paso**
-

-->
