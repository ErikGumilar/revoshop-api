import pytest

from revoshop.config import load_config


@pytest.fixture
def environment(monkeypatch):
    # Real environment variables win over .env, so these tests never read it.
    monkeypatch.setenv("DATABASE_URL", "postgresql://user:secret@db.example.com/shop")
    monkeypatch.setenv("SECRET_KEY", "from-the-environment")
    monkeypatch.setenv("FLASK_DEBUG", "0")
    return monkeypatch


def test_settings_come_from_the_environment(environment):
    config = load_config()
    assert config["SQLALCHEMY_DATABASE_URI"] == "postgresql://user:secret@db.example.com/shop"
    assert config["SECRET_KEY"] == "from-the-environment"
    assert config["DEBUG"] is False


def test_short_postgres_url_is_accepted(environment):
    """Some hosts write postgres://, which SQLAlchemy does not know."""
    environment.setenv("DATABASE_URL", "postgres://user:secret@db.example.com/shop")
    uri = load_config()["SQLALCHEMY_DATABASE_URI"]
    assert uri == "postgresql://user:secret@db.example.com/shop"


@pytest.mark.parametrize("name", ["DATABASE_URL", "SECRET_KEY"])
def test_missing_setting_is_named(environment, name):
    environment.setenv(name, "")
    with pytest.raises(RuntimeError, match=name):
        load_config()
