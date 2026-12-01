"""Carga única de perfiles, cargos, fotos, afiliaciones, comisiones y períodos."""
from collections import Counter
import json
import re
import unicodedata

from sqlmodel import Session, select

from app.data_paths import SOURCES_DIR, PUBLIC_DIR
from app.config import settings
from app.db import engine
from app.models import Person, Membership, Organization, Post

DATA_PATH = SOURCES_DIR / "concejales_2026.json"
COUNCIL = "demo-org-concejo"
TERM_KIND = "official_council_term"


def load_catalog():
    data = json.loads(DATA_PATH.read_text(encoding="utf-8"))
    keys = [person["key"] for person in data["people"]]
    if len(keys) != 13 or len(set(keys)) != 13:
        raise ValueError("Se requieren los 13 concejales con claves únicas.")
    committee_ids = {committee["id"] for committee in data["committees"]}
    public = PUBLIC_DIR
    for person in data["people"]:
        if person["committee_id"] is not None and person["committee_id"] not in committee_ids:
            raise ValueError("Comisión desconocida: " + person["key"])
        term = person["term"]
        if not all(type(term[field]) is int for field in ("start_year", "end_year")) or term["end_year"] <= term["start_year"]:
            raise ValueError("Período inválido: " + person["key"])
        image = person["image"]["local"]
        file = (public / image.lstrip("/")).resolve()
        if not image.startswith("/demo/concejales/") or not file.is_relative_to(public.resolve()) or not file.is_file() or not file.read_bytes().startswith(b'\x89PNG\r\n\x1a\n'):
            raise ValueError("Foto local inválida: " + image)
        for affiliation in person["political_affiliations"]:
            if affiliation["kind"] not in {"party", "bloc", "alliance", "association"}:
                raise ValueError("Identificación política desconocida: " + person["key"])
    return data


def _slug(value):
    normalized = "".join(c for c in unicodedata.normalize("NFD", value.lower()) if not unicodedata.combining(c))
    return re.sub(r"[^a-z0-9]+", "-", normalized).strip("-")


def _sources(existing, incoming):
    urls = {entry["url"] for entry in incoming}
    kinds = {entry.get("kind") for entry in incoming if entry.get("kind")}
    return [entry for entry in existing if entry.get("url") not in urls and entry.get("kind") not in kinds] + incoming


def import_concejales(session, *, update_existing=True, created=None):
    """El llamador controla la transacción; el seed solo agrega IDs faltantes."""
    data = load_catalog()  # Validar todos los datos y fotos antes de modificar la base.
    if session.get(Organization, COUNCIL) is None:
        raise ValueError("Primero debe cargarse el Concejo: python -m app.database.seed_demo")
    created = created if created is not None else Counter()
    counts = {"profiles_updated": 0, "memberships_updated": 0, "memberships_removed": 0}
    institution = data["sources"]["institutional"]
    profile_source = data["sources"]["profiles"]

    def upsert(model, record_id, fields, defaults=None):
        record = session.get(model, record_id)
        if record is None:
            record = model.model_validate({"id": record_id, **(defaults or {}), **fields})
            session.add(record)
            session.flush()
            created[model.__tablename__] += 1
            changed = True
        else:
            changed = False
            if update_existing:
                for key, value in fields.items():
                    if key == "sources":
                        value = _sources(record.sources, value)
                    if getattr(record, key) != value:
                        setattr(record, key, value)
                        changed = True
        if model is Person:
            counts["profiles_updated"] += int(changed)
        elif model is Membership:
            counts["memberships_updated"] += int(changed)
        return record

    committees = {item["id"]: item["name"] for item in data["committees"]}
    for committee_id, name in committees.items():
        upsert(Organization, committee_id, {"name": "Comisión de " + name,
            "classification": "committee", "parent_id": COUNCIL,
            "description": "Integración proporcionada por el usuario.",
            "sources": [profile_source]})

    for person in data["people"]:
        key = person["key"]
        person_id = "demo-person-" + key
        name = person["name"].strip()
        first, rest = name.split(" ", 1)
        # La clave del catálogo identifica el apellido; admite ambos órdenes del nombre.
        if _slug(first) == key:
            family_name, given_name = first, rest.strip()
        else:
            given_name, family_name = name.rsplit(" ", 1)
        upsert(Person, person_id, {"name": name, "given_name": given_name,
            "family_name": family_name, "honorific_prefix": person["profession"],
            "summary": person["position"] + " del Concejo Deliberante.", "biography": None,
            "image": person["image"]["local"], "sources": [institution, profile_source]},
            defaults={"slug": "demo-" + key})
        post_id = "demo-post-" + key
        upsert(Post, post_id, {"label": person["position"], "role": person["role"],
            "organization_id": COUNCIL, "sources": [institution]})
        upsert(Membership, "demo-member-" + key, {"person_id": person_id,
            "organization_id": COUNCIL, "post_id": post_id,
            "role": "president" if person["role"] == "president" else "member",
            "label": person["position"], "sources": [institution,
                {**data["sources"]["terms"], "kind": TERM_KIND, **person["term"]}]})
        expected = set()
        for affiliation in person["political_affiliations"]:
            kind, name = affiliation["kind"], affiliation["name"]
            slug = _slug(name)
            org_id = f"demo-political-{kind}-{slug}"
            upsert(Organization, org_id, {"name": name, "classification": "party", "slug": org_id,
                "identifiers": [{"scheme": "political_entity_type", "identifier": kind}],
                "description": "Identificación política proporcionada por el usuario.", "sources": [profile_source]})
            member_id = f"demo-affiliation-{key}-{kind}-{slug}"
            expected.add(member_id)
            upsert(Membership, member_id, {"person_id": person_id, "organization_id": org_id,
                "label": affiliation["label"], "role": None if kind == "association" else "member",
                "sources": [profile_source]})
        if update_existing:
            for member in session.exec(select(Membership).where(
                Membership.person_id == person_id, Membership.id.startswith("demo-affiliation-" + key + "-")
            )).all():
                if member.id not in expected and any(s.get("url") == profile_source["url"] for s in member.sources):
                    session.delete(member)
                    counts["memberships_removed"] += 1
        committee_id = person["committee_id"]
        member_id = "demo-committee-" + key
        if committee_id:
            upsert(Membership, member_id, {"person_id": person_id, "organization_id": committee_id,
                "role": "member", "label": "Integrante de la Comisión de " + committees[committee_id],
                "sources": [profile_source]})
        elif update_existing:
            member = session.get(Membership, member_id)
            if member is not None:
                session.delete(member)
                counts["memberships_removed"] += 1
    session.flush()
    return counts


def main():
    if settings.ENVIRONMENT != "development" or not settings.DATABASE_URL.startswith("sqlite:"):
        raise SystemExit("La actualización requiere development y SQLite local.")
    with Session(engine) as session:
        result = import_concejales(session)
        session.commit()
    print("Concejales actualizados: " + json.dumps(result, ensure_ascii=False))


if __name__ == "__main__":
    main()
