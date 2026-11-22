# CrystalWork — Backend

Plataforma para registrar y gestionar cotizaciones, proyectos y clientes de una
fábrica de ventanas de aluminio. API en **Django 6 + DRF** (autenticación JWT).

El frontend (React) está en el repositorio `crystalworkfe`.

---

## Puesta en marcha en una máquina nueva

La base de datos **no** se versiona, así que en una máquina nueva arranca vacía.
Hay que instalar dependencias, aplicar migraciones y **cargar datos iniciales**;
sin datos de catálogo (precios y planchas de vidrio) no se pueden crear
cotizaciones.

### 1. Backend

```bash
cd CrystalWorkBe
python -m venv venv
# Windows:  venv\Scripts\activate     |  Linux/Mac:  source venv/bin/activate
pip install -r requirements.txt

# Configuración: crea tu .env a partir de la plantilla (el .env NO se versiona)
copy .env.example .env      # Windows   |   Linux/Mac:  cp .env.example .env
# genera una SECRET_KEY y pégala en el .env:
python -c "from django.core.management.utils import get_random_secret_key; print(get_random_secret_key())"

python manage.py migrate
```

> En desarrollo, si no creas el `.env`, el proyecto funciona igual con una clave
> insegura de respaldo. Para producción el `.env` (con `SECRET_KEY` propia y
> `DEBUG=False`) es **obligatorio**.

### 2. Datos iniciales — elige UNA opción

**Opción A — Datos de demo (recomendada para empezar de cero)**

Crea el administrador del sistema, una empresa de prueba (**Aluminios Las
Vegas**) con su jefe y operario, y el catálogo completo con pesos, tamaños y
precios de referencia (sin esto no se puede cotizar). Además genera datos de
ejemplo:

```bash
python manage.py seed_demo             # mínimo: 2 clientes con 2 proyectos c/u (para verificar)
python manage.py seed_demo --extenso   # demo grande: 10 clientes, 4 cotizaciones pendientes y ~80 proyectos con historial
python manage.py seed_demo --reset      # borra los datos de prueba y recrea desde cero (combinable con --extenso)
```

Sin `--reset` es idempotente (se puede correr varias veces y no pisa valores ya
editados). Con `--reset` limpia los datos de prueba antes de poblar. Usa
`--extenso` para que el dashboard tenga datos realistas. Toda empresa que cree
el administrador nace con este mismo catálogo de referencia.

Usuarios que crea (**credenciales de desarrollo/demo, contraseñas conocidas**):

| Usuario    | Contraseña      | Rol                |
|------------|-----------------|--------------------|
| `admin`    | `admin12345`    | Administrador del sistema (superusuario) |
| `jefe`     | `jefe12345`     | Jefe               |
| `operario` | `operario12345` | Operario           |

> ⚠️ **Estas credenciales son solo para desarrollo/demostración.** Nunca deben
> usarse en producción. Por eso `seed_demo` está **bloqueado con `DEBUG=False`**
> (aborta salvo que se pase `--force`), para que estos usuarios de contraseña
> conocida no se creen por accidente en un entorno real. En producción, crea el
> superusuario con `python manage.py createsuperuser` y una contraseña fuerte.

**Opción B — Replicar los datos actuales de otra máquina**

`seed_data.json` (versionado) es un snapshot de la demo completa —la misma que
produce `seed_demo --extenso`— con empresa, usuarios, catálogo, clientes,
cotizaciones y proyectos. En la máquina nueva, sobre una base recién migrada:

```bash
python manage.py loaddata seed_data.json
```

Esto restaura todo tal como estaba. Si prefieres regenerar la demo de forma
reproducible en vez de cargar el snapshot, usa `seed_demo --extenso` (Opción A).

Para regenerar el respaldo en la máquina de origen (UTF‑8):

```bash
# Windows PowerShell:  $env:PYTHONUTF8=1
PYTHONUTF8=1 python manage.py dumpdata --indent 2 \
  -e contenttypes -e auth.permission -e admin.logentry -e sessions \
  -o seed_data.json
```

