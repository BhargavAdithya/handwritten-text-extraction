from app.utils import normalize_question_label, display_label


class TestNormalizeQuestionLabel:
    def test_simple_number(self):
        assert normalize_question_label("11") == ("11", "11", None)

    def test_subpart_with_parens(self):
        assert normalize_question_label("11(a)") == ("11a", "11", "a")

    def test_subpart_with_space_before_parens(self):
        assert normalize_question_label("11 (a)") == ("11a", "11", "a")

    def test_subpart_dot_notation(self):
        assert normalize_question_label("11. a") == ("11a", "11", "a")

    def test_subpart_trailing_dot(self):
        assert normalize_question_label("11(a).") == ("11a", "11", "a")

    def test_subpart_no_parens(self):
        assert normalize_question_label("11a") == ("11a", "11", "a")

    def test_uppercase_subpart_normalized_to_lowercase(self):
        _id, _num, subpart = normalize_question_label("11(A)")
        assert subpart == "a"

    def test_all_variants_produce_same_id(self):
        variants = ["11(a)", "11 (a)", "11. a", "11(a).", "11a"]
        ids = {normalize_question_label(v)[0] for v in variants}
        assert ids == {"11a"}


class TestDisplayLabel:
    def test_with_subpart(self):
        assert display_label("11", "a") == "11(a)"

    def test_without_subpart(self):
        assert display_label("5", None) == "5"