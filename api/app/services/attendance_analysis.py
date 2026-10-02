from sqlmodel import Session, select, func
from pydantic import BaseModel

from app.models.attendance import AttendanceRecord
from app.models.event import Event
from app.models.membership import Membership
from app.models.organization import Organization
from app.models.enums import AttendanceStatus, EventStatus
from app.models.person import Person


def update_quorum(session: Session, event_id: str):
    """Recalcula quorum de un evento tras cambios de asistencia."""
    event = session.get(Event, event_id)
    if not event:
        return

    org = session.get(Organization, event.organization_id) if event.organization_id else None
    threshold = org.quorum_threshold if org else None

    if threshold is None:
        event.quorum_achieved = None
        event.members_present_at_opening = None
        session.add(event)
        session.commit()
        return

    records = session.exec(
        select(AttendanceRecord).where(
            AttendanceRecord.event_id == event_id
        )
    ).all()

    present_count = sum(1 for r in records if r.status == AttendanceStatus.PRESENT)
    event.quorum_achieved = present_count >= threshold
    event.members_present_at_opening = present_count

    session.add(event)
    session.commit()


class PersonAbsenceReport(BaseModel):
    person_id: str = ""
    name: str = ""
    max_consecutive: int = 0
    alternating_count: int = 0
    notable: bool = False
    detail: list[dict] = []


def notable_absences(session: Session, organization_id: str) -> list[PersonAbsenceReport]:
    """Art. 9: detecta inasistencia notable (3 consecutivas o 5 alternadas)."""

    memberships = session.exec(
        select(Membership).where(Membership.organization_id == organization_id)
    ).all()
    person_ids = list(set(m.person_id for m in memberships))

    events = session.exec(
        select(Event).where(
            Event.status == EventStatus.FINISHED,
            Event.organization_id == organization_id
        ).order_by(Event.start_date.asc())
    ).all()

    if not events:
        return []

    event_ids = [e.id for e in events]
    unjustified = {AttendanceStatus.ABSENT_WITHOUT_NOTICE, AttendanceStatus.ABSENT_WITHOUT_PERMISSION}

    result = []
    for pid in person_ids:
        person = session.get(Person, pid)
        person_name = person.name if person else pid

        records = session.exec(
            select(AttendanceRecord).where(
                AttendanceRecord.person_id == pid,
                AttendanceRecord.event_id.in_(event_ids)
            ).order_by(None)
        ).all()

        record_map = {r.event_id: r for r in records}
        detail: list[dict[str, str | None]] = []
        max_consecutive = 0
        current_streak = 0
        altern_count = 0

        for event in events:
            rec = record_map.get(event.id)
            if not rec:
                continue
            is_unjustified = rec.status in unjustified
            detail.append({
                "event_id": event.id,
                "date": event.start_date,
                "status": rec.status.value if hasattr(rec.status, 'value') else str(rec.status),
            })
            if is_unjustified:
                altern_count += 1
                current_streak += 1
                if current_streak > max_consecutive:
                    max_consecutive = current_streak
            else:
                current_streak = 0

        notable = max_consecutive >= 3 or altern_count >= 5

        result.append(PersonAbsenceReport(
            person_id=pid,
            name=person_name,
            max_consecutive=max_consecutive,
            alternating_count=altern_count,
            notable=notable,
            detail=detail,
        ))

    return result