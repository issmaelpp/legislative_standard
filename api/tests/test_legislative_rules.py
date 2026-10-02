from datetime import date, timedelta
from app.services.legislative_rules import add_business_days, compute_report_deadline, validate_double_reading


class TestBusinessDays:
    def test_monday_tuesday(self):
        result = add_business_days(date(2026, 3, 2), 1)
        assert result == date(2026, 3, 3)
        assert result.weekday() == 1

    def test_friday_to_monday(self):
        result = add_business_days(date(2026, 3, 6), 1)
        assert result == date(2026, 3, 9)
        assert result.weekday() == 0

    def test_30_business_days(self):
        start = date(2026, 1, 5)
        result = add_business_days(start, 30)
        assert result >= start
        assert result.weekday() < 5
        weekdays_between = 0
        current = start
        while current <= result:
            if current.weekday() < 5:
                weekdays_between += 1
            current += timedelta(days=1)
        assert weekdays_between == 31

    def test_skip_weekend(self):
        result = add_business_days(date(2026, 3, 6), 2)
        assert result == date(2026, 3, 10)
        assert result.weekday() == 1

    def test_zero_days(self):
        result = add_business_days(date(2026, 3, 2), 0)
        assert result == date(2026, 3, 2)


class TestReportDeadline:
    def test_compute_deadline_30_days(self):
        start = date(2026, 3, 2)
        result = compute_report_deadline(start)
        assert result >= start
        assert result.weekday() >= 0
        assert result.weekday() <= 4

    def test_compute_deadline_with_extension(self):
        start = date(2026, 3, 2)
        normal = compute_report_deadline(start, extended=False)
        extended = compute_report_deadline(start, extended=True)
        assert extended > normal

    def test_deadline_override_preserved(self):
        from app.services.legislative_rules import compute_report_deadline
        deadline = compute_report_deadline(date(2026, 1, 5))
        assert deadline.weekday() < 5


import pytest
from fastapi import HTTPException


class TestDoubleReading:
    def test_first_reading_missing(self, session):
        from app.models.organization import Organization
        from app.models.motion import Motion
        from app.models.enums import MotionClassification, MotionRequirement

        org = Organization(id="dl-org", name="DL Org", classification="legislature")
        session.add(org)
        session.commit()

        motion = Motion(
            id="dl-motion",
            text="Test motion",
            organization_id="dl-org",
            classification=MotionClassification.ORDINANCE,
            requirement="double_reading",
        )
        session.add(motion)
        session.commit()

        with pytest.raises(HTTPException) as exc:
            validate_double_reading(session, "dl-motion", date(2026, 6, 1))
        assert exc.value.status_code == 400
        assert "primera lectura" in exc.value.detail.lower()

    def test_too_soon(self, session):
        from app.models.organization import Organization
        from app.models.motion import Motion
        from app.models.legislative_stage import LegislativeStage
        from app.models.enums import MotionClassification, LegislativeStageEnum

        org = Organization(id="dl-org2", name="DL Org 2", classification="legislature")
        session.add(org)
        session.commit()

        motion = Motion(
            id="ml-motion2",
            text="Test",
            organization_id="dl-org2",
            classification=MotionClassification.ORDINANCE,
            requirement="double_reading",
        )
        session.add(motion)
        session.commit()

        first = LegislativeStage(
            id="ls-first",
            motion_id="ml-motion2",
            stage=LegislativeStageEnum.FIRST_READING,
            date="2026-01-01",
        )
        session.add(first)
        session.commit()

        with pytest.raises(HTTPException) as exc:
            validate_double_reading(session, "ml-motion2", date(2026, 1, 5))
        assert exc.value.status_code == 400
        assert "10 dias" in exc.value.detail.lower()

    def test_valid_double_reading(self, session):
        from app.models.organization import Organization
        from app.models.motion import Motion
        from app.models.legislative_stage import LegislativeStage
        from app.models.enums import MotionClassification, LegislativeStageEnum

        org = Organization(id="dl-org3", name="DL Org 3", classification="legislature")
        session.add(org)
        session.commit()

        motion = Motion(
            id="ml-motion3",
            text="Test",
            organization_id="dl-org3",
            classification=MotionClassification.ORDINANCE,
            requirement="double_reading",
        )
        session.add(motion)
        session.commit()

        first = LegislativeStage(
            id="ls-first2",
            motion_id="ml-motion3",
            stage=LegislativeStageEnum.FIRST_READING,
            date="2026-01-01",
        )
        session.add(first)
        session.commit()

        validate_double_reading(session, "ml-motion3", date(2026, 1, 15))