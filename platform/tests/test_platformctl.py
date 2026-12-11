import sys
from pathlib import Path

import pytest
from jsonschema import ValidationError

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "scripts/platform"))

import platformctl as cli


@pytest.fixture
def descriptor():
    return cli.load_descriptor(
        ROOT / "platform/examples/demo-app.yaml"
    )


def test_valid_descriptor(descriptor):
    assert descriptor["metadata"]["name"] == "demo-app"


def test_small_profile(descriptor):
    values = cli.render_values(descriptor)
    assert values["resources"]["limits"]["cpu"] == "250m"
    assert values["resources"]["limits"]["memory"] == "512Mi"


@pytest.mark.parametrize("size,cpu", [
    ("small", "250m"),
    ("medium", "500m"),
    ("large", "750m"),
])
def test_resource_profiles(descriptor, size, cpu):
    descriptor["spec"]["size"] = size
    values = cli.render_values(descriptor)
    assert values["resources"]["limits"]["cpu"] == cpu


def test_nextjs_runtime(descriptor):
    values = cli.render_values(descriptor)
    assert values["probes"]["readiness"]["path"] == "/api/health"


def test_java_runtime(descriptor):
    descriptor["spec"]["type"] = "java"
    values = cli.render_values(descriptor)
    assert values["probes"]["readiness"]["path"] == (
        "/actuator/health/readiness"
    )


@pytest.mark.parametrize("field,value", [
    ("size", "unlimited"),
    ("type", "unknown"),
    ("port", 9999),
    ("productionEnabled", "yes"),
])
def test_invalid_spec(descriptor, tmp_path, field, value):
    descriptor["spec"][field] = value
    path = tmp_path / "platform.yaml"
    path.write_text(cli.yaml.safe_dump(descriptor))
    with pytest.raises(ValidationError):
        cli.load_descriptor(path)


def test_invalid_name(descriptor, tmp_path):
    descriptor["metadata"]["name"] = "../../prod"
    path = tmp_path / "platform.yaml"
    path.write_text(cli.yaml.safe_dump(descriptor))
    with pytest.raises(ValidationError):
        cli.load_descriptor(path)


def test_production_rejected(descriptor, tmp_path, monkeypatch):
    monkeypatch.setattr(cli, "APPLICATIONS", tmp_path)
    descriptor["spec"]["productionEnabled"] = True
    path = tmp_path / "platform.yaml"
    path.write_text(cli.yaml.safe_dump(descriptor))
    with pytest.raises(ValueError, match="approval"):
        cli.generate(path)


def test_existing_app_rejected(descriptor, tmp_path, monkeypatch):
    monkeypatch.setattr(cli, "APPLICATIONS", tmp_path)
    (tmp_path / "demo-app").mkdir()
    path = tmp_path / "platform.yaml"
    path.write_text(cli.yaml.safe_dump(descriptor))
    with pytest.raises(ValueError, match="already exists"):
        cli.generate(path)


@pytest.mark.parametrize("digest", [
    None, "", "latest", "sha256:invalid"
])
def test_invalid_digest(descriptor, tmp_path, monkeypatch, digest):
    monkeypatch.setattr(cli, "APPLICATIONS", tmp_path)
    path = tmp_path / "platform.yaml"
    path.write_text(cli.yaml.safe_dump(descriptor))
    with pytest.raises(ValueError, match="digest"):
        cli.generate(path, digest)
    assert not (tmp_path / "demo-app").exists()


def test_generate_success(descriptor, tmp_path, monkeypatch):
    monkeypatch.setattr(cli, "APPLICATIONS", tmp_path)
    path = tmp_path / "platform.yaml"
    path.write_text(cli.yaml.safe_dump(descriptor))
    digest = "sha256:" + "a" * 64
    cli.generate(path, digest)

    target = tmp_path / "demo-app"
    values = cli.load_yaml(target / "dev-values.yaml")
    discovery = cli.load_yaml(target / "platform.yaml")

    assert values["image"]["digest"] == digest
    assert discovery["productionEnabled"] is False
    assert (target / "descriptor.yaml").exists()
    assert not (target / "prod-values.yaml").exists()
