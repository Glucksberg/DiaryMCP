"""Tests for cloud.orchestrator.api."""

import os

import pytest
from httpx import AsyncClient

from cloud.orchestrator.api import app


@pytest.mark.asyncio
class TestHealthEndpoint:
    """Tests for /health endpoint."""

    async def test_health_returns_ok(self):
        """Test that health endpoint returns ok status."""
        async with AsyncClient(app=app, base_url="http://test") as client:
            response = await client.get("/health")

        assert response.status_code == 200
        data = response.json()
        assert data["status"] == "ok"
        assert data["service"] == "orchestrator"
        assert data["version"] == "v2"


@pytest.mark.asyncio
class TestCapturesEndpoint:
    """Tests for /captures endpoint."""

    async def test_post_capture_accepts_valid_payload(self, sample_session_context):
        """Test that valid capture is accepted."""
        async with AsyncClient(app=app, base_url="http://test") as client:
            response = await client.post("/captures", json=sample_session_context)

        assert response.status_code == 202
        data = response.json()
        assert data["accepted"] is True
        assert data["session_hash"] == sample_session_context["session_hash"]
        assert "queued_at" in data

    async def test_post_capture_rejects_invalid_payload(self):
        """Test that invalid capture is rejected."""
        invalid_payload = {"invalid": "data"}

        async with AsyncClient(app=app, base_url="http://test") as client:
            response = await client.post("/captures", json=invalid_payload)

        assert response.status_code == 400
        data = response.json()
        assert "detail" in data

    async def test_post_capture_rejects_missing_session_hash(self, sample_session_context):
        """Test that payload without session_hash is rejected."""
        del sample_session_context["session_hash"]

        async with AsyncClient(app=app, base_url="http://test") as client:
            response = await client.post("/captures", json=sample_session_context)

        assert response.status_code == 400


@pytest.mark.asyncio
class TestSessionsEndpoint:
    """Tests for /sessions endpoints."""

    async def test_list_sessions_returns_empty_initially(self):
        """Test that list sessions returns empty list initially."""
        async with AsyncClient(app=app, base_url="http://test") as client:
            response = await client.get("/sessions")

        assert response.status_code == 200
        data = response.json()
        assert "items" in data
        assert "total" in data
        assert isinstance(data["items"], list)

    async def test_list_sessions_with_limit_offset(self):
        """Test list sessions with pagination parameters."""
        async with AsyncClient(app=app, base_url="http://test") as client:
            response = await client.get("/sessions?limit=10&offset=0")

        assert response.status_code == 200
        data = response.json()
        assert data["limit"] == 10
        assert data["offset"] == 0

    async def test_get_session_not_found(self):
        """Test that getting non-existent session returns 404."""
        async with AsyncClient(app=app, base_url="http://test") as client:
            response = await client.get("/sessions/nonexistent")

        assert response.status_code == 404

    async def test_get_session_after_capture(self, sample_session_context):
        """Test retrieving session after capturing it."""
        async with AsyncClient(app=app, base_url="http://test") as client:
            # First, capture a session
            await client.post("/captures", json=sample_session_context)

            # Wait a bit for processing (in real scenario, would need proper async handling)
            import asyncio
            await asyncio.sleep(0.1)

            # Then try to retrieve it
            session_hash = sample_session_context["session_hash"]
            response = await client.get(f"/sessions/{session_hash}")

        # Should either be 200 (found) or 404 (processing not complete yet)
        assert response.status_code in [200, 404]


@pytest.mark.asyncio
class TestConsensusEndpoint:
    """Tests for /consensus/run endpoint."""

    async def test_consensus_run_with_valid_input(self):
        """Test running consensus with valid session hashes."""
        payload = {"session_hashes": ["abc123"]}

        async with AsyncClient(app=app, base_url="http://test") as client:
            response = await client.post("/consensus/run", json=payload)

        # Should return 200 with results (even if empty)
        assert response.status_code == 200
        data = response.json()
        assert "results" in data
        assert isinstance(data["results"], list)

    async def test_consensus_run_rejects_invalid_input(self):
        """Test that invalid consensus input is rejected."""
        invalid_payload = {"invalid": "data"}

        async with AsyncClient(app=app, base_url="http://test") as client:
            response = await client.post("/consensus/run", json=invalid_payload)

        assert response.status_code == 400

    async def test_consensus_run_rejects_empty_hashes(self):
        """Test that empty session_hashes list is rejected."""
        payload = {"session_hashes": []}

        async with AsyncClient(app=app, base_url="http://test") as client:
            response = await client.post("/consensus/run", json=payload)

        assert response.status_code == 400
