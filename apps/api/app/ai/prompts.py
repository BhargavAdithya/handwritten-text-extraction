QUESTION_EXTRACTION_PROMPT = """You are analyzing a scanned question paper page (page {page_number} of {total_pages}).

Extract EVERY question and labelled sub-question visible on this page, in the exact order they appear top to bottom.

Rules:
- If a question has labelled sub-parts like (a), (b), (c), treat EACH sub-part as a SEPARATE question entry.
  Example: "11 (a) Explain..." and "11 (b) Describe..." must become two separate entries, not one.
- Preserve the exact question number and sub-part label as printed.
- Include the full question text for each entry.
- If a question continues from a previous page or continues onto the next, still extract what is visible on this page.
- Do not answer the questions. Only extract them.

Return ONLY valid JSON matching this exact structure, nothing else:
{{
  "questions": [
    {{
      "raw_label": "11(a)",
      "text": "Explain the process of photosynthesis."
    }}
  ]
}}

If no questions are visible on this page, return {{"questions": []}}.
"""


ANSWER_EXTRACTION_PROMPT = """You are analyzing a scanned handwritten student answer sheet page (page {page_number} of {total_pages}).

The page image dimensions are treated as a 0-1000 x 0-1000 normalized grid for bounding boxes, where
(0,0) is the top-left corner and (1000,1000) is the bottom-right corner.

Identify every distinct handwritten answer block on this page. For each block:
1. Try to detect a question label the student wrote (e.g. "11(a)", "Q2", "5 b"). It may be missing, unclear, or absent.
2. Extract the handwritten text content as accurately as possible.
3. Provide a bounding box [y_min, x_min, y_max, x_max] in the 0-1000 normalized grid tightly around the handwritten content (excluding excess blank margin).
4. Note whether the block appears CUT OFF at the bottom of the page (suggesting the answer continues on the next page) or appears to START mid-answer at the top of the page with no label (suggesting continuation from the previous page).
5. Give a confidence score (0-1) for how clearly the question label was identified. If no label is visible, set detected_label to null and confidence to a low value reflecting uncertainty.

Return ONLY valid JSON matching this exact structure, nothing else:
{{
  "answer_blocks": [
    {{
      "detected_label": "11(a)",
      "text": "Photosynthesis is the process through which...",
      "bbox_1000": [400, 120, 650, 820],
      "continues_from_previous_page": false,
      "cut_off_at_bottom": false,
      "confidence": 0.95
    }}
  ]
}}

If no handwritten content is visible on this page, return {{"answer_blocks": []}}.
"""


SEMANTIC_MATCH_PROMPT = """A student's handwritten answer could not be matched to a question by its label.

Unanswered questions still available for matching:
{unanswered_questions}

The unmatched answer text is:
"{answer_text}"

Based on the CONTENT of the answer, determine which unanswered question (if any) it most likely answers.
Return ONLY valid JSON:
{{
  "best_match_question_id": "5b",
  "confidence": 0.62,
  "reasoning": "brief one-sentence reasoning"
}}

If none of the unanswered questions plausibly match this answer's content, return:
{{
  "best_match_question_id": null,
  "confidence": 0.0,
  "reasoning": "brief one-sentence reasoning"
}}
"""


GRADING_PROMPT = """You are grading a student's handwritten answer.

Question:
"{question_text}"

Student's answer (extracted from handwriting, may contain minor OCR errors):
"{answer_text}"

Evaluate the answer for correctness and completeness relative to the question.

Return ONLY valid JSON matching this exact structure:
{{
  "verdict": "correct",
  "marks_awarded": 1.0,
  "marks_total": 1.0,
  "feedback": "One short sentence of specific, constructive feedback."
}}

"verdict" must be one of: "correct", "partially_correct", "incorrect".
"marks_total" is always 1.0 (single-mark-per-question scale for simplicity).
"marks_awarded" must be between 0.0 and 1.0, reflecting partial credit where appropriate.
Keep "feedback" concise — one sentence, specific to what was right or missing.
"""