> Si ya abriste la app en la máquina nueva y se crearon datos sueltos, parte de
> una base limpia: borra `db.sqlite3`, corre `migrate` y recién ahí `loaddata`.

### 3. Levantar el servidor

```bash
python manage.py runserver   # http://127.0.0.1:8000
```

### 4. Frontend

```bash
cd ../crystalworkfe
npm install
npm run dev
```

El frontend apunta por defecto a `http://127.0.0.1:8000`. Si el backend corre en
otra dirección/puerto, crea `crystalworkfe/.env`:

```
VITE_API_URL=http://<host>:<puerto>
```

---

## Configuración por entorno (variables)

Las variables se definen en `CrystalWorkBe/.env` (lo carga `python-dotenv` al
iniciar) o en el panel del hosting. La plantilla versionada es
[.env.example](.env.example): cópiala a `.env` y completa los valores. El `.env`
**no** se versiona (está en `.gitignore`), así que cada equipo tiene el suyo.

| Variable | Para qué |
|---|---|
| `SECRET_KEY` | **Obligatoria en producción.** Sin ella se usa una clave insegura de desarrollo. Generar: `python -c "from django.core.management.utils import get_random_secret_key; print(get_random_secret_key())"`. |
| `DEBUG` | `False` en producción. **En desarrollo local usa `True`** (sirve estáticos del admin y habilita la interfaz navegable de DRF). |
| `ALLOWED_HOSTS` | Hosts permitidos, separados por coma. |
| `POSTGRES_DB`, `POSTGRES_USER`, `POSTGRES_PASSWORD`, `POSTGRES_HOST`, `POSTGRES_PORT` | Cambian la base a PostgreSQL automáticamente. |
| `CSRF_TRUSTED_ORIGINS` | Orígenes confiables para el admin. |
| `CORS_ALLOWED_ORIGINS` | Orígenes del frontend permitidos (coma, con esquema). Si se deja vacío, se permiten todos (cómodo en local). **Defínelo en producción.** |
| `ENABLE_HTTPS` | `True` solo si sirves tras HTTPS: activa redirección a https, HSTS y cookies `Secure`. Por defecto `False` (HTTP). |
| `ADMIN_URL` | Ruta secreta del admin de Django en producción. Si se deja vacío con `DEBUG=False`, el admin **no se expone** (`/admin/` → 404). En desarrollo el admin está siempre en `/admin/`. |

---

## Seguridad

Controles aplicados (referencia: OWASP API Security Top 10):

- **Autenticación** JWT (SimpleJWT) con **rotación y blacklist de refresh tokens**; el login (`/api/token/`) tiene **límite de intentos** (anti fuerza bruta).
- **Autorización** por empresa (aislamiento multiempresa, sin acceso cruzado) y por rol (`EsJefe` / admin), validada en el servidor.
- **Límite de recursos**: paginación de los listados (`?page`/`?page_size`) y *rate limiting* global; límite de tamaño del cuerpo de las peticiones.
- **Configuración**: la interfaz navegable de DRF y el admin solo se exponen en desarrollo (en producción responden JSON / 404); CORS restringible por `CORS_ALLOWED_ORIGINS`; HTTPS opcional por `ENABLE_HTTPS`.
- **Datos de demo**: `seed_demo` crea usuarios con contraseñas conocidas y por eso está **bloqueado con `DEBUG=False`** (requiere `--force`). En producción usa `createsuperuser` con una contraseña fuerte.

> El cifrado en tránsito (HTTPS) lo provee la infraestructura (reverse proxy / plataforma). Si sirves por HTTP, las credenciales y los tokens viajan sin cifrar: úsalo solo en redes confiables o demostraciones.

---

## Comandos útiles

```bash
python manage.py createsuperuser        # crear un admin
python manage.py changepassword <user>  # resetear una contraseña
python manage.py seed_demo               # empresa/usuarios/catálogo + datos de ejemplo
python manage.py seed_demo --extenso --reset  # recrear la demo grande desde cero
python manage.py runserver --insecure    # (dev) servir estáticos del admin con DEBUG=False
```
