"""Importa el archivo público de 2026 y elimina las mociones de demostración."""
import hashlib
import json
import sqlite3
from datetime import datetime

from sqlmodel import Session, select

from app.data_paths import SOURCES_DIR, PUBLIC_DIR, BACKUPS_DIR
from app.config import settings
from app.db import engine
from app.models import (
    Organization, Motion, VoteEvent, Vote, Count, LegislativeStage, CommitteeReport,
    AgendaItem, CitizenNote, GeneratedDocument, OfficialCommunication,
)

DATA_PATH = SOURCES_DIR / "ordinances_2026.json"


def import_ordinances(session):
    data = json.loads(DATA_PATH.read_text(encoding="utf-8"))
    public = PUBLIC_DIR
    items = data["ordinances"]
    if not items or len({item["number"] for item in items}) != len(items):
        raise ValueError("El catálogo debe contener ordenanzas reales y sin duplicados.")
    # Valida todos los PDF antes de cualquier escritura o eliminación.
    for item in items:
        if item["year"] != 2026 or not item["date"].startswith("2026-"):
            raise ValueError("El catálogo debe contener exclusivamente documentos de 2026.")
        for document in item["documents"]:
            path = public / document["local_url"].lstrip("/")
            content = path.read_bytes()
            if not content.startswith(b"%PDF-") or hashlib.sha256(content).hexdigest() != document["sha256"]:
                raise ValueError("PDF ausente, inválido o distinto al documento verificado: " + str(path))
    council_id = "demo-org-concejo"
    if session.get(Organization, council_id) is None:
        raise ValueError("Primero cargá la institución con python -m app.database.seed_demo")
    result = {"created": 0, "updated": 0, "demo_removed": 0}
    for item in items:
        sources = [{
            "url": document["source_url"], "kind": "official_ordinance_pdf",
            "local_url": document["local_url"], "original_name": document["original_name"],
            "sha256": document["sha256"], "accessed_at": data["checked_at"],
            "note": "PDF publicado en el archivo institucional. Título y resumen redactados para facilitar su consulta.",
        } for document in item["documents"]]
        if item["number"] == 1693:
            sources.append({"url": "https://www.concejodeliberantelibres.gob.ar/noticia?id=2026-07-29",
                            "note": "La noticia informa el ingreso del veto del Ejecutivo a la ordenanza 1693/26."})
        record_id = f"official-ordinance-2026-{item['number']}"
        fields = {"organization_id": council_id, "identifier": item["identifier"],
                  "classification": "ordinance", "date": item["date"], "result": "pass",
                  "workflow_status": item["workflow_status"],
                  "text": item["title"] + "\n\n" + item["summary"], "sources": sources}
        record = session.get(Motion, record_id)
        if record is None:
            session.add(Motion.model_validate({"id": record_id, "slug": f"ordenanza-{item['number']}-2026", **fields}))
            result["created"] += 1
        else:
            changed = False
            for name, value in fields.items():
                if getattr(record, name) != value:
                    setattr(record, name, value)
                    changed = True
            result["updated"] += int(changed)
    session.flush()
    demo = session.exec(select(Motion)).all()
    demo_ids = {record.id for record in demo if (
        record.id.startswith("demo-motion-") and (record.identifier or "").startswith("DEMO-")
    )}
    if not demo_ids:
        return result
    votes = session.exec(select(VoteEvent).where(VoteEvent.motion_id.in_(demo_ids))).all()
    vote_ids = {vote.id for vote in votes}
    # Elimina únicamente los registros dependientes de las mociones que se retiran.
    for model in [LegislativeStage, CommitteeReport]:
        for record in session.exec(select(model).where(model.motion_id.in_(demo_ids))).all():
            session.delete(record)
    if vote_ids:
        for model in [Vote, Count]:
            for record in session.exec(select(model).where(model.vote_event_id.in_(vote_ids))).all():
                session.delete(record)
    session.flush()
    for vote in votes:
        session.delete(vote)
    # Conserva notas, documentos y comunicaciones, retirando sus referencias ficticias.
    for model in [AgendaItem, CitizenNote, GeneratedDocument, OfficialCommunication]:
        for record in session.exec(select(model).where(model.motion_id.in_(demo_ids))).all():
            record.motion_id = None
            if model is AgendaItem:
                record.has_committee_report = False
    session.flush()
    for record in demo:
        if record.id in demo_ids:
            session.delete(record)
            result["demo_removed"] += 1
    session.flush()
    return result


def main():
    if settings.ENVIRONMENT != "development" or not settings.DATABASE_URL.startswith("sqlite:"):
        raise SystemExit("La sustitución requiere ENVIRONMENT=development y SQLite local.")
    backup_dir = BACKUPS_DIR
    backup_dir.mkdir(exist_ok=True)
    backup_path = backup_dir / ("before-ordinances-2026-" + datetime.now().strftime("%Y%m%d-%H%M%S-%f") + ".db")
    with engine.connect() as connection:
        with sqlite3.connect(backup_path) as backup:
            connection.connection.driver_connection.backup(backup)
    backup_path.chmod(0o600)
    with Session(engine) as session:
        result = import_ordinances(session)
        session.commit()
    print("Archivo de ordenanzas actualizado: " + json.dumps(result))
    print("Respaldo anterior: " + str(backup_path))


if __name__ == "__main__":
    main()
