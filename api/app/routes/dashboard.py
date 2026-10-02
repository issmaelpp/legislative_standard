from datetime import date, timedelta
from typing import Optional

from fastapi import APIRouter, Depends, Query
from sqlmodel import Session, select, func, text
from sqlalchemy import case

from app.db import get_session
from app.dependencies.auth import require_staff
from app.models.citizen_note import CitizenNote
from app.models.committee_report import CommitteeReport
from app.models.event import Event
from app.models.motion import Motion
from app.models.attendance import AttendanceRecord
from app.models.vote_event import VoteEvent
from app.models.generated_document import GeneratedDocument
from app.models.person import Person
from app.models.membership import Membership
from app.models.organization import Organization
from app.models.enums import (
    CitizenNoteStatus,
    EventClassification,
    EventStatus,
    AttendanceStatus,
    MotionClassification,
    MotionResult,
)

router = APIRouter(prefix="/dashboard", tags=["Dashboard"])


def _periodo_actual() -> tuple[date, date]:
    hoy = date.today()
    inicio = date(hoy.year, 4, 1)
    fin = date(hoy.year, 10, 30)
    if hoy < inicio:
        inicio = date(hoy.year - 1, 4, 1)
        fin = date(hoy.year - 1, 10, 30)
    elif hoy > fin:
        inicio = date(hoy.year + 1, 4, 1)
        fin = date(hoy.year + 1, 10, 30)
    return inicio, fin


