# Handwritten Text Extractor — AI Assessment Extraction & Answer Mapping

An AI-powered web application that lets a teacher upload a printed question paper and a student's handwritten answer sheet, then automatically extracts questions, extracts handwritten answers, maps each answer to its question, and highlights the exact region on the answer sheet where each answer appears.

## Overview

A teacher uploads two documents. The system extracts every question (including labelled sub-parts like `11(a)` and `11(b)` as separate entries), extracts the student's handwritten answers regardless of the order they were written in, maps answers to questions using label recognition with a semantic-matching fallback, and lets the teacher click any question to see the corresponding answer highlighted directly on the original scanned page.

## Features

- Drag-and-drop upload for question paper and answer sheet (PDF, PNG, JPG)
- Real backend processing stages (not a fake progress bar)
- Question extraction preserving exact printed order and sub-part numbering
- Handwritten answer extraction via multimodal AI vision
- Two-pass answer mapping: explicit label matching → semantic fallback
- Exact answer-region highlighting with normalized, resolution-independent bounding boxes
- Multi-page answer support (a single answer can span several pages)
- Explicit handling of unanswered questions and unmatched answers
- Confidence scoring surfaced in the UI
- Responsive layout — works on desktop and mobile

## Architecture

```
Teacher uploads files
        │
        ▼
FastAPI receives files → background task starts pipeline
        │
        ▼
PDF/image → page images (PyMuPDF)
        │
        ▼
Question paper pages → Gemini vision → structured questions JSON
        │
        ▼
Answer sheet pages → Gemini vision → structured answer blocks + bounding boxes
        │
        ▼
Multi-page stitching (continuation detection)
        │
        ▼
Answer Mapping:
  Pass 1: label-based match (question number recognition)
  Pass 2: semantic match via AI (for illegible/missing labels)
        │
        ▼
Assessment assembled (questions + answers + mappings + summary)
        │
        ▼
Stored in memory, served via REST API
        │
        ▼
Next.js frontend polls job status → renders assessment →
teacher clicks question → answer sheet page + highlight box rendered
```

## Tech Stack

**Frontend:** Next.js (App Router), TypeScript, React, Tailwind CSS, lucide-react
**Backend:** Python, FastAPI, PyMuPDF, Pillow, Pydantic
**AI:** Google Gemini 2.0 Flash (vision + structured JSON output)
**Storage:** In-memory (no database, per assignment constraints)
**Monorepo tooling:** pnpm workspaces, Turborepo

## AI Model

**Google Gemini 2.0 Flash**, chosen for:

- Native multimodal vision capable of reading handwriting directly from page images
- Built-in JSON mode for structured, schema-conformant output
- Native normalized bounding-box output for detected regions
- Generous free tier suitable for an assignment-scale deployment
- Single HTTP client — no separate OCR/CV stack needed

The AI provider is abstracted behind `app/ai/client.py`'s `AIClient` class, so switching providers later requires changing one file, not the whole codebase.

## Processing Pipeline

1. **Uploading** — files received and validated (type, size)
2. **Reading question paper** — each page converted to an image, sent to Gemini, questions extracted in printed order
3. **Reading answer sheet** — each page converted to an image, sent to Gemini, answer blocks extracted with bounding boxes and continuation flags
4. **Mapping answers** — label-based matching first, semantic AI fallback second, remaining questions marked unanswered
5. **Complete** — assessment assembled and stored; frontend redirected to the results view

Progress is polled by the frontend from `GET /api/v1/process/{job_id}` and reflects real backend stage transitions.

## Answer Mapping Approach

1. Question labels are normalized (`11(a)`, `11 (a)`, `11. a`, `11(a).` all become the id `11a`) so label matching is exact-string reliable despite handwriting/formatting variance.
2. Any answer block with a legible label matching a known question is matched directly with high confidence.
3. Remaining unlabeled or unmatched answer blocks are sent back to the AI along with the list of still-unanswered questions, asking it to pick the best semantic match with a confidence score.
4. Anything that still can't be confidently matched is kept — never discarded — as an `unmatched_answer` on the assessment, visible to the teacher.
5. Questions with no assigned answer after both passes are marked `unanswered`.

## Bounding Box / Highlighting Approach

Bounding boxes are stored as **normalized fractions (0–1)** of a page's width and height:

```json
{ "page": 2, "bbox": { "x": 0.12, "y": 0.40, "width": 0.70, "height": 0.25 } }
```

This is deliberate: the frontend renders the answer sheet page image at whatever size fits its container (which differs between desktop and mobile, and with zoom), and overlays a highlight `div` positioned with **CSS percentages** matching those same fractions. Because the container's rendered size always equals the image's displayed size, percentage-based positioning stays pixel-accurate at any zoom level or screen width without any coordinate recalculation.

Multi-page answers carry multiple `regions[]` entries (one per page they appear on); the viewer auto-jumps to the first relevant page and shows a "spans pages X, Y" indicator when more than one exists.

## Project Structure

```
handwritten-text-extractor/
├── apps/
│   ├── web/          — Next.js frontend
│   └── api/           — FastAPI backend
├── sample-data/       — sample question papers & answer sheets
├── docs/              — architecture & approach documentation
├── package.json, pnpm-workspace.yaml, turbo.json
```

## Local Setup

### Backend

```powershell
cd apps\api
python -m venv venv
.\venv\Scripts\Activate.ps1
pip install -r requirements.txt
copy .env.example .env
# edit .env and add your GEMINI_API_KEY
uvicorn app.main:app --reload --port 8000
```

### Frontend

```powershell
cd apps\web
pnpm install
copy .env.example .env.local
pnpm dev
```

## Environment Variables

**`apps/api/.env`**

```
GEMINI_API_KEY=your_gemini_api_key_here
ENVIRONMENT=development
CORS_ORIGINS=http://localhost:3000
MAX_UPLOAD_SIZE_MB=15
```

**`apps/web/.env.local`**

```
NEXT_PUBLIC_API_URL=http://localhost:8000
```

## Running the Application

1. Start the backend (`uvicorn`, port 8000)
2. Start the frontend (`pnpm dev`, port 3000)
3. Visit `http://localhost:3000`, upload a question paper and an answer sheet, and follow the flow

## Deployment

- Frontend deployed to Vercel (`apps/web` as the project root)
- Backend deployed to Render (`apps/api` as the service root)
- `NEXT_PUBLIC_API_URL` on Vercel set to the deployed Render backend URL
- `CORS_ORIGINS` on the backend set to the deployed Vercel frontend URL

## Assumptions

- A single student answer sheet is processed per assessment (per assignment scope)
- Question papers are assumed to be reasonably well-scanned/printed; handwriting quality on the answer sheet is expected to vary
- Multi-page answer continuation is detected heuristically (a page ending mid-answer near the bottom margin, followed by an unlabeled block at the top of the next page)

## Limitations

- Extremely poor handwriting or heavily overlapping text may reduce mapping confidence or extraction accuracy
- Severely rotated or skewed scans are not corrected before processing
- Multi-page continuation detection is heuristic-based and may occasionally misjudge borderline cases
- Semantic matching fallback depends on the AI's judgment and is inherently probabilistic, reflected via confidence scores rather than certainty

## Future Improvements

- Image preprocessing (deskew, contrast normalization) before sending to the AI
- Support for multiple student answer sheets per question paper in one session
- Persistent storage for reviewing past assessments
- Full grading and per-question AI feedback (currently stubbed, deprioritized per assignment guidance in favor of core extraction/mapping/highlighting)