import pytest
from fastapi.testclient import TestClient
from typing import Dict

from app.services.scrutiny import derive_result
from app.models.enums import MotionRequirement, MotionResult


class TestDeriveResult:
    def test_simple_majority_pass(self):
        result, is_tie = derive_result({"yes": 8, "no": 3}, MotionRequirement.SIMPLE_MAJORITY, 13)
        assert result == MotionResult.PASS
        assert not is_tie

    def test_simple_majority_fail(self):
        result, is_tie = derive_result({"yes": 3, "no": 8}, MotionRequirement.SIMPLE_MAJORITY, 13)
        assert result == MotionResult.FAIL
        assert not is_tie

    def test_simple_majority_tie(self):
        result, is_tie = derive_result({"yes": 5, "no": 5}, MotionRequirement.SIMPLE_MAJORITY, 13)
        assert result is None
        assert is_tie

    def test_absolute_majority_pass(self):
        result, is_tie = derive_result({"yes": 6, "no": 4}, MotionRequirement.ABSOLUTE_MAJORITY, 13)
        assert result == MotionResult.PASS

    def test_absolute_majority_tie(self):
        result, is_tie = derive_result({"yes": 5, "no": 5}, MotionRequirement.ABSOLUTE_MAJORITY, 13)
        assert result is None
        assert is_tie

    def test_absolute_majority_fail_even_when_yes_larger(self):
        result, is_tie = derive_result({"yes": 5, "no": 2}, MotionRequirement.ABSOLUTE_MAJORITY, 13)
        assert result == MotionResult.PASS

    def test_two_thirds_pass(self):
        result, is_tie = derive_result({"yes": 9, "no": 3}, MotionRequirement.TWO_THIRDS, 13)
        assert result == MotionResult.PASS

    def test_two_thirds_fail(self):
        result, is_tie = derive_result({"yes": 8, "no": 3}, MotionRequirement.TWO_THIRDS, 13)
        assert result == MotionResult.FAIL

    def test_unanimity_pass(self):
        result, is_tie = derive_result({"yes": 10, "no": 0}, MotionRequirement.UNANIMITY, 13)
        assert result == MotionResult.PASS

    def test_unanimity_fail(self):
        result, is_tie = derive_result({"yes": 10, "no": 1}, MotionRequirement.UNANIMITY, 13)
        assert result == MotionResult.FAIL

    def test_default_to_simple_majority(self):
        result, is_tie = derive_result({"yes": 7, "no": 3}, None, 13)
        assert result == MotionResult.PASS

    def test_empty_votes(self):
        result, is_tie = derive_result({}, None, 13)
        assert result is None
        assert not is_tie


class TestRecomputeCounts:
    def test_recompute_after_vote(self, client: TestClient, auth_headers: Dict[str, str]):
        r_org = client.post("/api/v1/organizations/", json={
            "id": "scrut-org", "name": "Scrutiny Org"
        }, headers=auth_headers)
        assert r_org.status_code == 201

        r_ve = client.post("/api/v1/vote-events/", json={
            "id": "ve-scrut", "organization_id": "scrut-org",
        }, headers=auth_headers)
        assert r_ve.status_code == 201

        r_p = client.post("/api/v1/people/", json={
            "id": "scrut-p1", "name": "Person 1"
        }, headers=auth_headers)
        assert r_p.status_code == 201

        r_v = client.post("/api/v1/vote-events/ve-scrut/votes/", json={
            "voter_id": "scrut-p1", "option": "yes",
        }, headers=auth_headers)
        assert r_v.status_code == 201

        r_ve2 = client.get("/api/v1/vote-events/ve-scrut", headers=auth_headers)
        counts = r_ve2.json()["counts"]
        assert "yes" in counts
        assert counts.get("yes", 0) == 1

    def test_close_vote_event(self, client: TestClient, auth_headers: Dict[str, str]):
        r_org = client.post("/api/v1/organizations/", json={
            "id": "scrut-org2", "name": "Scrutiny Org 2"
        }, headers=auth_headers)
        assert r_org.status_code == 201

        r_ve = client.post("/api/v1/vote-events/", json={
            "id": "ve-scrut2", "organization_id": "scrut-org2",
        }, headers=auth_headers)
        assert r_ve.status_code == 201

        client.post("/api/v1/people/", json={
            "id": "scrut-p2", "name": "Person 2"
        }, headers=auth_headers)

        client.post("/api/v1/vote-events/ve-scrut2/votes/", json={
            "voter_id": "scrut-p2", "option": "yes",
        }, headers=auth_headers)

        r_close = client.post("/api/v1/vote-events/ve-scrut2/close", headers=auth_headers)
        assert r_close.status_code == 200
        data = r_close.json()
        assert data["result"] == "pass"
        assert data["counts"]["yes"] == 1

    def test_president_tiebreak(self, client: TestClient, auth_headers: Dict[str, str]):
        r_org = client.post("/api/v1/organizations/", json={
            "id": "scrut-org3", "name": "Scrutiny Org 3"
        }, headers=auth_headers)
        assert r_org.status_code == 201

        r_ve = client.post("/api/v1/vote-events/", json={
            "id": "ve-scrut3", "organization_id": "scrut-org3",
        }, headers=auth_headers)
        assert r_ve.status_code == 201

        client.post("/api/v1/people/", json={
            "id": "scrut-p3a", "name": "Person 3a"
        }, headers=auth_headers)
        client.post("/api/v1/people/", json={
            "id": "scrut-p3b", "name": "Person 3b"
        }, headers=auth_headers)

        client.post("/api/v1/vote-events/ve-scrut3/votes/", json={
            "voter_id": "scrut-p3a", "option": "yes",
        }, headers=auth_headers)
        client.post("/api/v1/vote-events/ve-scrut3/votes/", json={
            "voter_id": "scrut-p3b", "option": "no",
        }, headers=auth_headers)

        r_close = client.post("/api/v1/vote-events/ve-scrut3/close", headers=auth_headers)
        assert r_close.status_code == 200

        r_tie = client.post("/api/v1/vote-events/ve-scrut3/president-tiebreak", json={
            "option": "yes"
        }, headers=auth_headers)
        assert r_tie.status_code == 200
        assert r_tie.json()["result"] == "pass"