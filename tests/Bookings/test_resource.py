import pytest
from uuid import uuid4
from ai_lld_lab.booking.domain import Resource


def test_resource_creation():
    r = Resource(name="Massage Room", resource_type="spa", location="Floor 2")
    assert r.name == "Massage Room"
    assert r.resource_type == "spa"
    assert r.location == "Floor 2"
    assert r.is_active is True
    assert r.resource_id is not None


def test_resource_rejects_empty_name():
    with pytest.raises(ValueError, match="Resource name cannot be empty"):
        Resource(name="", resource_type="spa")


def test_resource_rejects_empty_type():
    with pytest.raises(ValueError, match="Resource type cannot be empty"):
        Resource(name="Room 1", resource_type="")


def test_resource_inactive():
    r = Resource(name="Room 1", resource_type="consultation", is_active=False)
    assert r.is_active is False
import pytest
from uuid import uuid4
from src.ai_lld_lab.booking.domain import Resource

def test_resource_creation():
    r = Resource(name="Massage Room", resource_type="spa", location="Floor 2")
    assert r.name == "Massage Room"
    assert r.resource_type == "spa"
    assert r.is_active is True

def test_resource_rejects_empty_name():
    with pytest.raises(ValueError, match="Resource name cannot be empty"):
        Resource(name="", resource_type="spa")
