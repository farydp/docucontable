# DocuContable

Aplicación web para contadores colombianos que digitaliza facturas y vales físicos mediante fotos, extrae datos con IA respetando la normativa DIAN, y los registra en Google Sheets.

## Stack

- **Backend**: Python 3.11, FastAPI, PostgreSQL, SQLAlchemy 2.0 async, Alembic
- **OCR**: Google Cloud Vision API (`DOCUMENT_TEXT_DETECTION`)
- **IA**: Claude (Anthropic) — intercambiable via `LLM_PROVIDER`
- **Imágenes**: OpenCV (corrección de perspectiva + nitidez)
- **Export**: Google Sheets (MVP) · Siigo (Fase 2)
- **Frontend**: React 18, Vite, TailwindCSS, React Query

## Desarrollo local

### Prerrequisitos
- Python 3.11+
- Node 20+
- PostgreSQL 16+
- Cuenta de Google Cloud con Vision API habilitada

### Backend

```bash
cd backend
python -m venv .venv
source .venv/bin/activate  # Windows: .venv\Scripts\activate
pip install -r requirements.txt

# Configurar variables de entorno
cp .env.example .env
# Editar .env con sus credenciales

# Crear la base de datos
createdb docucontable

# Ejecutar migraciones
alembic upgrade head

# Iniciar servidor de desarrollo
uvicorn app.main:app --reload --port 8000
```

La API estará disponible en `http://localhost:8000`.  
Documentación Swagger: `http://localhost:8000/docs`

### Frontend

```bash
cd frontend
npm install
npm run dev
```

El frontend estará en `http://localhost:5173`.

### Docker Compose (recomendado para desarrollo)

```bash
# Copiar y editar variables
cp backend/.env.example .env

# Levantar todo
docker-compose up --build
```

- Frontend: `http://localhost`
- Backend API: `http://localhost:8000`
- Docs: `http://localhost:8000/docs`

## Variables de entorno

Ver `backend/.env.example` para la lista completa.

Las variables más importantes:

| Variable | Descripción |
|---|---|
| `DATABASE_URL` | URL de conexión PostgreSQL asyncpg |
| `SECRET_KEY` | Clave secreta JWT (mínimo 32 caracteres) |
| `LLM_PROVIDER` | Proveedor IA: `claude` (otros en Fase 2) |
| `LLM_API_KEY` | API key del proveedor LLM |
| `GOOGLE_APPLICATION_CREDENTIALS` | Ruta al JSON de credenciales Google |
| `GOOGLE_CREDENTIALS_JSON` | Alternativa: contenido JSON como string (Railway) |

## Credenciales Google

1. Crear proyecto en [Google Cloud Console](https://console.cloud.google.com)
2. Habilitar **Cloud Vision API** y **Google Sheets API**
3. Crear cuenta de servicio → descargar JSON
4. **Desarrollo**: guardar como `backend/google-credentials.json`
5. **Producción**: pegar el contenido JSON en la variable `GOOGLE_CREDENTIALS_JSON`

## API

### Endpoints principales

```
POST /auth/register          Registrar contador
POST /auth/login             Iniciar sesión → JWT
GET  /auth/me                Perfil del usuario

POST /companies/             Crear empresa
GET  /companies/             Listar empresas
PUT  /companies/{id}         Actualizar empresa (incluye sheets_spreadsheet_id)
POST /companies/{id}/puc/seed  Cargar PUC colombiano estándar

POST /companies/{id}/documents/upload   Subir imagen → pipeline IA
GET  /companies/{id}/documents/         Listar con filtros
PUT  /companies/{id}/documents/{doc_id} Editar datos extraídos
POST /companies/{id}/documents/{doc_id}/export/sheets  Exportar a Sheets
```

## Pipeline de procesamiento

```
Imagen → OpenCV (perspectiva + nitidez) → Google Vision OCR → Claude LLM → DB
```

1. **OpenCV**: Detección de bordes del documento, corrección de perspectiva, binarización adaptativa, sharpening
2. **Google Vision**: `DOCUMENT_TEXT_DETECTION` para extraer texto estructurado
3. **Claude**: Parseo de datos contables con contexto PUC colombiano
4. **DB**: Guardado con confianza, cuenta PUC sugerida y datos del tercero

## Despliegue en producción

### Backend en Railway

1. Crear cuenta en [railway.app](https://railway.app)
2. **New Project → Deploy from GitHub** → seleccionar `docucontable`
3. Agregar variables del `.env.example` en el panel de Railway
4. Para Google credentials: pegar el JSON completo en `GOOGLE_CREDENTIALS_JSON`
5. Agregar servicio **PostgreSQL** desde Railway (conecta automáticamente via `DATABASE_URL`)
6. Deploy automático al detectar el Dockerfile

### Frontend en Vercel

1. Crear cuenta en [vercel.com](https://vercel.com)
2. **New Project → importar desde GitHub** → seleccionar `docucontable/frontend`
3. Agregar variable `VITE_API_URL` con la URL del backend de Railway
4. Deploy automático en cada push a `main`

## Fase 2 — Integración Siigo

Los puntos de extensión están marcados con `# TODO FASE 2:` en el código:

- `backend/app/services/siigo_service.py` — implementar OAuth2 + endpoints
- `backend/app/api/export.py` — activar ruta `/export/siigo`
- `backend/app/models/company.py` — campo `siigo_company_id` ya disponible

Ver comentarios en `siigo_service.py` para la guía de implementación.

## Estructura del proyecto

```
docucontable/
├── backend/
│   ├── app/
│   │   ├── main.py           ← FastAPI app + CORS + routers
│   │   ├── config.py         ← Settings con pydantic-settings
│   │   ├── database.py       ← Engine async + sesiones
│   │   ├── models/           ← SQLAlchemy 2.0 models
│   │   ├── schemas/          ← Pydantic schemas
│   │   ├── api/              ← Routers (auth, companies, documents, export)
│   │   ├── services/         ← image_processor, ocr, llm, sheets, siigo
│   │   └── data/             ← PUC colombiano + seed
│   ├── alembic/              ← Migraciones
│   └── tests/
├── frontend/
│   └── src/
│       ├── pages/            ← Login, Dashboard, Upload, History
│       ├── components/       ← Layout, InvoiceCard, ExtractedDataForm, ExportButton
│       └── services/api.js   ← Cliente Axios
├── .github/workflows/ci.yml
├── docker-compose.yml
└── railway.toml
```
