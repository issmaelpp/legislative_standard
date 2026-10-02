import pytest
from fastapi.testclient import TestClient
from typing import Dict


def _setup_org_and_note(client: TestClient, headers: Dict[str, str]) -> dict:
    r_org = client.post("/api/v1/organizations/", json={
        "id": "test-org-dt", "name": "Test Org DocTemplates"
    }, headers=headers)
    assert r_org.status_code == 201
    r_note = client.post("/api/v1/notas/", json={
        "id": "test-note-dt", "citizen_name": "Template Test Citizen",
        "text": "Citizen asks for medical help", "organization_id": "test-org-dt",
        "tracking_number": "NOTA-2026-0100",
        "resolution_text": "Approved $5000", "resolution_date": "2026-06-15",
    }, headers=headers)
    assert r_note.status_code == 201
    return r_note.json()


def test_create_template(client: TestClient, auth_headers: Dict[str, str]):
    r = client.post("/api/v1/templates/", json={
        "id": "test-template-create",
        "name": "Test Template",
        "template_type": "resolution",
        "content": "Hello {{citizen_name}}, your note {{tracking_number}}",
    }, headers=auth_headers)
    assert r.status_code == 201
    data = r.json()
    assert data["name"] == "Test Template"
    assert data["template_type"] == "resolution"
    assert data["is_active"] is True


def test_read_template(client: TestClient, auth_headers: Dict[str, str]):
    r = client.post("/api/v1/templates/", json={
        "id": "test-template-read", "name": "Read Template",
        "template_type": "ordinance", "content": "Ordinance {{article_number}}",
    }, headers=auth_headers)
    assert r.status_code == 201
    r2 = client.get(f"/api/v1/templates/test-template-read")
    assert r2.status_code == 200
    assert r2.json()["name"] == "Read Template"


def test_update_template(client: TestClient, auth_headers: Dict[str, str]):
    r = client.post("/api/v1/templates/", json={
        "id": "test-template-update", "name": "Old Name",
        "template_type": "declaration", "content": "Old content",
    }, headers=auth_headers)
    assert r.status_code == 201
    r2 = client.put("/api/v1/templates/test-template-update", json={
        "name": "New Name", "template_type": "declaration", "content": "New content",
    }, headers=auth_headers)
    assert r2.status_code == 200
    assert r2.json()["name"] == "New Name"
    assert r2.json()["content"] == "New content"


def test_soft_delete_template(client: TestClient, auth_headers: Dict[str, str]):
    r = client.post("/api/v1/templates/", json={
        "id": "test-template-delete", "name": "To Delete",
        "template_type": "agenda", "content": "Agenda content",
    }, headers=auth_headers)
    assert r.status_code == 201
    assert r.json()["is_active"] is True
    r2 = client.delete("/api/v1/templates/test-template-delete", headers=auth_headers)
    assert r2.status_code == 204
    r3 = client.get("/api/v1/templates/test-template-delete")
    assert r3.status_code == 200
    assert r3.json()["is_active"] is False


def test_filter_by_type(client: TestClient, auth_headers: Dict[str, str]):
    client.post("/api/v1/templates/", json={
        "id": "test-template-t1", "name": "Res 1",
        "template_type": "resolution", "content": "content 1",
    }, headers=auth_headers)
    client.post("/api/v1/templates/", json={
        "id": "test-template-t2", "name": "Com 1",
        "template_type": "communication", "content": "content 2",
    }, headers=auth_headers)
    r = client.get("/api/v1/templates/?template_type=resolution")
    assert r.status_code == 200
    types = [t["template_type"] for t in r.json()]
    assert all(t == "resolution" for t in types)


def test_render_template(client: TestClient, auth_headers: Dict[str, str]):
    _setup_org_and_note(client, auth_headers)
    r_tpl = client.post("/api/v1/templates/", json={
        "id": "test-template-render",
        "name": "Render Test",
        "template_type": "resolution",
        "content": "Citizen: {{citizen_name}}, Tracking: {{tracking_number}}, Resolution: {{resolution_text}}",
    }, headers=auth_headers)
    assert r_tpl.status_code == 201
    r = client.post("/api/v1/templates/test-template-render/render", json={
        "citizen_note_id": "test-note-dt",
    })
    assert r.status_code == 200
    data = r.json()
    assert "Template Test Citizen" in data["rendered_content"]
    assert "NOTA-2026-0100" in data["rendered_content"]
    assert "Approved $5000" in data["rendered_content"]
    assert data["template_name"] == "Render Test"
    assert data["citizen_note_tracking"] == "NOTA-2026-0100"