@router.get("/stats")
def dashboard_stats(
    session: Session = Depends(get_session),
    _user=Depends(require_staff),
    organization_id: Optional[str] = Query(None),
):
    inicio, fin = _periodo_actual()
    inicio_str = inicio.isoformat()
    fin_str = fin.isoformat()

    # ── 1. Notas por estado ──
    notas_query = select(CitizenNote)
    if organization_id:
        notas_query = notas_query.where(CitizenNote.organization_id == organization_id)
    notas = session.exec(notas_query).all()

    notas_por_estado = {}
    for st in CitizenNoteStatus:
        count = sum(1 for n in notas if n.status == st)
        if count:
            notas_por_estado[st.value] = count
    notas_terminales = {
        CitizenNoteStatus.ARCHIVED,
        CitizenNoteStatus.COMPLETED,
        CitizenNoteStatus.REJECTED,
    }
    notas_pendientes = sum(
        1 for n in notas if n.status not in notas_terminales
    )
    notas_total = len(notas)

    # ── 2. Dictamenes ──
    reports_query = select(CommitteeReport)
    if organization_id:
        reports_query = reports_query.where(
            CommitteeReport.organization_id == organization_id
        )
    reports = session.exec(reports_query).all()

    hoy_str = date.today().isoformat()
    dictamenes_vencidos = 0
    dictamenes_por_vencer = 0
    dictamenes_pendientes = 0

    for r in reports:
        if r.date_submitted:
            continue
        if r.deadline_date:
            if r.deadline_date < hoy_str:
                dictamenes_vencidos += 1
            elif r.deadline_date <= (
                date.today() + timedelta(days=7)
            ).isoformat():
                dictamenes_por_vencer += 1
            else:
                dictamenes_pendientes += 1
        else:
            dictamenes_pendientes += 1

    # ── 3. Sesiones ──
    events_query = select(Event).where(
        Event.start_date >= inicio_str,
        Event.start_date <= fin_str,
    )
    if organization_id:
        events_query = events_query.where(
            Event.organization_id == organization_id
        )
    eventos = session.exec(events_query).all()

    sesiones_ordinarias = sum(
        1
        for e in eventos
        if e.classification == EventClassification.ORDINARY_SESSION
    )
    sesiones_extraordinarias = sum(
        1
        for e in eventos
        if e.classification == EventClassification.EXTRAORDINARY_SESSION
    )
    sesiones_preparatorias = sum(
        1
        for e in eventos
        if e.classification == EventClassification.PREPARATORY_SESSION
    )
    sesiones_especiales = sum(
        1
        for e in eventos
        if e.classification == EventClassification.SPECIAL_SESSION
    )
    sesiones_total = len(eventos)

    proxima_query = select(Event).where(
        Event.status == EventStatus.SCHEDULED,
        Event.start_date >= hoy_str,
    )
    if organization_id:
        proxima_query = proxima_query.where(
            Event.organization_id == organization_id
        )
    proxima_query = proxima_query.order_by(Event.start_date.asc()).limit(1)
    proxima = session.exec(proxima_query).first()
    proxima_sesion = {
        "nombre": proxima.name,
        "fecha": proxima.start_date,
    } if proxima else None

    # ── 4. Mociones ──
    motions_query = select(Motion)
    if organization_id:
        motions_query = motions_query.where(
            Motion.organization_id == organization_id
        )
    mociones = session.exec(motions_query).all()

    mociones_por_tipo = {}
    for mc in MotionClassification:
        count = sum(1 for m in mociones if m.classification == mc)
        if count:
            mociones_por_tipo[mc.value] = count

    mociones_aprobadas = sum(1 for m in mociones if m.result == MotionResult.PASS)
    mociones_en_tramite = sum(1 for m in mociones if m.result is None)

    # Mociones por comision (via committee_reports)
    cr_stmt = (
        select(
            Organization.name,
            func.count(func.distinct(CommitteeReport.motion_id)).label("cnt"),
        )
        .select_from(CommitteeReport)
        .join(Organization, CommitteeReport.organization_id == Organization.id)
        .group_by(Organization.name)
        .order_by(text("cnt DESC"))
    )
    if organization_id:
        cr_stmt = cr_stmt.where(
            Motion.organization_id == organization_id
        ).join(Motion, CommitteeReport.motion_id == Motion.id)
    cr_rows = session.exec(cr_stmt).all()
    mociones_por_comision = [
        {"comision": row[0], "total": row[1]} for row in cr_rows
    ]

    # ── 5. Asistencia ──
    att_query = select(AttendanceRecord)
    if organization_id:
        att_query = att_query.join(
            Event, AttendanceRecord.event_id == Event.id
        ).where(Event.organization_id == organization_id)
    asistencias = session.exec(att_query).all()

    concejales_data = {}
    for a in asistencias:
        pid = a.person_id
        if pid not in concejales_data:
            concejales_data[pid] = {"total": 0, "presentes": 0}
        concejales_data[pid]["total"] += 1
        if a.status == AttendanceStatus.PRESENT:
            concejales_data[pid]["presentes"] += 1

    promedio_asistencia = 0.0
    total_personas = len(concejales_data)
    if total_personas > 0:
        ratios = []
        for c in concejales_data.values():
            if c["total"] > 0:
                ratios.append(c["presentes"] / c["total"] * 100)
        if ratios:
            promedio_asistencia = round(sum(ratios) / len(ratios), 1)

    # Inasistencias notables
    from app.services.attendance_analysis import notable_absences

    notable_org = organization_id
    if not notable_org:
        leg = session.exec(
            select(Organization).where(
                Organization.classification == "legislature"
            ).limit(1)
        ).first()
        notable_org = leg.id if leg else None

    inasistencias_raw = []
    if notable_org:
        try:
            inasistencias_raw = notable_absences(session, notable_org)
        except Exception:
            inasistencias_raw = []

    inasistencias = [
        {
            "concejal": i.name,
            "consecutivas": i.max_consecutive,
            "alternadas": i.alternating_count,
            "notable": i.notable,
        }
        for i in inasistencias_raw
        if i.notable
    ]

    # ── 6. Votaciones ──
    ve_query = select(VoteEvent)
    votaciones = session.exec(ve_query).all()
    votaciones_total = len(votaciones)

    # ── 7. Documentos emitidos ──
    gd_query = select(GeneratedDocument)
    documentos = session.exec(gd_query).all()
    documentos_emitidos = len(documentos)

    return {
        "periodo": {
            "inicio": inicio_str,
            "fin": fin_str,
        },
        "notas": {
            "por_estado": notas_por_estado,
            "pendientes": notas_pendientes,
            "total": notas_total,
        },
        "dictamenes": {
            "vencidos": dictamenes_vencidos,
            "pendientes": dictamenes_pendientes,
            "por_vencer": dictamenes_por_vencer,
            "total": len(reports),
        },
        "sesiones": {
            "total": sesiones_total,
            "ordinarias": sesiones_ordinarias,
            "extraordinarias": sesiones_extraordinarias,
            "preparatorias": sesiones_preparatorias,
            "especiales": sesiones_especiales,
            "proxima": proxima_sesion,
        },
        "mociones": {
            "total": len(mociones),
            "por_tipo": mociones_por_tipo,
            "por_comision": mociones_por_comision,
            "aprobadas": mociones_aprobadas,
            "en_tramite": mociones_en_tramite,
        },
        "asistencia": {
            "promedio": promedio_asistencia,
            "inasistencias_notables": inasistencias,
        },
        "votaciones": {
            "total": votaciones_total,
        },
        "documentos": {
            "emitidos": documentos_emitidos,
        },
    }
