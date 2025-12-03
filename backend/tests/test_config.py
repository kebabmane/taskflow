"""Tests for application configuration."""

import os

import pytest


class TestConfig:
    """Tests for config module."""

    def test_settings_defaults(self):
        """Test that settings have correct defaults."""
        from taskflow.config import Settings

        settings = Settings()
        assert settings.aws_region == "us-east-1"
        # debug is set to True in conftest for testing
        assert settings.max_attachment_size_mb == 10
        assert settings.s3_presigned_url_expiration == 3600

    def test_allowed_attachment_types(self):
        """Test allowed attachment types property."""
        from taskflow.config import Settings

        settings = Settings()
        all_types = settings.allowed_attachment_types

        # Check images
        assert "image/jpeg" in all_types
        assert "image/png" in all_types
        assert "image/gif" in all_types
        assert "image/webp" in all_types

        # Check documents
        assert "application/pdf" in all_types
        assert "application/msword" in all_types

    def test_settings_cached(self):
        """Test that get_settings returns cached instance."""
        from taskflow.config import get_settings

        settings1 = get_settings()
        settings2 = get_settings()
        assert settings1 is settings2
