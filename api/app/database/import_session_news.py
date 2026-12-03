"""Carga resúmenes propios de las noticias de sesiones del blog institucional."""
import json

from sqlmodel import Session, select

from app.data_paths import SOURCES_DIR
from app.config import settings
from app.db import engine
from app.models import Event, Organization, AgendaItem

DATA_PATH = SOURCES_DIR / "session_news.json"
COUNCIL = "demo-org-concejo"


def import_session_news(session):
    data = json.loads(DATA_PATH.read_text(encoding="utf-8"))
    if session.get(Organization, COUNCIL) is None:
        raise ValueError("Primero cargá la demo con python -m app.database.seed_demo")
    youth_id = "news-org-juventud"
    if session.get(Organization, youth_id) is None:
        session.add(Organization.model_validate({
            "id": youth_id, "name": "Concejo de la Juventud de Paso de los Libres",
            "classification": "legislature", "parent_id": COUNCIL,
            "sources": [{"url": "https://www.concejodeliberantelibres.gob.ar/noticia?id=2024-06-24",
                         "note": "Sesión del Concejo de la Juventud publicada en el blog."}],
        }))
        session.flush()
    results = {"created": 0, "updated": 0}
    for item in data["sessions"]:
        date = item["publication_date"]
        demo_id = "demo-session-" + date
        event = session.get(Event, demo_id)
        related_demo = event is not None and session.exec(select(AgendaItem).where(
            AgendaItem.event_id == event.id, AgendaItem.note.contains("[DEMO]")
        )).first() is not None
        event_id = event.id if event else "news-session-" + date
        if event is None:
            event = session.get(Event, event_id)
        sources = [{
            "url": item["data_url"], "kind": "official_session_news",
            "note": "Resumen elaborado a partir de la noticia institucional. No es una transcripción ni un acta oficial.",
            "accessed_at": data["checked_at"], "publication_date": date,
            "related_data": "demo" if related_demo else "not_imported",
        }]
        sources.extend({"url": url, "note": "Fuente adicional para corroborar la fecha de sesión."}
                       for url in item.get("additional_sources", []))
        order_sources = [source for source in (event.sources if event else [])
                         if source.get("kind") == "session_orders_2026"]
        sources.extend(order_sources)
        description = item["summary"] + "\n\nTemas tratados:\n" + "\n".join("• " + topic for topic in item["topics"])
        if item.get("date_note"):
            description += "\n\n" + item["date_note"]
        fields = {
            "name": item["name"], "description": description,
            "start_date": event.start_date if order_sources else item["date"], "classification": item["classification"], "status": "finished",
            "organization_id": youth_id if item["youth"] else COUNCIL,
            "members_present_at_opening": item.get("members_present_at_opening"),
            "quorum_achieved": None,
            "links": [{"url": item["url"], "note": "Noticia oficial de la sesión"}], "sources": sources,
        }
        if event is None:
            session.add(Event.model_validate({"id": event_id, "slug": event_id, **fields}))
            results["created"] += 1
        else:
            changed = False
            # Conserva slug, transmisiones, grabaciones y todos los registros relacionados.
            for name, value in fields.items():
                if getattr(event, name) != value:
                    setattr(event, name, value)
                    changed = True
            results["updated"] += int(changed)
    session.flush()
    return results


def main():
    if settings.ENVIRONMENT != "development" or not settings.DATABASE_URL.startswith("sqlite:"):
        raise SystemExit("La carga requiere ENVIRONMENT=development y SQLite local.")
    with Session(engine) as session:
        result = import_session_news(session)
        session.commit()
    print("Noticias de sesiones cargadas: " + json.dumps(result))


if __name__ == "__main__":
    main()
