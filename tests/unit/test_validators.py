"""Tests for shared.utils.validators."""

import pytest

from shared.utils.validators import ValidationError, validate_consensus_input, validate_session_payload


class TestValidateSessionPayload:
    """Tests for validate_session_payload."""

    def test_valid_payload(self, sample_session_context):
        """Test that valid payload passes validation."""
        # Should not raise
        validate_session_payload(sample_session_context)

    def test_missing_session_hash(self, sample_session_context):
        """Test that missing session_hash raises error."""
        del sample_session_context["session_hash"]
        with pytest.raises(ValidationError, match="session_hash"):
            validate_session_payload(sample_session_context)

    def test_invalid_session_hash_too_short(self, sample_session_context):
        """Test that short session_hash raises error."""
        sample_session_context["session_hash"] = "abc"
        with pytest.raises(ValidationError, match="session_hash must be a string with length >= 6"):
            validate_session_payload(sample_session_context)

    def test_missing_metadata(self, sample_session_context):
        """Test that missing metadata raises error."""
        del sample_session_context["metadata"]
        with pytest.raises(ValidationError, match="metadata"):
            validate_session_payload(sample_session_context)

    def test_invalid_metadata_type(self, sample_session_context):
        """Test that non-dict metadata raises error."""
        sample_session_context["metadata"] = "not a dict"
        with pytest.raises(ValidationError, match="metadata.*must be dict"):
            validate_session_payload(sample_session_context)

    def test_missing_timestamp_in_metadata(self, sample_session_context):
        """Test that missing timestamp in metadata raises error."""
        del sample_session_context["metadata"]["timestamp"]
        with pytest.raises(ValidationError, match="timestamp"):
            validate_session_payload(sample_session_context)

    def test_missing_project_in_metadata(self, sample_session_context):
        """Test that missing project in metadata raises error."""
        del sample_session_context["metadata"]["project"]
        with pytest.raises(ValidationError, match="project"):
            validate_session_payload(sample_session_context)

    def test_missing_git(self, sample_session_context):
        """Test that missing git context raises error."""
        del sample_session_context["git"]
        with pytest.raises(ValidationError, match="git"):
            validate_session_payload(sample_session_context)

    def test_invalid_git_type(self, sample_session_context):
        """Test that non-dict git raises error."""
        sample_session_context["git"] = []
        with pytest.raises(ValidationError, match="git.*must be dict"):
            validate_session_payload(sample_session_context)

    def test_missing_files(self, sample_session_context):
        """Test that missing files raises error."""
        del sample_session_context["files"]
        with pytest.raises(ValidationError, match="files"):
            validate_session_payload(sample_session_context)

    def test_missing_environment(self, sample_session_context):
        """Test that missing environment raises error."""
        del sample_session_context["environment"]
        with pytest.raises(ValidationError, match="environment"):
            validate_session_payload(sample_session_context)


class TestValidateConsensusInput:
    """Tests for validate_consensus_input."""

    def test_valid_input(self):
        """Test that valid consensus input passes."""
        data = {"session_hashes": ["abc123", "def456"]}
        validate_consensus_input(data)

    def test_missing_session_hashes(self):
        """Test that missing session_hashes raises error."""
        with pytest.raises(ValidationError, match="session_hashes"):
            validate_consensus_input({})

    def test_empty_session_hashes_list(self):
        """Test that empty session_hashes raises error."""
        with pytest.raises(ValidationError, match="session_hashes must be a non-empty list"):
            validate_consensus_input({"session_hashes": []})

    def test_non_list_session_hashes(self):
        """Test that non-list session_hashes raises error."""
        with pytest.raises(ValidationError, match="session_hashes must be a non-empty list"):
            validate_consensus_input({"session_hashes": "not a list"})

    def test_non_string_in_session_hashes(self):
        """Test that non-string values in session_hashes raise error."""
        with pytest.raises(ValidationError, match="session_hashes.*must be string"):
            validate_consensus_input({"session_hashes": ["abc123", 123, "def456"]})
