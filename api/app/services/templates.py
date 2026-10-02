import re
from datetime import date
from typing import Optional

from sqlmodel import Session, select
from app.models.citizen_note import CitizenNote
from app.models.motion import Motion
from app.models.organization import Organization
from app.models.person import Person
from app.models.membership import Membership
from app.models.enums import (
    MotionClassification, MotionRequirement, MotionResult, CitizenNoteStatus,
    MembershipRole,
)

MOTION_CLASSIFICATION_LABELS = {
    MotionClassification.ORDINANCE: "Ordenanza",
    MotionClassification.RESOLUTION: "Resolución",
    MotionClassification.DECLARATION: "Declaración",
    MotionClassification.COMMUNICATION: "Comunicación",
    MotionClassification.PROCEDURAL: "Moción de Procedimiento",
}

MOTION_REQUIREMENT_LABELS = {
    MotionRequirement.SIMPLE_MAJORITY: "Mayoría Simple",
    MotionRequirement.ABSOLUTE_MAJORITY: "Mayoría Absoluta",
    MotionRequirement.TWO_THIRDS: "Dos Tercios",
    MotionRequirement.UNANIMITY: "Unanimidad",
    MotionRequirement.DOUBLE_READING: "Doble Lectura",
}

MOTION_RESULT_LABELS = {
    MotionResult.PASS: "Aprobado",
    MotionResult.FAIL: "Rechazado",
}

NOTE_STATUS_LABELS = {
    CitizenNoteStatus.RECEIVED: "Recibida",
    CitizenNoteStatus.IN_PRESIDENCY: "En Presidencia",
    CitizenNoteStatus.IN_SECRETARIAT: "En Secretaría",
    CitizenNoteStatus.IN_AGENDA: "En Orden del Día",
    CitizenNoteStatus.IN_SESSION: "En Sesión",
    CitizenNoteStatus.IN_COMMITTEE: "En Comisión",
    CitizenNoteStatus.DISPATCHED: "Despachada",
    CitizenNoteStatus.IN_VOTING: "En Votación",
    CitizenNoteStatus.RESOLVED: "Resuelta",
    CitizenNoteStatus.REJECTED: "Rechazada",
    CitizenNoteStatus.ARCHIVED: "Archivada",
    CitizenNoteStatus.DERIVED_TO_DEM: "Derivada al DEM",
    CitizenNoteStatus.COMPLETED: "Completada",
}


def _label(enum_val, map_dict: dict) -> str:
    if enum_val is None:
        return ""
    return map_dict.get(enum_val, enum_val.value if hasattr(enum_val, "value") else str(enum_val))


def build_note_context(session: Session, note: CitizenNote) -> dict:
    org_name = ""
    if note.organization_id:
        org = session.get(Organization, note.organization_id)
        if org:
            org_name = org.name

    return {
        "citizen_name": note.citizen_name or "",
        "tracking_number": note.tracking_number or "",
        "note_text": note.text or "",
        "resolution_text": note.resolution_text or "",
        "resolution_date": note.resolution_date or "",
        "derived_area": note.derived_area or "",
        "derived_date": note.derived_date or "",
        "received_at": note.received_at or "",
        "status_label": _label(note.status, NOTE_STATUS_LABELS),
        "organization_name": org_name,
    }


def build_motion_context(session: Session, motion: Motion) -> dict:
    org_name = ""
    if motion.organization_id:
        org = session.get(Organization, motion.organization_id)
        if org:
            org_name = org.name

    author_name = ""
    if motion.creator_id:
        person = session.get(Person, motion.creator_id)
        if person:
            author_name = person.name

    session_name = ""
    session_date_val = ""
    if motion.legislative_session_id:
        from app.models.event import Event
        evt = session.get(Event, motion.legislative_session_id)
        if evt:
            session_name = evt.name or ""
            session_date_val = evt.start_date or ""

    return {
        "motion_identifier": motion.identifier or "",
        "motion_type_label": _label(motion.classification, MOTION_CLASSIFICATION_LABELS),
        "motion_text": motion.text or "",
        "motion_date": motion.date or "",
        "author_name": author_name,
        "motion_result_label": _label(motion.result, MOTION_RESULT_LABELS),
        "session_name": session_name,
        "session_date": session_date_val,
        "requirement_label": _label(motion.requirement, MOTION_REQUIREMENT_LABELS),
        "organization_name": org_name,
    }


def build_institutional_context(session: Session, organization_id: Optional[str] = None) -> dict:
    today = date.today()
    council_name = "Concejo Deliberante"
    president_name = ""
    secretary_name = ""

    if organization_id:
        org = session.get(Organization, organization_id)
        if org:
            council_name = org.name

        memberships = session.exec(
            select(Membership).where(Membership.organization_id == organization_id)
        ).all()

        for m in memberships:
            if m.role == MembershipRole.PRESIDENT and not president_name:
                person = session.get(Person, m.person_id)
                if person:
                    president_name = person.name
            elif m.role == MembershipRole.SECRETARY and not secretary_name:
                person = session.get(Person, m.person_id)
                if person:
                    secretary_name = person.name

    return {
        "council_name": council_name,
        "president_name": president_name,
        "secretary_name": secretary_name,
        "today": today.strftime("%d/%m/%Y"),
        "year": str(today.year),
    }


PLACEHOLDER_RE = re.compile(r"\{\{(\w+)\}\}")


def render_template(content: str, context: dict) -> tuple:
    resolved_keys = set()

    def replacer(match):
        key = match.group(1)
        if key in context:
            resolved_keys.add(key)
            return str(context[key])
        return match.group(0)

    rendered = PLACEHOLDER_RE.sub(replacer, content)
    all_keys = set(PLACEHOLDER_RE.findall(content))
    unresolved = sorted(all_keys - resolved_keys)

    return rendered, unresolved
