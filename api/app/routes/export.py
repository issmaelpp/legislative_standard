import csv
import io
import json
from datetime import date
from typing import Optional

from fastapi import APIRouter, Depends, HTTPException, Query
from fastapi.responses import StreamingResponse, Response
from sqlmodel import Session, select
from app.db import get_session
from app.config import settings
from app.core.limiter import limiter
from app.models.motion import Motion
from app.models.event import Event
from app.models.vote_event import VoteEvent
from app.models.vote import Vote
from app.models.person import Person
from app.models.organization import Organization
from app.models.attendance import AttendanceRecord
from app.models.committee_report import CommitteeReport
from app.models.citizen_note import CitizenNote

router = APIRouter(prefix="/export", tags=["Data Export"])

VALID_COLLECTIONS = {
    "motions", "events", "vote-events", "people",
    "organizations", "attendance", "committee-reports", "notas",
}


def _rows_to_csv(fields: list[str], rows: list[dict]) -> str:
    buf = io.StringIO()
    writer = csv.DictWriter(buf, fieldnames=fields, extrasaction="ignore")
    writer.writeheader()
    for row in rows:
        writer.writerow(row)
    return buf.getvalue()


def _export_safe(obj):
    if obj is None:
        return ""
    if isinstance(obj, (date,)):
        return obj.isoformat()
    if hasattr(obj, "value"):
        return obj.value
    return str(obj)


def _motion_row(m: Motion) -> dict:
    return {
        "id": m.id,
        "identifier": m.identifier or "",
        "classification": _export_safe(m.classification),
        "date": m.date or "",
        "requirement": _export_safe(m.requirement),
        "result": _export_safe(m.result),
        "organization_id": m.organization_id,
        "creator_id": m.creator_id or "",
        "text": m.text or "",
    }


def _event_row(e: Event) -> dict:
    return {
        "id": e.id,
        "name": e.name,
        "classification": _export_safe(e.classification),
        "status": _export_safe(e.status),
        "start_date": e.start_date or "",
        "end_date": e.end_date or "",
        "quorum_achieved": "" if e.quorum_achieved is None else "true" if e.quorum_achieved else "false",
        "organization_id": e.organization_id or "",
    }


def _person_row(p: Person) -> dict:
    return {
        "id": p.id,
        "name": p.name,
        "gender": _export_safe(p.gender),
        "summary": p.summary or "",
        "email": p.email or "",
    }


def _org_row(o: Organization) -> dict:
    return {
        "id": o.id,
        "name": o.name,
        "classification": _export_safe(o.classification),
        "founding_date": o.founding_date or "",
        "parent_id": o.parent_id or "",
    }


def _attendance_row(a: AttendanceRecord) -> dict:
    return {
        "id": a.id,
        "event_id": a.event_id,
        "person_id": a.person_id,
        "status": _export_safe(a.status),
        "arrived_at": a.arrived_at or "",
        "left_at": a.left_at or "",
    }


def _committee_report_row(cr: CommitteeReport) -> dict:
    return {
        "id": cr.id,
        "organization_id": cr.organization_id,
        "motion_id": cr.motion_id,
        "classification": _export_safe(cr.classification),
        "recommendation": _export_safe(cr.recommendation),
        "date_submitted": cr.date_submitted or "",
        "deadline_date": cr.deadline_date or "",
    }


def _note_row(n: CitizenNote) -> dict:
    return {
        "tracking_number": n.tracking_number,
        "status": _export_safe(n.status),
        "received_at": n.received_at or "",
        "resolution_text": n.resolution_text or "",
        "resolution_date": n.resolution_date or "",
        "derived_to_dem": "true" if n.derived_to_dem else "false",
        "derived_date": n.derived_date or "",
        "derived_area": n.derived_area or "",
    }


