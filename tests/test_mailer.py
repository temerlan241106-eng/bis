"""Отправка писем через Gmail SMTP. SMTP подменяется, наружу ничего не уходит."""
import smtplib

import pytest

import mailer

SMTP = {"MAIL_USERNAME": "bot@gmail.com", "MAIL_PASSWORD": "app-password",
        "MAIL_SENDER_NAME": "FitnessIT KBTU", "MAIL_SERVER": "smtp.gmail.com", "MAIL_PORT": 587}


class FakeSMTP:
    sent = []
    fail = False

    def __init__(self, host, port, timeout=None):
        self.host = host

    def __enter__(self):
        return self

    def __exit__(self, *exc):
        return False

    def starttls(self, context=None):
        pass

    def login(self, user, password):
        if FakeSMTP.fail:
            raise smtplib.SMTPAuthenticationError(535, b"Username and Password not accepted")

    def send_message(self, msg):
        FakeSMTP.sent.append(msg)


@pytest.fixture(autouse=True)
def fake_smtp(monkeypatch):
    FakeSMTP.sent, FakeSMTP.fail = [], False
    monkeypatch.setattr(mailer.smtplib, "SMTP", FakeSMTP)


def test_sends_via_gmail(app):
    with app.app_context():
        assert mailer.deliver(SMTP, "neo@kbtu.kz", "482915 — код", "текст", "<b>html</b>")
    msg = FakeSMTP.sent[0]
    assert msg["To"] == "neo@kbtu.kz" and msg["Subject"] == "482915 — код"
    assert "bot@gmail.com" in msg["From"] and "FitnessIT KBTU" in msg["From"]


def test_returns_false_when_gmail_rejects(app):
    FakeSMTP.fail = True
    with app.app_context():
        assert mailer.deliver(SMTP, "neo@kbtu.kz", "Тема", "текст", "<b>html</b>") is False
    assert not FakeSMTP.sent


def test_describe(app):
    with app.app_context():
        app.config.update(MAIL_USERNAME="", MAIL_PASSWORD="")
        assert "не настроена" in mailer.describe() and not mailer.configured()
        app.config.update(MAIL_USERNAME="bot@gmail.com", MAIL_PASSWORD="x")
        assert mailer.describe() == "Gmail (bot@gmail.com)" and mailer.configured()
