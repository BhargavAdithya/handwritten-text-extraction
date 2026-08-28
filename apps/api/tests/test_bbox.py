from app.schemas.answer import BBox, AnswerRegion
from app.services.answer_extractor import _bbox_1000_to_fraction


class TestBBoxConversion:
    def test_full_page_box_converts_to_full_fraction(self):
        bbox = _bbox_1000_to_fraction([0, 0, 1000, 1000])
        assert bbox.x == 0.0
        assert bbox.y == 0.0
        assert bbox.width == 1.0
        assert bbox.height == 1.0

    def test_partial_box_converts_correctly(self):
        # Gemini format: [y_min, x_min, y_max, x_max]
        bbox = _bbox_1000_to_fraction([400, 120, 650, 820])
        assert bbox.y == 0.4
        assert bbox.x == 0.12
        assert round(bbox.height, 3) == 0.25
        assert round(bbox.width, 3) == 0.7

    def test_negative_or_zero_area_clamped_to_nonnegative(self):
        # Malformed box where max < min shouldn't produce negative width/height
        bbox = _bbox_1000_to_fraction([500, 500, 400, 400])
        assert bbox.width >= 0
        assert bbox.height >= 0


class TestBBoxSchema:
    def test_bbox_rejects_out_of_range_values(self):
        import pytest
        from pydantic import ValidationError

        with pytest.raises(ValidationError):
            BBox(x=1.5, y=0.1, width=0.2, height=0.2)

    def test_answer_region_holds_page_and_bbox(self):
        region = AnswerRegion(page=2, bbox=BBox(x=0.1, y=0.1, width=0.5, height=0.3))
        assert region.page == 2
        assert region.bbox.width == 0.5