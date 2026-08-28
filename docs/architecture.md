# Architecture

## System Overview

The application is a monorepo with two deployable services and no shared database — all state for an in-progress or completed assessment lives in the backend's in-memory store for the lifetime of the process.

## Backend (`apps/api`)

Layered by responsibility:

- **`api/routes/`** — thin HTTP handlers only; no business logic
- **`services/`** — the actual extraction/mapping/assembly logic
- **`ai/`** — everything specific to talking to the AI provider (client, prompts, response parsing) is isolated here so it can be swapped without touching services
- **`processing/pipeline.py`** — orchestrates the full flow end-to-end, updating job status as it progresses
- **`storage/memory_store.py`** — single in-memory store for jobs, assessments, and page images
- **`schemas/`** — Pydantic models that double as the API's request/response contracts and the internal domain model (no separate ORM layer since there's no database)

## Frontend (`apps/web`)

Standard Next.js App Router structure:

- **`app/`** — three routes: upload (`/`), processing (`/processing`), assessment (`/assessment`)
- **`components/`** — organized by feature area (upload, processing, assessment, layout, ui)
- **`hooks/`** — encapsulate async state (`useUpload`, `useJobPolling`, `useAssessment`)
- **`lib/api.ts`** — the only file that knows the backend's URL/endpoints
- **`types/`** — TypeScript interfaces mirroring the backend's Pydantic schemas field-for-field

## Data Flow

1. Frontend `POST`s both files to `/api/v1/upload`, receives a `job_id` immediately (processing runs as a background task, not synchronously in the request)
2. Frontend polls `/api/v1/process/{job_id}` every 2 seconds until `stage` is `complete` or `failed`
3. On completion, frontend fetches `/api/v1/assessment/{assessment_id}` for the full result
4. Answer sheet pages are served as raw images via `/api/v1/assessment/{assessment_id}/pages/{page}`, rendered directly in an `<img>` tag with highlight overlays positioned on top

## Why No Database

Per the assignment's explicit constraint ("in-memory storage is sufficient"), introducing Postgres/Mongo/Redis would add deployment complexity (connection strings, migrations, hosting cost) without functional benefit for a single-session, single-assessment workflow. If persistence across restarts became a real requirement, `memory_store.py`'s interface is small enough to swap for a real database without touching any service or route code.