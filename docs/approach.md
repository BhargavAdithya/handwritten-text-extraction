# Approach — Answer Mapping & Region Highlighting

## Question Normalization

Question labels are normalized before being used as lookup keys, so formatting differences never break a match:

| Raw input   | Normalized id |
|-------------|---------------|
| `11(a)`     | `11a`         |
| `11 (a)`    | `11a`         |
| `11. a`     | `11a`         |
| `11(a).`    | `11a`         |
| `11a`       | `11a`         |

The human-readable form (`11(a)`) is kept separately as `display_label` for the UI — the normalized id is purely an internal lookup key.

## Two-Pass Mapping

**Pass 1 — Label matching.** Every extracted answer block that has a legible detected label is normalized the same way and directly matched against a question with the same id. This is the high-confidence path and handles the vast majority of well-labelled handwritten answers.

**Pass 2 — Semantic fallback.** Any answer left unmatched after pass 1 (missing label, illegible label, or a label that doesn't correspond to any real question) is sent back to the AI along with the text of every still-unanswered question, asking it to judge the best content-based match with a confidence score. This handles cases where a student forgot to number an answer or wrote it illegibly.

Anything pass 2 still can't confidently place becomes an `unmatched_answer` — visible to the teacher, never silently dropped.

## Why Not Pure String/Positional Matching

Positional matching (assuming answer order matches question order) breaks the moment a student answers out of order, which the assignment explicitly requires supporting. Pure string matching alone breaks the moment handwriting is even slightly unclear. The two-pass approach with an AI semantic fallback is what allows both out-of-order answers and imperfect handwriting to still resolve correctly most of the time, with confidence scores making the AI's uncertainty visible rather than hidden.

## Multi-Page Answers

While extracting per page, each answer block includes two heuristic flags from the AI: whether it appears cut off at the bottom of its page, and whether it appears to be continuing from the previous page (no label, starts mid-thought at the top). Consecutive blocks meeting both conditions across a page boundary are merged into a single logical `Answer` with multiple `regions[]`, rather than being treated as two separate answers.

## Region Highlighting

All bounding boxes are stored as fractions (0–1) of the full page dimensions, converted from Gemini's native 0–1000 normalized grid at extraction time. The frontend never needs to know the actual pixel dimensions of the source scan — it renders the page image at whatever size fits the current screen, then positions the highlight overlay using CSS percentages equal to those same fractions. This keeps highlighting accurate across desktop, mobile, and any zoom level without recalculating coordinates.