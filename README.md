# UGC AI Platform

Personal creator avatar platform for automated UGC content generation. Train a custom avatar (video + voice + image likeness), then generate full campaigns per product: script, talking-head video, lifestyle images, and social media copy — all from a single click.

## How It Works

1. **Set up your avatar** — Upload a training video, audio sample, and photos
2. **Train models** — HeyGen creates your avatar, clones your voice, and Flux LoRA learns your likeness
3. **Add brands & products** — Register the brands and products you'll promote
4. **Generate campaigns** — Select a product and platform, the pipeline generates everything:

```
Brand + Product + Platform
        ↓
   Generate Script (Claude)
        ↓
   Concurrent generation:
   ├── Avatar Video (HeyGen + cloned voice)
   ├── Product Images × 2 (Flux + LoRA likeness)
   └── Social Copy (Claude)
        ↓
   Campaign ready (~28-38 credits)
```

## Tech Stack

| Layer | Tech |
|-------|------|
| Backend | Python, FastAPI, SQLAlchemy, Alembic |
| Frontend | React, TypeScript, Vite, Tailwind CSS |
| Database | SQLite (dev) / PostgreSQL (prod) |
| AI | Claude Sonnet (scripts/copy), GPT-4o-mini (batch captions), Flux via Replicate (images), HeyGen (avatar videos) |
| Storage | AWS S3 |
| Queue | Redis + Celery (planned) |

## Setup

### Prerequisites

- Python 3.12+
- Node.js 20+
- Docker (for PostgreSQL + Redis in prod)

### Backend

```bash
cd backend
python -m venv venv
source venv/bin/activate
pip install -r requirements.txt
cp .env.example .env  # fill in your API keys
```

Run the dev server:

```bash
uvicorn app.main:app --reload
```

### Frontend

```bash
cd frontend
npm install
npm run dev
```

### Environment Variables

Create `backend/.env` with:

```
DATABASE_URL=sqlite:///./ugc_app.db
SECRET_KEY=your-secret-key
ANTHROPIC_API_KEY=sk-ant-...
OPENAI_API_KEY=sk-...
REPLICATE_API_TOKEN=r8_...
HEYGEN_API_KEY=...
AWS_ACCESS_KEY_ID=...
AWS_SECRET_ACCESS_KEY=...
S3_BUCKET_NAME=your-bucket
S3_REGION=us-east-1
```

### Database Migrations

```bash
cd backend
alembic upgrade head
```

## API Overview

| Endpoint | Description |
|----------|-------------|
| `POST /api/auth/register` | Create account |
| `POST /api/auth/login` | Login |
| `GET/POST /api/brands/` | Brand CRUD |
| `GET/POST /api/brands/{id}/products/` | Product CRUD |
| `GET/POST /api/creator-profile/` | Creator profile management |
| `POST /api/creator-profile/{id}/upload-video` | Upload avatar training video |
| `POST /api/creator-profile/{id}/upload-audio` | Upload voice training audio |
| `POST /api/creator-profile/{id}/upload-photos` | Upload LoRA training photos |
| `POST /api/creator-profile/{id}/train-avatar` | Start HeyGen avatar training |
| `POST /api/creator-profile/{id}/train-voice` | Start voice cloning |
| `POST /api/creator-profile/{id}/train-lora` | Start LoRA training |
| `POST /api/campaigns/generate` | Generate full campaign |
| `GET /api/campaigns/{id}` | Campaign detail with all content |
| `GET /api/campaigns/{id}/status` | Poll campaign status |
| `POST /api/content/generate` | Generate individual content |
| `GET /api/content/` | List all content |

## Credits System

| Content Type | Cost |
|-------------|------|
| Copy | 1 credit |
| Script | 2 credits |
| Image | 5 credits |
| Video | 20 credits |
| **Full Campaign** | **~33 credits** |
