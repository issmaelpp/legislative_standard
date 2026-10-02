import pytest
import csv
import io
import json
from fastapi.testclient import TestClient
from typing import Dict


def _setup_data(client: TestClient, headers: Dict[str, str]):
    client.post("/api/v1/organizations/", json={
        "id": "test-org-exp", "name": "Org Export Test"
    }, headers=headers)
    client.post("/api/v1/people/", json={
        "id": "test-person-exp", "name": "Person Export Test"
    }, headers=headers)
    client.post("/api/v1/motions/", json={
        "id": "test-motion-exp", "organization_id": "test-org-exp",
        "text": "Test motion for export", "identifier": "ORD-2026-0001",
        "classification": "ordinance",
    }, headers=headers)
    client.post("/api/v1/notas/", json={
        "id": "test-note-exp", "citizen_name": "Export Citizen",
        "text": "Test note", "organization_id": "test-org-exp",
        "tracking_number": "NOTA-2026-0999",
        "citizen_document": "12345678", "citizen_phone": "555-1234",
    }, headers=headers)
    client.post("/api/v1/events/", json={
        "id": "test-event-exp", "name": "Export Session",
        "classification": "ordinary_session", "start_date": "2026-03-15",
    }, headers=headers)


class TestExportCSV:
    def test_export_motions_csv(self, client: TestClient):
        r = client.get("/api/v1/export/motions?format=csv")
        assert r.status_code == 200
        assert r.headers["content-type"].startswith("text/csv")
        reader = csv.DictReader(io.StringIO(r.text))
        rows = list(reader)
        assert all("id" in row for row in rows)

    def test_export_events_csv(self, client: TestClient):
        r = client.get("/api/v1/export/events?format=csv")
        assert r.status_code == 200
        assert r.headers["content-type"].startswith("text/csv")

    def test_export_people_csv(self, client: TestClient):
        r = client.get("/api/v1/export/people?format=csv")
        assert r.status_code == 200

    def test_export_organizations_csv(self, client: TestClient):
        r = client.get("/api/v1/export/organizations?format=csv")
        assert r.status_code == 200

    def test_export_notas_csv_no_private_fields(self, client: TestClient, auth_headers: Dict[str, str]):
        _setup_data(client, auth_headers)
        r = client.get("/api/v1/export/notas?format=csv")
        assert r.status_code == 200
        text = r.text
        assert "citizen_name" not in text
        assert "citizen_document" not in text
        assert "citizen_phone" not in text
        assert "delivered_by_name" not in text
        assert "internal_notes" not in text
        assert "tracking_number" in text
        assert "NOTA-2026-0999" in text
        assert "status" in text

    def test_export_unknown_collection(self, client: TestClient):
        r = client.get("/api/v1/export/unknown?format=csv")
        assert r.status_code == 404


class TestExportJSON:
    def test_export_motions_json(self, client: TestClient):
        r = client.get("/api/v1/export/motions?format=json")
        assert r.status_code == 200
        assert r.headers["content-type"] == "application/json"
        data = r.json()
        assert isinstance(data, list)

    def test_export_notas_json(self, client: TestClient, auth_headers: Dict[str, str]):
        _setup_data(client, auth_headers)
        r = client.get("/api/v1/export/notas?format=json")
        assert r.status_code == 200
        data = r.json()
        assert isinstance(data, list)
        for item in data:
            assert "citizen_name" not in item
            assert "citizen_document" not in item
            assert "citizen_phone" not in item


class TestFeeds:
    def test_feed_people(self, client: TestClient):
        r = client.get("/api/v1/feeds/popolo/people")
        assert r.status_code == 200
        data = r.json()
        assert "meta" in data
        assert "results" in data
        assert isinstance(data["results"], list)
        assert data["meta"]["count"] >= 0

    def test_feed_organizations(self, client: TestClient):
        r = client.get("/api/v1/feeds/popolo/organizations")
        assert r.status_code == 200
        data = r.json()
        assert "meta" in data
        assert "results" in data

    def test_feed_motions(self, client: TestClient):
        r = client.get("/api/v1/feeds/popolo/motions")
        assert r.status_code == 200
        data = r.json()
        assert "meta" in data

    def test_feed_events(self, client: TestClient):
        r = client.get("/api/v1/feeds/popolo/events")
        assert r.status_code == 200
        data = r.json()
        assert "meta" in data

    def test_feed_areas(self, client: TestClient):
        r = client.get("/api/v1/feeds/popolo/areas")
        assert r.status_code == 200

    def test_feed_posts(self, client: TestClient):
        r = client.get("/api/v1/feeds/popolo/posts")
        assert r.status_code == 200

    def test_feed_memberships(self, client: TestClient):
        r = client.get("/api/v1/feeds/popolo/memberships")
        assert r.status_code == 200

    def test_feed_vote_events(self, client: TestClient):
        r = client.get("/api/v1/feeds/popolo/vote-events")
        assert r.status_code == 200

    def test_feed_speeches(self, client: TestClient):
        r = client.get("/api/v1/feeds/popolo/speeches")
        assert r.status_code == 200

    def test_feed_unknown_entity(self, client: TestClient):
        r = client.get("/api/v1/feeds/popolo/unknown")
        assert r.status_code == 404

    def test_feed_pagination(self, client: TestClient):
        r = client.get("/api/v1/feeds/popolo/people?offset=0&limit=5")
        assert r.status_code == 200
        data = r.json()
        assert len(data["results"]) <= 5
        assert data["meta"]["limit"] == 5
        assert data["meta"]["offset"] == 0


class TestCORS:
    def test_public_read_cors_people(self, client: TestClient):
        r = client.get("/api/v1/people/")
        assert "access-control-allow-origin" in r.headers
        assert r.headers["access-control-allow-origin"] == "*"

    def test_public_read_cors_organizations(self, client: TestClient):
        r = client.get("/api/v1/organizations/")
        assert r.headers.get("access-control-allow-origin") == "*"

    def test_public_read_cors_export(self, client: TestClient):
        r = client.get("/api/v1/export/motions?format=json")
        assert r.headers.get("access-control-allow-origin") == "*"

    def test_public_read_cors_feeds(self, client: TestClient):
        r = client.get("/api/v1/feeds/popolo/people")
        assert r.headers.get("access-control-allow-origin") == "*"

    def test_preflight_options(self, client: TestClient):
        r = client.options("/api/v1/people/")
        assert r.status_code == 204
        assert r.headers.get("access-control-allow-origin") == "*"
        assert "GET" in r.headers.get("access-control-allow-methods", "")

    def test_private_endpoint_restricted_cors(self, client: TestClient):
        r = client.options("/api/v1/auth/login")
        assert r.headers.get("access-control-allow-origin") != "*" or r.status_code >= 400
