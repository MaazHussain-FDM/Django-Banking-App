from banking_project import settings


def test_get_env_reads_secret_from_environment(monkeypatch):
    monkeypatch.setenv("DJANGO_SECRET_KEY", "test-secret")
    assert settings.get_env("DJANGO_SECRET_KEY") == "test-secret"


def test_get_env_list_parses_allowed_hosts(monkeypatch):
    monkeypatch.setenv("DJANGO_ALLOWED_HOSTS", "localhost,127.0.0.1, example.com ")
    hosts = settings.get_env_list("DJANGO_ALLOWED_HOSTS")
    assert hosts == ["localhost", "127.0.0.1", "example.com"]


def test_get_env_bool_parses_debug_flag(monkeypatch):
    monkeypatch.setenv("DJANGO_DEBUG", "false")
    assert settings.get_env_bool("DJANGO_DEBUG", True) is False


def test_login_url_is_configured():
    assert settings.LOGIN_URL == "/accounts/login/"
