<a name="top"></a>
# 🎯 Approach — Answer Mapping & Region Highlighting

[← Back to README](../README.md)

## Question Normalization

All formatting variants of a question label resolve to a single lookup id:

| Raw input | Normalized id |
|---|---|
| `11(a)` | `11a` |
| `11 (a)` | `11a` |
| `11. a` | `11a` |
| `11(a).` | `11a` |
| `11a` | `11a` |

`display_label` (e.g. `11(a)`) is kept separately for the UI — the normalized id is purely an internal key.

## Two-Pass Mapping

```mermaid
flowchart TD
    A[Answer Block Extracted] --> B{Has legible label?}
    B -->|Yes| C[Normalize label]
    C --> D{Matches a question id?}
    D -->|Yes| E[✅ Matched — Label Match<br/>high confidence]
    D -->|No| F
    B -->|No| F[Send to AI:<br/>answer text + unanswered questions]
    F --> G{Confident semantic match?}
    G -->|Yes| H[✅ Matched — Semantic Match<br/>AI confidence score]
    G -->|No| I[⚠️ Unmatched Answer<br/>surfaced, never discarded]
    E --> J[Remaining questions<br/>with no match]
    H --> J
    J --> K[❌ Marked Unanswered]
```

**Why not positional or pure string matching?** Positional matching breaks the moment a student answers out of order — a core requirement. Pure string matching breaks on imperfect handwriting. The two-pass approach with an AI semantic fallback handles both, with confidence scores keeping AI uncertainty visible rather than hidden.

## Multi-Page Answers

Each extracted answer block carries two heuristic flags: **cut off at bottom** and **continues from previous page**. Consecutive blocks meeting both conditions across a page boundary are merged into one logical `Answer` with multiple `regions[]`, instead of being treated as separate answers.

## Region Highlighting

Bounding boxes are stored as **normalized fractions (0–1)** of page width/height:

```json
{ "page": 2, "bbox": { "x": 0.12, "y": 0.40, "width": 0.70, "height": 0.25 } }
```

```mermaid
flowchart LR
    A[Gemini returns bbox<br/>0-1000 grid] --> B[Convert to 0-1 fractions]
    B --> C[Store on Answer.regions]
    C --> D[Frontend renders page image<br/>at any size]
    D --> E[Overlay positioned with<br/>CSS % = same fractions]
    E --> F[Accurate highlight<br/>at any zoom/screen size]
```

Because the container's rendered size always equals the image's displayed size, percentage-based positioning stays pixel-accurate regardless of device or zoom — no coordinate recalculation needed.

## Grading (Minimal)

For each matched answer, the AI returns a verdict (`correct` / `partially_correct` / `incorrect`), marks awarded out of 1, and one line of feedback. Unanswered/unmatched mappings are left ungraded with 0 marks. Scores roll up into the assessment summary as `total_marks_awarded / total_marks_possible`.

---

<div align="right">

[⬆️ Back to Top](#top)

</div>