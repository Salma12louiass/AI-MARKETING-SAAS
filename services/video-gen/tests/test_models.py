"""
Tests pour les modèles Pydantic
"""

import pytest
from app.models.requests import VideoGenerationRequest, VideoModel, AspectRatio


class TestVideoGenerationRequest:
    """Tests pour VideoGenerationRequest"""

    def test_valid_request(self):
        """Test une requête valide"""
        request = VideoGenerationRequest(
            prompt="A beautiful sunset over mountains",
            model=VideoModel.ZOOMSCOPE_SMALL,
            duration=4
        )
        assert request.prompt == "A beautiful sunset over mountains"
        assert request.model == VideoModel.ZOOMSCOPE_SMALL
        assert request.duration == 4

    def test_prompt_too_short(self):
        """Test prompt trop court"""
        with pytest.raises(Exception):
            VideoGenerationRequest(
                prompt="Short",  # < 10 caractères
                model=VideoModel.ZOOMSCOPE_SMALL
            )

    def test_duration_too_long(self):
        """Test durée trop longue"""
        with pytest.raises(Exception):
            VideoGenerationRequest(
                prompt="Valid prompt for testing",
                model=VideoModel.ZOOMSCOPE_SMALL,
                duration=20  # > 16
            )

    def test_default_values(self):
        """Test les valeurs par défaut"""
        request = VideoGenerationRequest(
            prompt="A valid prompt for testing default values"
        )
        assert request.model == VideoModel.ZOOMSCOPE_SMALL
        assert request.duration == 4
        assert request.fps == 8
        assert request.aspect_ratio == AspectRatio.PORTRAIT
