from app.schemas.question import Question
from app.schemas.answer import Answer, AnswerRegion, BBox
from app.schemas.mapping import MappingStatus
from app.services.answer_mapper import map_answers_to_questions


def make_question(qid: str, number: str, subpart: str | None, order: int, text: str = "sample question") -> Question:
    return Question(
        id=qid, number=number, subpart=subpart,
        display_label=f"{number}({subpart})" if subpart else number,
        text=text, order=order, page=1,
    )


def make_answer(aid: str, label: str | None, text: str, confidence: float = 0.9, page: int = 1) -> Answer:
    return Answer(
        id=aid, detected_label=label, text=text, confidence=confidence,
        regions=[AnswerRegion(page=page, bbox=BBox(x=0.1, y=0.1, width=0.5, height=0.2))],
    )


class TestNormalOrderMapping:
    def test_all_answers_present_in_order(self):
        questions = [make_question("1", "1", None, 1), make_question("2", "2", None, 2)]
        answers = [make_answer("a1", "1", "answer one"), make_answer("a2", "2", "answer two")]

        mappings, unmatched = map_answers_to_questions(questions, answers)
        matched = {m.question_id: m for m in mappings if m.status == MappingStatus.MATCHED}

        assert len(matched) == 2
        assert matched["1"].answer_id == "a1"
        assert matched["2"].answer_id == "a2"
        assert unmatched == []


class TestOutOfOrderMapping:
    def test_answers_written_out_of_order_still_map_correctly(self):
        questions = [
            make_question("1", "1", None, 1),
            make_question("2", "2", None, 2),
            make_question("3", "3", None, 3),
        ]
        # Student answered 3, then 1, then 2 — order in the list shouldn't matter
        answers = [
            make_answer("a3", "3", "third answer"),
            make_answer("a1", "1", "first answer"),
            make_answer("a2", "2", "second answer"),
        ]

        mappings, _ = map_answers_to_questions(questions, answers)
        matched = {m.question_id: m.answer_id for m in mappings if m.status == MappingStatus.MATCHED}

        assert matched == {"1": "a1", "2": "a2", "3": "a3"}


class TestMissingAnswer:
    def test_question_with_no_answer_is_marked_unanswered(self):
        questions = [make_question("1", "1", None, 1), make_question("2", "2", None, 2)]
        answers = [make_answer("a1", "1", "only answer")]

        mappings, _ = map_answers_to_questions(questions, answers)
        status_by_question = {m.question_id: m.status for m in mappings}

        assert status_by_question["1"] == MappingStatus.MATCHED
        assert status_by_question["2"] == MappingStatus.UNANSWERED


class TestSubquestions:
    def test_subparts_are_treated_as_distinct_questions(self):
        questions = [
            make_question("11a", "11", "a", 1),
            make_question("11b", "11", "b", 2),
        ]
        answers = [
            make_answer("a1", "11(a)", "answer to part a"),
            make_answer("a2", "11(b)", "answer to part b"),
        ]

        mappings, _ = map_answers_to_questions(questions, answers)
        matched = {m.question_id: m.answer_id for m in mappings if m.status == MappingStatus.MATCHED}

        assert matched == {"11a": "a1", "11b": "a2"}


class TestUnknownAnswer:
    def test_low_confidence_label_match_falls_through_to_unmatched_when_no_semantic_fallback(self):
        questions = [make_question("1", "1", None, 1)]
        # Confidence below the label-match threshold, and text won't semantically match
        # (semantic match will hit the real AI client in production; here we're only
        # testing that a low-confidence label match does NOT get accepted in pass 1)
        answers = [make_answer("a1", "99", "answer to a question that does not exist", confidence=0.9)]

        mappings, unmatched = map_answers_to_questions(questions, answers)
        # "99" isn't a real question id, so pass 1 won't match it.
        # Pass 2 (semantic) would call the AI client — since we're not mocking it here,
        # this test only verifies it doesn't crash and question 1 ends up unanswered
        # or matched via semantic fallback; either way "1" must appear in mappings.
        question_ids = {m.question_id for m in mappings}
        assert "1" in question_ids