def test_render_template_unknown_placeholders_unchanged(client: TestClient, auth_headers: Dict[str, str]):
    _setup_org_and_note(client, auth_headers)
    r_tpl = client.post("/api/v1/templates/", json={
        "id": "test-template-unknown",
        "name": "Unknown Placeholder Test",
        "template_type": "declaration",
        "content": "Known: {{citizen_name}}, Unknown: {{made_up_field}}",
    }, headers=auth_headers)
    assert r_tpl.status_code == 201
    r = client.post("/api/v1/templates/test-template-unknown/render", json={
        "citizen_note_id": "test-note-dt",
    })
    assert r.status_code == 200
    content = r.json()["rendered_content"]
    assert "Template Test Citizen" in content
    assert "{{made_up_field}}" in content


def test_render_template_no_note(client: TestClient, auth_headers: Dict[str, str]):
    r_tpl = client.post("/api/v1/templates/", json={
        "id": "test-template-nonote", "name": "No Note",
        "template_type": "ordinance", "content": "Test",
    }, headers=auth_headers)
    assert r_tpl.status_code == 201
    r = client.post("/api/v1/templates/test-template-nonote/render", json={
        "citizen_note_id": "nonexistent-note-id",
    })
    assert r.status_code == 404


def _setup_motion(client: TestClient, headers: Dict[str, str]) -> dict:
    r_org = client.post("/api/v1/organizations/", json={
        "id": "test-org-dt2", "name": "Test Org DocTemplates2"
    }, headers=headers)
    assert r_org.status_code == 201
    r_person = client.post("/api/v1/people/", json={
        "id": "test-person-dt", "name": "Motion Author Person"
    }, headers=headers)
    assert r_person.status_code == 201
    r_motion = client.post("/api/v1/motions/", json={
        "id": "test-motion-dt", "organization_id": "test-org-dt2",
        "text": "Proyecto de ordenanza para alumbrado publico",
        "identifier": "ORD-2026-0142", "classification": "ordinance",
        "requirement": "simple_majority", "result": "pass",
        "creator_id": "test-person-dt", "date": "2026-07-10",
    }, headers=headers)
    assert r_motion.status_code == 201
    return r_motion.json()


def test_render_template_from_motion(client: TestClient, auth_headers: Dict[str, str]):
    motion = _setup_motion(client, auth_headers)
    r_tpl = client.post("/api/v1/templates/", json={
        "id": "test-template-motion-render",
        "name": "Motion Render Test",
        "template_type": "ordinance",
        "content": "Mocion: {{motion_identifier}} - {{motion_type_label}} - {{motion_text}} - {{author_name}} - {{organization_name}} - {{motion_result_label}} - {{requirement_label}}",
    }, headers=auth_headers)
    assert r_tpl.status_code == 201
    r = client.post("/api/v1/templates/test-template-motion-render/render", json={
        "motion_id": "test-motion-dt",
    })
    assert r.status_code == 200
    data = r.json()
    assert "ORD-2026-0142" in data["rendered_content"]
    assert "Ordenanza" in data["rendered_content"]
    assert "alumbrado publico" in data["rendered_content"]
    assert "Motion Author Person" in data["rendered_content"]
    assert "Test Org DocTemplates2" in data["rendered_content"]
    assert "Aprobado" in data["rendered_content"]
    assert data["motion_identifier"] == "ORD-2026-0142"
    assert data["source_type"] == "motion"
    assert data["source_id"] == "test-motion-dt"


def test_render_both_ids_rejected(client: TestClient, auth_headers: Dict[str, str]):
    _setup_org_and_note(client, auth_headers)
    _setup_motion(client, auth_headers)
    r_tpl = client.post("/api/v1/templates/", json={
        "id": "test-template-both", "name": "Both",
        "template_type": "resolution", "content": "Test",
    }, headers=auth_headers)
    assert r_tpl.status_code == 201
    r = client.post("/api/v1/templates/test-template-both/render", json={
        "citizen_note_id": "test-note-dt",
        "motion_id": "test-motion-dt",
    })
    assert r.status_code == 400


def test_render_neither_id_rejected(client: TestClient, auth_headers: Dict[str, str]):
    r_tpl = client.post("/api/v1/templates/", json={
        "id": "test-template-neither", "name": "Neither",
        "template_type": "resolution", "content": "Test",
    }, headers=auth_headers)
    assert r_tpl.status_code == 201
    r = client.post("/api/v1/templates/test-template-neither/render", json={})
    assert r.status_code == 400