@router.get("/{collection}")
@limiter.limit(settings.RATE_LIMIT_EXPORT)
def export_collection(
    collection: str,
    request: object = None,
    format: str = Query("csv", pattern="^(csv|json)$"),
    year: Optional[int] = None,
    session: Session = Depends(get_session),
):
    if collection not in VALID_COLLECTIONS:
        raise HTTPException(404, detail=f"Unknown collection '{collection}'. Valid: {', '.join(sorted(VALID_COLLECTIONS))}")

    if collection == "motions":
        stmt = select(Motion)
        if year:
            stmt = stmt.where(Motion.date.like(f"{year}%"))  # type: ignore[arg-type]
        items = session.exec(stmt).all()
        rows = [_motion_row(m) for m in items]
        fields = ["id", "identifier", "classification", "date", "requirement", "result", "organization_id", "creator_id", "text"]

    elif collection == "events":
        stmt = select(Event)
        if year:
            stmt = stmt.where(Event.start_date.like(f"{year}%"))  # type: ignore[arg-type]
        items = session.exec(stmt).all()
        rows = [_event_row(e) for e in items]
        fields = ["id", "name", "classification", "status", "start_date", "end_date", "quorum_achieved", "organization_id"]

    elif collection == "vote-events":
        stmt = select(VoteEvent)
        if year:
            stmt = stmt.where(VoteEvent.start_date.like(f"{year}%"))  # type: ignore[arg-type]
        ve_items = session.exec(stmt).all()
        rows = []
        for ve in ve_items:
            votes = session.exec(select(Vote).where(Vote.vote_event_id == ve.id)).all()
            for v in votes:
                voter_name = ""
                if v.voter_id:
                    person = session.get(Person, v.voter_id)
                    if person:
                        voter_name = person.name
                rows.append({
                    "vote_event_id": ve.id,
                    "vote_event_identifier": ve.identifier or ve.id,
                    "voter_id": v.voter_id or "",
                    "voter_name": voter_name,
                    "option": _export_safe(v.option),
                    "motion_id": ve.motion_id or "",
                    "result": _export_safe(ve.result),
                })
        fields = ["vote_event_id", "vote_event_identifier", "voter_id", "voter_name", "option", "motion_id", "result"]

    elif collection == "people":
        stmt = select(Person)
        items = session.exec(stmt).all()
        rows = [_person_row(p) for p in items]
        fields = ["id", "name", "gender", "summary", "email"]

    elif collection == "organizations":
        stmt = select(Organization)
        items = session.exec(stmt).all()
        rows = [_org_row(o) for o in items]
        fields = ["id", "name", "classification", "founding_date", "parent_id"]

    elif collection == "attendance":
        stmt = select(AttendanceRecord)
        items = session.exec(stmt).all()
        rows = [_attendance_row(a) for a in items]
        fields = ["id", "event_id", "person_id", "status", "arrived_at", "left_at"]

    elif collection == "committee-reports":
        stmt = select(CommitteeReport)
        items = session.exec(stmt).all()
        rows = [_committee_report_row(cr) for cr in items]
        fields = ["id", "organization_id", "motion_id", "classification", "recommendation", "date_submitted", "deadline_date"]

    elif collection == "notas":
        stmt = select(CitizenNote)
        items = session.exec(stmt).all()
        rows = [_note_row(n) for n in items]
        fields = ["tracking_number", "status", "received_at", "resolution_text", "resolution_date", "derived_to_dem", "derived_date", "derived_area"]
    else:
        rows, fields = [], []

    if format == "csv":
        csv_content = _rows_to_csv(fields, rows)
        return StreamingResponse(
            io.StringIO(csv_content),
            media_type="text/csv",
            headers={"Content-Disposition": f'attachment; filename="{collection}.csv"'},
        )
    else:
        return Response(
            content=json.dumps(rows, ensure_ascii=False, indent=2),
            media_type="application/json",
            headers={"Content-Disposition": f'attachment; filename="{collection}.json"'},
        )
