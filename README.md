# Turnero — Sistema de turnos con seña online

Sistema de reservas para un negocio de servicios (peluquería, taller, consultorio, etc.):
el cliente elige un servicio, ve los horarios realmente disponibles, reserva y paga una
seña por Mercado Pago para confirmar. El dueño del negocio gestiona todo desde un panel
de administración.

## El problema que resuelve

Un negocio chico que agenda turnos a mano (WhatsApp, agenda de papel) pierde tiempo
coordinando y pierde plata con los no-shows. Cobrar una seña al reservar reduce las
ausencias, y automatizar la disponibilidad evita el ida y vuelta de "¿tenés libre el
jueves a las 4?".

## Funcionalidades

- Catálogo de servicios (nombre, duración, precio, % de seña configurable).
- Cálculo de horarios disponibles en tiempo real, evitando superposición con turnos ya
  reservados y horarios pasados.
- Reserva con pago de seña por **Mercado Pago (Checkout Pro)**: el turno queda
  "pendiente de pago" hasta que Mercado Pago confirma el pago vía webhook.
- El webhook nunca confía en lo que le llega en el POST — ante cada notificación, vuelve
  a consultar el pago real contra la API de Mercado Pago con el access token propio.
- Panel de administración (Django admin) para gestionar servicios y turnos.

## Arquitectura

Mismo enfoque que en mis otros proyectos: la lógica de negocio pura vive separada de
Django y de la base de datos, para poder testearla aislada.

```
backend/negocio/
  logic/           # lógica pura: cálculo de disponibilidad, cálculo de la seña
  payments/         # cliente de Mercado Pago (crear preferencia, consultar pago)
  services.py       # orquesta logic/ + modelos + payments/ — acá no hay lógica de negocio
  models.py          # Servicio, Turno
  api_views.py        # endpoints DRF
  tests/                # tests de logic/, sin tocar la base de datos

backend/disponibilidad_api/   # servicio async aparte (FastAPI), ver más abajo
```

### Por qué hay un segundo servicio (FastAPI) además de Django

`GET /servicios/{id}/horarios` es, con diferencia, el endpoint con más lecturas
concurrentes: cada visitante de la página de reserva lo consulta al elegir día, y de
nuevo cada vez que cambia de fecha en el calendario — antes de que exista ninguna
escritura. Ese patrón (mucha lectura concurrente, sin necesidad de transacción) es
justo el caso donde I/O async rinde más que un worker WSGI sync bloqueado esperando a
Postgres.

`backend/disponibilidad_api/` expone ese único endpoint con FastAPI + asyncpg, leyendo
de la misma base Postgres (solo lectura). No reimplementa la regla de negocio: importa
directo `negocio.logic.disponibilidad.calcular_horarios_disponibles`, la misma función
pura que ya usa Django y que ya está testeada — el servicio nuevo le cambia la entrada
de datos (Postgres async en vez del ORM) y la interfaz (OpenAPI autogenerado en
`/docs`), no la regla de negocio. Django/DRF sigue siendo el único que escribe (crear
turno, webhook de pago): ahí la consistencia importa más que la latencia.

## Stack

- **Backend:** Django 6 + Django REST Framework
- **Frontend:** React 19 + TypeScript + Vite
- **Base de datos:** PostgreSQL
- **Pagos:** Mercado Pago (Checkout Pro)
- **Servicio de disponibilidad:** FastAPI + asyncpg (async, solo lectura)
- **Infraestructura:** Docker + docker-compose (backend, disponibilidad-api, frontend con nginx, Postgres)

## Correr el proyecto

### Con Docker (recomendado)

```bash
cp .env.example .env      # completar con credenciales de PRUEBA de Mercado Pago
docker compose up --build
```

- Frontend: http://localhost:5173
- API: http://localhost:8000/api
- Admin: http://localhost:8000/admin
- API de disponibilidad (FastAPI): http://localhost:8001/servicios/{id}/horarios?dia=YYYY-MM-DD
  — documentación interactiva en http://localhost:8001/docs

### Sin Docker (desarrollo local)

Backend:

```bash
cd backend
python -m venv venv && source venv/Scripts/activate   # Windows
pip install -r requirements.txt
python manage.py migrate
python manage.py createsuperuser
python manage.py runserver
```

Sin variables de Postgres configuradas, usa SQLite automáticamente — no hace falta
instalar Postgres local solo para probar.

Frontend:

```bash
cd frontend
npm install
npm run dev
```

## Testing

```bash
cd backend && python manage.py test negocio
```

La lógica de disponibilidad y de cálculo de seña está cubierta con tests que no tocan
la base de datos (`SimpleTestCase`), mismo enfoque que en METANUTRIC.

El servicio de disponibilidad (FastAPI) se testea aparte, mockeando la capa de datos
(sin Postgres real):

```bash
cd backend
pip install -r disponibilidad_api/requirements-test.txt
pytest disponibilidad_api/tests
```

## Mercado Pago — probar sin plata real

Mercado Pago provee [credenciales y tarjetas de prueba](https://www.mercadopago.com.ar/developers/es/docs/checkout-pro/additional-content/your-integrations/test/cards)
para simular pagos aprobados/rechazados sin mover dinero real. Para que el webhook
llegue en desarrollo local (que no es accesible desde internet), se puede usar un túnel
como [ngrok](https://ngrok.com/) apuntando a `MERCADOPAGO_WEBHOOK_URL`.
