"""Unit tests for embedding service."""
import pytest
from unittest.mock import patch, MagicMock
from app.embeddings.embedding_service import EmbeddingService

def test_cosine_similarity_identical():
    svc = EmbeddingService('dummy')
    v = [1.0, 0.0, 0.0]
    assert abs(svc.cosine_similarity(v, v) - 1.0) < 1e-6

def test_cosine_similarity_orthogonal():
    svc = EmbeddingService('dummy')
    a, b = [1.0, 0.0], [0.0, 1.0]
    assert abs(svc.cosine_similarity(a, b)) < 1e-6