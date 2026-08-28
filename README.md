<a name="top"></a>
<div align="center">

# 📝 Handwritten Text Extractor

**AI Assessment Extraction & Answer Mapping**

Upload a question paper and a handwritten answer sheet — get questions extracted, answers mapped, and exact answer regions highlighted, automatically.

[![Live Demo](https://img.shields.io/badge/Live%20Demo-Vercel-black?logo=vercel)](https://handwritten-text-extraction-web.vercel.app/)
[![Frontend](https://img.shields.io/badge/Frontend-Next.js-000000?logo=next.js)](apps/web)
[![Backend](https://img.shields.io/badge/Backend-FastAPI-009688?logo=fastapi)](apps/api)
[![AI](https://img.shields.io/badge/AI-Gemini%203.6%20Flash-4285F4?logo=googlegemini&logoColor=white)](#ai-model)
[![License](https://img.shields.io/badge/License-MIT-informational)](#)

**🔗 [Live Demo](https://handwritten-text-extraction-web.vercel.app/)**

</div>

---

## Overview

A teacher uploads a question paper and a student's handwritten answer sheet. The system extracts every question (including labelled sub-parts like `11(a)` / `11(b)` as separate entries), extracts handwritten answers regardless of the order they were written in, maps each answer to its question, and lets the teacher click any question to see the exact region highlighted on the original scanned page.

## Features

| Capability | Description |
|---|---|
| 📤 Upload | Drag-and-drop for question paper & answer sheet — PDF, PNG, JPG |
| 🔄 Real-time progress | Backend-driven processing stages, not a fake progress bar |
| 🔢 Question extraction | Preserves printed order; sub-parts treated as distinct questions |
| ✍️ Handwriting extraction | Multimodal AI vision reads handwritten answers |
| 🔗 Answer mapping | Label matching → semantic AI fallback, with confidence scores |
| 🎯 Region highlighting | Exact, resolution-independent bounding-box overlay |
| 📄 Multi-page answers | Answers spanning multiple pages are merged into one |
| ⚠️ Edge cases | Unanswered questions and unmatched answers are never hidden |
| 🧮 Grading | Simple correct / partially-correct / incorrect scoring + feedback |
| 📱 Responsive | Works on desktop and mobile |

## Architecture

```mermaid
flowchart TD
    A[Teacher uploads<br/>Question Paper + Answer Sheet] --> B[FastAPI /upload<br/>background job starts]
    B --> C[PDF/Image → Page Images<br/>PyMuPDF]
    C --> D[Question Paper Pages<br/>→ Gemini Vision]
    C --> E[Answer Sheet Pages<br/>→ Gemini Vision]
    D --> F[Structured Questions<br/>ordered, sub-parts split]
    E --> G[Answer Blocks<br/>+ bounding boxes]
    G --> H[Multi-page Stitching<br/>continuation detection]
    F --> I[Answer Mapping]
    H --> I
    I --> I1[Pass 1: Label Match]
    I --> I2[Pass 2: Semantic AI Match]
    I1 --> J[Grading<br/>optional]
    I2 --> J
    J --> K[Assessment Assembled<br/>in-memory store]
    K --> L[Next.js Frontend]
    L --> M[Teacher clicks a question]
    M --> N[Exact region highlighted<br/>on answer sheet]
```

## Tech Stack

- **Frontend:** Next.js (App Router), TypeScript, React, Tailwind CSS, lucide-react
- **Backend:** Python, FastAPI, PyMuPDF, Pillow, Pydantic
- **AI Model:** Google Gemini 3.6 Flash — vision, structured JSON, native bounding boxes
- **Storage:** In-memory (no database, per assignment scope)
- **Tooling:** pnpm workspaces, Turborepo

<a name="ai-model"></a>
## AI Model

**Google Gemini 3.6 Flash** — chosen for native multimodal vision (reads handwriting directly), built-in structured JSON output, native normalized bounding boxes, and a generous free tier. Kept behind an `AIClient` abstraction (`apps/api/app/ai/client.py`) so the provider can be swapped without touching business logic.

## Processing Pipeline

```mermaid
sequenceDiagram
    participant U as Teacher
    participant F as Frontend
    participant B as Backend
    participant AI as Gemini

    U->>F: Upload files
    F->>B: POST /api/v1/upload
    B-->>F: job_id
    loop poll every 2s
        F->>B: GET /api/v1/process/{job_id}
    end
    B->>AI: Extract questions
    B->>AI: Extract handwritten answers + bboxes
    B->>B: Map answers → questions
    B->>AI: Grade matched answers
    B-->>F: stage = complete, assessment_id
    F->>B: GET /api/v1/assessment/{id}
    B-->>F: Full assessment JSON
    U->>F: Click a question
    F->>F: Highlight region on answer sheet
```

## Answer Mapping & Highlighting — Quick Reference

- **Normalization:** `11(a)`, `11 (a)`, `11. a`, `11(a).` → all resolve to id `11a`
- **Pass 1:** direct label match (high confidence)
- **Pass 2:** semantic AI match for illegible/missing labels
- **Never discarded:** unmatched answers surface in the UI; unanswered questions are marked explicitly
- **Bounding boxes:** stored as normalized `0–1` fractions of page width/height → rendered as CSS `%` overlays, accurate at any zoom/screen size

Full detail: [`docs/approach.md`](docs/approach.md) · System design: [`docs/architecture.md`](docs/architecture.md)

## Project Structure

handwritten-text-extractor/
├── apps/
│ ├── web/ — Next.js frontend
│ └── api/ — FastAPI backend
├── sample-data/ — sample question papers & answer sheets
├── docs/ — architecture & approach documentation
└── package.json, pnpm-workspace.yaml, turbo.json


## Local Setup

**Backend**
```bash
cd apps/api
python -m venv venv
venv\Scripts\activate        # Windows
pip install -r requirements.txt
copy .env.example .env       # add your GEMINI_API_KEY
uvicorn app.main:app --reload --port 8000
```

**Frontend**
```bash
cd apps/web
pnpm install
copy .env.example .env.local
pnpm dev
```

## Environment Variables

| File | Variable | Description |
|---|---|---|
| `apps/api/.env` | `GEMINI_API_KEY` | Your Gemini API key |
| `apps/api/.env` | `CORS_ORIGINS` | Allowed frontend origin(s) |
| `apps/api/.env` | `MAX_UPLOAD_SIZE_MB` | Upload size limit (default `15`) |
| `apps/web/.env.local` | `NEXT_PUBLIC_API_URL` | Backend base URL |

## Deployment

| Service | Platform | 
|---|---|
| Frontend | [Vercel](https://vercel.com) — root: `apps/web` |
| Backend | [Render](https://render.com) — root: `apps/api` |

**🔗 Live app:** https://handwritten-text-extraction-web.vercel.app/

## Assumptions & Limitations

- Single student answer sheet per assessment
- Multi-page continuation detection is heuristic-based (bottom-of-page / top-of-page cues)
- Poor handwriting, heavy skew, or overlapping text can reduce confidence
- Semantic matching and grading are AI-judged and inherently probabilistic — reflected via confidence scores, not hidden

## Future Improvements

- Image preprocessing (deskew, contrast normalization)
- Multiple answer sheets per session
- Persistent storage for historical assessments
- Richer per-question AI feedback

---

<div align="right">

[⬆️ Back to Top](#top)

</div>