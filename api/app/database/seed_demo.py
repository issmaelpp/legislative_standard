"""Carga pública local; los ejemplos se reservan para fixtures de tests.

Ejecutar desde api/: python -m app.database.seed_demo
El comando no incluye ejemplos, no descarga datos ni modifica registros existentes.
"""
from collections import Counter
from datetime import datetime, timedelta, timezone
import json

from sqlmodel import Session, select

from app.data_paths import SOURCES_DIR
from app.config import settings
from app.db import engine, init_db
from app.database.import_concejales import import_concejales, load_catalog
from app.models import (
    Area, Organization, Event, Motion, VoteEvent,
    Vote, Count, AgendaItem, AttendanceRecord, Minutes, CommitteeReport,
    LegislativeStage, CitizenNote, CitizenNoteStatusHistory, DocumentTemplate,
    OfficialCommunication, Speech,
)

DATA_PATH = SOURCES_DIR / "concejo_2026.json"
DEMO = "[DEMO] "
DISCLAIMER = "Ejemplo simulado para demostración; no constituye un registro oficial."
COUNCIL = "demo-org-concejo"
COMMITTEE = "demo-org-com-leg"


def _source(url, note, checked_at):
    return {"url": url, "note": note, "accessed_at": checked_at}


def seed_demo(session: Session, *, include_examples: bool = True) -> dict[str, int]:
    """Inserta registros faltantes; include_examples=True conserva el fixture de tests."""
    data = json.loads(DATA_PATH.read_text(encoding="utf-8"))
    created = Counter()

    def add(model, record_id, **fields):
        if session.get(model, record_id) is not None:
            return
        # Los modelos table=True no validan al construir; validar antes de persistir.
        session.add(model.model_validate({"id": record_id, **fields}))
        session.flush()
        created[model.__tablename__] += 1

    def source(url, note):
        return [_source(url, note, data["checked_at"])]

    simulated = source(data["base_url"], DISCLAIMER + " El sitio aporta contexto institucional.")
    add(Area, "demo-area-libres", name="Paso de los Libres", classification="municipality",
        sources=source(data["base_url"], "Municipio mencionado por el sitio institucional."))
    add(Organization, COUNCIL, name="Concejo Deliberante de Paso de los Libres",
        classification="legislature", area_id="demo-area-libres", slug="demo-concejo-libres",
        quorum_threshold=7 if include_examples else None,
        description="Concejo integrado por los 13 ediles publicados en el sitio. " + (
        DEMO + "El umbral de quórum se utiliza como parámetro operativo de demostración." if include_examples else ""),
        links=[{"url": data["base_url"], "note": "Sitio oficial"}],
        contact_details=[{"type": "address", "value": "Madariaga 737, Paso de los Libres", "label": "Sede"}],
        sources=source(data["base_url"] + "blog", "Institución y sede publicadas."))
    add(Organization, "demo-org-dem", name="Departamento Ejecutivo Municipal de Paso de los Libres",
        classification="executive", slug="demo-dem-libres", sources=simulated if include_examples else [])
    import_concejales(session, update_existing=False, created=created)
    person_ids = ["demo-person-" + person["key"] for person in load_catalog()["people"]]

    event_ids = {}
    for item in data["sessions"]:
        event_id = "demo-session-" + item["date"]
        event_ids[item["date"]] = event_id
        add(Event, event_id, name=item["name"], classification="ordinary_session",
            organization_id=COUNCIL, start_date=item["date"], status="finished",
            slug=event_id, location="Recinto Presidente Arturo Frondizi",
            members_present_at_opening=13 if include_examples else None, quorum_achieved=True if include_examples else None,
            description=item["summary"] + (" " + DEMO +
            "Asistencia, quórum, orden del día y acta simulados. La fecha y el tema provienen de la noticia." if include_examples else ""),
            links=[{"url": item["url"], "note": "Noticia oficial"}],
            sources=source(item["data_url"], "Fecha, título y temas publicados; sin acta ni padrón de asistencia."))
        if not include_examples:
            continue
        add(AgendaItem, event_id + "-agenda-0", event_id=event_id, order=0,
            classification="communication", note=DEMO + "Lectura y consideración del acta anterior.")
        for person_id in person_ids:
            add(AttendanceRecord, event_id + "-" + person_id, event_id=event_id,
                person_id=person_id, status="present", justification=DEMO + DISCLAIMER)
        add(Minutes, event_id + "-minutes", event_id=event_id, approval_status="pending",
            text=DEMO + "ACTA DE EJEMPLO. " + DISCLAIMER + "\n\n" +
            "1. APERTURA\n" + item["name"] + ". Fecha: " + item["date"] +
            "\n2. ASISTENCIA\nEscenario simulado con 13 integrantes presentes.\n" +
            "3. ACTA ANTERIOR\nConsideración de ejemplo.\n" +
            "4. ASUNTOS ENTRADOS\nEjemplos en el orden del día.\n" +
            "5. ORDEN DEL DÍA\n" + item["summary"] +
            "\n6. CLAUSURA\nCierre del ejemplo, sin firmas oficiales.")

    if not include_examples:
        return dict(created)

    agenda_order = Counter()
    official_catalog = session.exec(select(Motion).where(Motion.id.startswith("official-ordinance-2026-"))).first()
    for index, project in enumerate([] if official_catalog else data["projects"], 1):
        motion_id = "demo-motion-" + project["key"]
        event_id = event_ids[project["date"]]
        project_sources = [
            _source(data["base_url"] + "blog/data/" + d + ".json",
                    "Tema y tratamiento publicado. Código, tipificación operativa, texto y trámite son demo; "
                    "el estado refleja la última noticia citada y puede haber cambiado.", data["checked_at"])
            for d in project["source_dates"]
        ]
        approved = project["status"] in {"passed", "vetoed"}
        readings = project.get("readings", [])
        add(Motion, motion_id, organization_id=COUNCIL, legislative_session_id=event_id,
            text=DEMO + project["title"] + ". Resumen temático; no es el texto de una norma.",
            identifier=f"DEMO-2026-{index:03d}", classification=project["classification"],
            date=project["date"], workflow_status=project["status"],
            result="pass" if approved else None,
            requirement="double_reading" if readings else "simple_majority",
            slug=motion_id, sources=project_sources)
        treatment_dates = readings or [project["date"]]
        for reading_index, treatment_date in enumerate(treatment_dates):
            treatment_event = event_ids[treatment_date]
            agenda_order[treatment_event] += 1
            agenda_id = motion_id + f"-agenda-{reading_index}"
            add(AgendaItem, agenda_id, event_id=treatment_event,
                order=agenda_order[treatment_event], motion_id=motion_id,
                classification="committee_report" if approved else "project",
                has_committee_report=approved, note=DEMO + "Ubicación y orden simulados.")
            if not approved and not readings:
                continue
            vote_id = motion_id + f"-vote-{reading_index}"
            # La noticia no publica votos nominales: todos los votos de esta demo son simulados.
            add(VoteEvent, vote_id, identifier=DEMO + f"VOT-{index:03d}-{reading_index + 1}",
                organization_id=COUNCIL, motion_id=motion_id,
                legislative_session_id=treatment_event, start_date=treatment_date,
                classification="nominal", result="pass", counts={"yes": 13, "no": 0, "absent": 0},
                sources=simulated)
            for person_id in person_ids:
                add(Vote, vote_id + "-" + person_id, vote_event_id=vote_id,
                    voter_id=person_id, option="yes", sources=simulated)
            for option, value in [("yes", 13), ("no", 0), ("absent", 0)]:
                add(Count, vote_id + "-" + option, vote_event_id=vote_id,
                    option=option, value=value, sources=simulated)
            stage = (project.get("stages") or ["first_reading", "second_reading"])[reading_index] if readings else "general"
            add(LegislativeStage, vote_id + "-stage", motion_id=motion_id,
                vote_event_id=vote_id, stage=stage, date=treatment_date, result="pass")
        add(CommitteeReport, motion_id + "-report", motion_id=motion_id,
            organization_id=COMMITTEE, classification="majority", recommendation="favorable",
            text=DEMO + "Dictamen de ejemplo sobre " + project["title"] + ". " + DISCLAIMER,
            date_submitted=project["date"] if approved or readings else None,
            deadline_date="2026-10-15" if not approved and not readings else None)

    # Una próxima sesión explícitamente ficticia permite explorar la agenda pendiente.
    upcoming = "demo-session-upcoming"
    add(Event, upcoming, name=DEMO + "Sesión de práctica", classification="ordinary_session",
        organization_id=COUNCIL, start_date="2026-10-14", status="scheduled",
        description=DEMO + DISCLAIMER, slug=upcoming, sources=simulated)

    note_specs = [
        ("received", "Revisión de luminarias", ["received"]),
        ("in_presidency", "Mejora de accesibilidad", ["received", "in_presidency"]),
        ("in_secretariat", "Actividad cultural barrial", ["received", "in_presidency", "in_secretariat"]),
        ("in_agenda", "Materiales deportivos", ["received", "in_presidency", "in_secretariat", "in_agenda"]),
        ("in_committee", "Recolección de residuos", ["received", "in_presidency", "in_secretariat", "in_agenda", "in_session", "in_committee"]),
        ("dispatched", "Señalización vial", ["received", "in_presidency", "in_secretariat", "in_agenda", "in_session", "in_committee", "dispatched"]),
        ("resolved", "Colaboración educativa", ["received", "in_presidency", "in_secretariat", "in_agenda", "in_session", "in_committee", "dispatched", "in_voting", "resolved"]),
        ("derived_to_dem", "Reparación de veredas", ["received", "in_presidency", "in_secretariat", "in_agenda", "in_session", "in_committee", "dispatched", "in_voting", "resolved", "derived_to_dem"]),
        ("completed", "Acondicionamiento de un espacio comunitario", ["received", "in_presidency", "in_secretariat", "in_agenda", "in_session", "in_committee", "dispatched", "in_voting", "resolved", "derived_to_dem", "completed"]),
        ("rejected", "Solicitud de uso de espacio público", ["received", "in_presidency", "in_secretariat", "in_agenda", "in_session", "in_voting", "rejected"]),
        ("archived", "Consulta ya resuelta", ["received", "in_presidency", "archived"]),
    ]
    for index, (status, subject, history) in enumerate(note_specs, 1):
        note_id = f"demo-note-{index:02d}"
        start = datetime(2026, 9, 1, 9, tzinfo=timezone.utc)
        resolved = status in {"resolved", "derived_to_dem", "completed"}
        derived = status in {"derived_to_dem", "completed"}
        if status == "in_agenda":
            add(AgendaItem, note_id + "-agenda", event_id=upcoming, order=1,
                classification="petition", note=DEMO + subject)
        add(CitizenNote, note_id, tracking_number=f"DEMO-2026-{index:04d}",
            organization_id=COUNCIL, citizen_name=f"Vecino/a de ejemplo {index:02d}",
            text=DEMO + subject + ". Solicitud ficticia para recorrer el trámite ciudadano.",
            status=status, received_at=start.isoformat(), is_urgent=index == 1,
            event_id=upcoming if status == "in_agenda" else None,
            agenda_item_id=note_id + "-agenda" if status == "in_agenda" else None,
            committee_organization_id=COMMITTEE if "in_committee" in history else None,
            resolution_text=DEMO + "Se aprueba la solicitud de ejemplo." if resolved else None,
            resolution_date="2026-09-09" if resolved else None,
            derived_to_dem=derived, derived_date="2026-09-10" if derived else None,
            derived_area="Área de práctica" if derived else None, internal_notes=DISCLAIMER)
        for step, state in enumerate(history):
            add(CitizenNoteStatusHistory, note_id + f"-history-{step}", note_id=note_id,
                status=state, changed_at=start + timedelta(days=step), comment=DEMO + "Transición de ejemplo.")
    for index, status in enumerate(["draft", "sent", "received"], 1):
        add(OfficialCommunication, f"demo-communication-{index}",
            identifier=f"DEMO-COM-2026-{index:03d}", citizen_note_id="demo-note-09",
            comm_type="other", status=status,
            content=DEMO + "Remisión de una solicitud ficticia al Ejecutivo. " + DISCLAIMER,
            recipient="Departamento Ejecutivo Municipal",
            issued_at="2026-09-10T09:00:00" if index >= 2 else None,
            sent_at="2026-09-10T10:00:00" if index >= 2 else None,
            received_at="2026-09-11T09:00:00" if index >= 3 else None,
            received_by_name="Agente de ejemplo" if index >= 3 else None, notes=DISCLAIMER)

    for key, name, template_type, content in [
        ("resolution", "Resolución para nota", "resolution", "Solicitante: {{citizen_name}}\nReferencia: {{tracking_number}}\n{{resolution_text}}"),
        ("ordinance", "Ordenanza de ejemplo", "ordinance", "Referencia: {{motion_identifier}}\n{{motion_text}}"),
        ("declaration", "Declaración de ejemplo", "declaration", "Proyecto: {{motion_identifier}}\n{{motion_text}}"),
        ("communication", "Remisión al DEM", "communication", "Nota: {{tracking_number}}\nÁrea: {{derived_area}}\n{{resolution_text}}"),
        ("agenda", "Orden del día de ejemplo", "agenda", "Referencia: {{tracking_number}}\n{{note_text}}"),
    ]:
        add(DocumentTemplate, "demo-template-" + key, name=DEMO + name,
            template_type=template_type, description=DISCLAIMER,
            content=DEMO + "DOCUMENTO DE PRÁCTICA — SIN VALIDEZ OFICIAL\n" + content)
    add(Speech, "demo-speech", event_id=event_ids["2026-09-23"],
        type="narrative", title=DEMO + "Relato de práctica", role="member",
        text=DEMO + "Se presenta un ejemplo de debate sobre proyectos educativos. " + DISCLAIMER,
        attribution_text="Texto sintético sin atribución a un concejal", sources=simulated)
    return dict(created)


def main():
    if settings.ENVIRONMENT != "development" or not settings.DATABASE_URL.startswith("sqlite:"):
        raise SystemExit("La demo requiere ENVIRONMENT=development y una base SQLite local.")
    init_db()
    with Session(engine) as session:
        try:
            counts = seed_demo(session, include_examples=False)
            session.commit()
        except Exception:
            session.rollback()
            raise
    print("Información pública cargada. Registros nuevos: " + json.dumps(counts, ensure_ascii=False, sort_keys=True))


if __name__ == "__main__":
    main()