def test_render_template_from_motion_404(client: TestClient, auth_headers: Dict[str, str]):
    r_tpl = client.post("/api/v1/templates/", json={
        "id": "test-template-no-motion", "name": "No Motion",
        "template_type": "ordinance", "content": "Test",
    }, headers=auth_headers)
    assert r_tpl.status_code == 201
    r = client.post("/api/v1/templates/test-template-no-motion/render", json={
        "motion_id": "nonexistent-motion-id",
    })
    assert r.status_code == 404


def test_render_pdf_returns_pdf(client: TestClient, auth_headers: Dict[str, str]):
    _setup_org_and_note(client, auth_headers)
    r_tpl = client.post("/api/v1/templates/", json={
        "id": "test-template-pdf", "name": "PDF Test",
        "template_type": "resolution",
        "content": "Resolucion para {{citizen_name}}, nota {{tracking_number}}",
    }, headers=auth_headers)
    assert r_tpl.status_code == 201
    r = client.post("/api/v1/templates/test-template-pdf/render-pdf", json={
        "citizen_note_id": "test-note-dt",
    })
    assert r.status_code == 200
    assert r.headers["content-type"] == "application/pdf"
    assert "attachment" in r.headers.get("content-disposition", "")
    content = r.content
    assert content[:4] == b"%PDF"
    assert b"%%EOF" in content
    assert len(content) > 500


def test_generated_document_persisted_after_render(client: TestClient, auth_headers: Dict[str, str]):
    _setup_org_and_note(client, auth_headers)
    r_tpl = client.post("/api/v1/templates/", json={
        "id": "test-template-gendoc", "name": "GenDoc Test",
        "template_type": "resolution",
        "content": "Para {{citizen_name}}",
    }, headers=auth_headers)
    assert r_tpl.status_code == 201
    client.post("/api/v1/templates/test-template-gendoc/render", json={
        "citizen_note_id": "test-note-dt",
    })
    r_list = client.get("/api/v1/templates/generated-documents/?citizen_note_id=test-note-dt")
    assert r_list.status_code == 200
    docs = r_list.json()
    assert len(docs) >= 1
    doc = docs[0]
    assert doc["citizen_note_id"] == "test-note-dt"
    assert doc["template_id"] == "test-template-gendoc"
    assert doc["rendered_text"] is not None
    assert doc["content_hash"] is not None
    assert len(doc["content_hash"]) == 64
    assert doc["signature_status"] == "unsigned"


def test_generated_document_list_by_motion(client: TestClient, auth_headers: Dict[str, str]):
    _setup_motion(client, auth_headers)
    r_tpl = client.post("/api/v1/templates/", json={
        "id": "test-template-gendoc2", "name": "GenDoc Motion",
        "template_type": "ordinance",
        "content": "Mocion {{motion_identifier}}",
    }, headers=auth_headers)
    assert r_tpl.status_code == 201
    client.post("/api/v1/templates/test-template-gendoc2/render", json={
        "motion_id": "test-motion-dt",
    })
    r_list = client.get("/api/v1/templates/generated-documents/?motion_id=test-motion-dt")
    assert r_list.status_code == 200
    docs = r_list.json()
    assert len(docs) >= 1
    assert any(d["motion_id"] == "test-motion-dt" for d in docs)


def test_generated_document_detail(client: TestClient, auth_headers: Dict[str, str]):
    _setup_motion(client, auth_headers)
    r_tpl = client.post("/api/v1/templates/", json={
        "id": "test-template-gendoc3", "name": "Detail Test",
        "template_type": "ordinance",
        "content": "Test {{motion_text}}",
    }, headers=auth_headers)
    assert r_tpl.status_code == 201
    r_render = client.post("/api/v1/templates/test-template-gendoc3/render", json={
        "motion_id": "test-motion-dt",
    })
    assert r_render.status_code == 200

    r_list = client.get("/api/v1/templates/generated-documents/?limit=1")
    assert r_list.status_code == 200
    docs = r_list.json()
    assert len(docs) >= 1
    doc_id = docs[0]["id"]

    r_detail = client.get(f"/api/v1/templates/generated-documents/{doc_id}")
    assert r_detail.status_code == 200
    assert r_detail.json()["id"] == doc_id


def test_generated_document_detail_404(client: TestClient):
    r = client.get("/api/v1/templates/generated-documents/nonexistent")
    assert r.status_code == 404
