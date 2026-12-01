from sqlmodel import select

from app.database.seed_demo import seed_demo
from app.database.import_concejales import import_concejales, load_catalog, TERM_KIND
import app.database.import_concejales as importer
from app.models import Person, Membership, Organization


def test_json_profiles_and_committees_are_loaded_on_fresh_demo(session):
    seed_demo(session)
    session.commit()
    nunez = session.get(Person, "demo-person-nunez")
    assert nunez.name == "Fernando Maximiliano Núñez"
    assert nunez.honorific_prefix is None
    assert nunez.biography is None
    assert nunez.summary == "Vice Presidente 2º del Concejo Deliberante."
    cuevas = session.get(Person, "demo-person-cuevas")
    assert cuevas.honorific_prefix == "Contador"
    assert cuevas.summary == "Concejal del Concejo Deliberante."
    assert cuevas.biography is None
    political = session.exec(select(Membership).where(Membership.person_id == cuevas.id)).all()
    orgs = [session.get(Organization, member.organization_id) for member in political]
    assert {org.name for org in orgs if org.classification == "party"} == {"Partido Justicialista (PJ)", "Limpiar Corrientes"}
    assert session.get(Membership, "demo-committee-vischi") is None
    assert session.get(Membership, "demo-member-vischi").post_id == "demo-post-vischi"
    leg = session.exec(select(Membership).where(Membership.organization_id == "demo-org-com-leg")).all()
    culture = session.exec(select(Membership).where(Membership.organization_id == "demo-org-com-cultura")).all()
    assert {m.person_id for m in leg} == {"demo-person-" + key for key in [
        "bonpland", "almeida", "vera", "cuevas", "bares", "barboza"]}
    assert {m.person_id for m in culture} == {"demo-person-" + key for key in [
        "nunez", "fernandez", "arias", "baldi", "danuzzo", "espinoza"]}


def test_explicit_import_updates_existing_demo_without_losing_other_fields(session):
    seed_demo(session)
    person = session.get(Person, "demo-person-nunez")
    person.name = "Fernando Núñez"
    person.email = "contacto@example.org"
    person.biography = "Perfil anterior"
    member = session.get(Membership, "demo-committee-nunez")
    member.organization_id = "demo-org-com-leg"
    session.add(Membership(id="demo-committee-vischi", person_id="demo-person-vischi",
                           organization_id="demo-org-com-leg", label="[DEMO] Simulada"))
    session.add(Person(id="other-person", name="Otro registro", summary="Conservar"))
    session.commit()
    result = import_concejales(session)
    session.commit()
    assert result["profiles_updated"] == 1
    assert result["memberships_removed"] == 1
    assert person.name == "Fernando Maximiliano Núñez"
    assert person.email == "contacto@example.org"
    assert member.organization_id == "demo-org-com-cultura"
    assert session.get(Person, "other-person").summary == "Conservar"
    before = person.updated_at
    assert import_concejales(session) == {"profiles_updated": 0, "memberships_updated": 0, "memberships_removed": 0}
    session.commit()
    assert person.updated_at == before
    assert sum(source["url"] == load_catalog()["sources"]["profiles"]["url"] for source in person.sources) == 1
    assert session.connection().exec_driver_sql("PRAGMA foreign_key_check").fetchall() == []
    assert not session.get(Organization, "demo-org-com-cultura").name.startswith("[DEMO]")


def test_updated_json_replaces_stale_affiliations_without_touching_manual_memberships(session, monkeypatch):
    seed_demo(session)
    catalog = importer.load_catalog()
    person_id = "demo-person-bonpland"
    previous = session.exec(select(Membership).where(
        Membership.person_id == person_id,
        Membership.id.startswith("demo-affiliation-bonpland-"),
    )).all()
    previous_ids = {member.id for member in previous}
    session.add(Membership(id="manual-bonpland", person_id=person_id,
                           organization_id="demo-org-concejo", label="Dato manual"))
    session.commit()
    next(person for person in catalog["people"] if person["key"] == "bonpland")["political_affiliations"] = [{"kind": "party", "name": "La Libertad Avanza (LLA)", "label": "La Libertad Avanza (LLA)"}]
    monkeypatch.setattr(importer, "load_catalog", lambda: catalog)
    import_concejales(session)
    session.commit()
    memberships = session.exec(select(Membership).where(Membership.person_id == person_id)).all()
    assert not previous_ids.intersection({member.id for member in memberships})
    assert session.get(Membership, "manual-bonpland").label == "Dato manual"
    politics = [member for member in memberships if member.id.startswith("demo-affiliation-bonpland-")]
    assert len(politics) == 1
    assert session.get(Organization, politics[0].organization_id).name == "La Libertad Avanza (LLA)"
    assert session.get(Membership, "demo-committee-bonpland").organization_id == "demo-org-com-leg"
    assert import_concejales(session) == {"profiles_updated": 0, "memberships_updated": 0, "memberships_removed": 0}


def test_unified_import_updates_photo_position_and_period_preserving_manual_data(session, monkeypatch):
    seed_demo(session)
    person = session.get(Person, "demo-person-bonpland")
    person.image = "/old-photo.png"
    person.email = "contacto@example.org"
    person.slug = "tania-local"
    member = session.get(Membership, "demo-member-bonpland")
    member.start_date = "2023-12-10"
    member.end_date = "2027-12-09"
    member.sources = [s for s in member.sources if s.get("kind") != TERM_KIND]
    session.commit()
    catalog = load_catalog()
    bonpland = next(p for p in catalog["people"] if p["key"] == "bonpland")
    bonpland["term"] = {"start_year": 2025, "end_year": 2029}
    bonpland["position"] = "Concejal"
    bonpland["role"] = "member"
    monkeypatch.setattr(importer, "load_catalog", lambda: catalog)
    import_concejales(session)
    session.commit()
    assert person.image == bonpland["image"]["local"]
    assert person.email == "contacto@example.org" and person.slug == "tania-local"
    assert person.summary == "Concejal del Concejo Deliberante."
    assert session.get(importer.Post, "demo-post-bonpland").role == "member"
    term = next(s for s in member.sources if s.get("kind") == TERM_KIND)
    assert (term["start_year"], term["end_year"]) == (2025, 2029)
    assert member.start_date == "2023-12-10" and member.end_date == "2027-12-09"
    assert import_concejales(session) == {"profiles_updated": 0, "memberships_updated": 0, "memberships_removed": 0}


def test_catalog_preserves_all_official_periods(session):
    seed_demo(session)
    catalog = load_catalog()
    assert {p["key"] for p in catalog["people"] if p["term"]["start_year"] == 2023} == {
        "arias", "fernandez", "bares", "bonpland", "barboza", "vera"}
    assert {p["key"] for p in catalog["people"] if p["term"]["start_year"] == 2025} == {
        "vischi", "espinoza", "almeida", "danuzzo", "nunez", "cuevas", "baldi"}
    for person in catalog["people"]:
        member = session.get(Membership, "demo-member-" + person["key"])
        term = next(s for s in member.sources if s.get("kind") == TERM_KIND)
        assert (term["start_year"], term["end_year"]) == (person["term"]["start_year"], person["term"]["end_year"])
        assert member.start_date is None and member.end_date is None
