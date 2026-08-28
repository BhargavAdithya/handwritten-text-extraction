<a name="top"></a>
# 🏗️ Architecture

[← Back to README](../README.md)

## System Overview

A monorepo with two independently deployed services and **no database** — all state lives in the backend's in-memory store for the process lifetime, per assignment scope.

```mermaid
flowchart LR
    subgraph Frontend["apps/web — Next.js"]
        UP[Upload Page]
        PR[Processing Page]
        AS[Assessment Page]
    end

    subgraph Backend["apps/api — FastAPI"]
        R[Routes]
        S[Services]
        AI[AI Client]
        PIPE[Pipeline]
        MEM[(In-Memory Store)]
    end

    UP --> R
    PR --> R
    AS --> R
    R --> PIPE
    PIPE --> S
    S --> AI
    PIPE --> MEM
    R --> MEM
```

## Backend Layers (`apps/api`)

| Layer | Responsibility |
|---|---|
| `api/routes/` | Thin HTTP handlers — no business logic |
| `services/` | Extraction, mapping, grading, assembly logic |
| `ai/` | Provider-specific client, prompts, response parsing |
| `processing/pipeline.py` | Orchestrates the end-to-end flow, updates job status |
| `storage/memory_store.py` | Single in-memory store: jobs, assessments, page images |
| `schemas/` | Pydantic models — API contracts *and* internal domain model |

## Frontend Layers (`apps/web`)

| Layer | Responsibility |
|---|---|
| `app/` | Routes: upload (`/`), processing (`/processing`), assessment (`/assessment`) |
| `components/` | Grouped by feature: upload, processing, assessment, layout, ui |
| `hooks/` | Async state — `useUpload`, `useJobPolling`, `useAssessment` |
| `lib/api.ts` | Single source of truth for backend URL/endpoints |
| `types/` | TypeScript interfaces mirroring backend Pydantic schemas |

## Request Flow

```mermaid
sequenceDiagram
    participant F as Frontend
    participant B as Backend (background task)
    participant M as Memory Store

    F->>B: POST /api/v1/upload
    B-->>F: 202 job_id
    B->>M: create_job()
    Note over B: Runs pipeline asynchronously
    B->>M: update_job() per stage
    F->>B: GET /api/v1/process/{job_id} (poll)
    B->>M: get_job()
    B-->>F: stage + progress
    F->>B: GET /api/v1/assessment/{id}
    B->>M: get_assessment()
    B-->>F: Full assessment JSON
    F->>B: GET /api/v1/assessment/{id}/pages/{n}
    B->>M: get_page_image()
    B-->>F: PNG bytes
```

## Why No Database

The assignment explicitly allows in-memory storage. Adding Postgres/Mongo/Redis would add deployment overhead (connections, migrations, hosting) with no functional benefit for a single-session workflow. `memory_store.py`'s interface is small enough to swap for a real database later without touching services or routes.

---

<div align="right">

[⬆️ Back to Top](#top)

</div>