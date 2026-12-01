"""Отправка писем через Gmail SMTP. Без настроек письмо печатается в консоль."""
import smtplib
import ssl
import sys
from email.message import EmailMessage
from email.utils import formataddr

from flask import current_app, render_template

outbox = []  # в тестах сюда складываются «отправленные» письма


def _safe_stdout():
    """Консоль Windows может не уметь печатать кириллицу/эмодзи — не падаем из-за этого."""
    try:
        sys.stdout.reconfigure(errors="replace")
    except (AttributeError, ValueError):
        pass


def configured():
    cfg = current_app.config
    return bool(cfg.get("MAIL_USERNAME") and cfg.get("MAIL_PASSWORD"))


def describe():
    """Для консоли при запуске: куда уходят письма."""
    cfg = current_app.config
    if not configured():
        return "не настроена — письма печатаются здесь, в консоли"
    return f"Gmail ({cfg['MAIL_USERNAME']})"


def send(to, subject, template, **ctx):
    """Отправляет письмо из шаблона templates/email/<template>.html (+ .txt). Возвращает True/False."""
    cfg = current_app.config
    html = render_template(f"email/{template}.html", **ctx)
    text = render_template(f"email/{template}.txt", **ctx)

    if cfg.get("TESTING"):
        outbox.append({"to": to, "subject": subject, "text": text, "html": html})
        return True

    if not configured():
        _safe_stdout()
        print("\n" + "=" * 60)
        print(f"✉  Почта не настроена (MAIL_USERNAME/MAIL_PASSWORD в .env). Письмо для {to}:")
        print(f"   {subject}\n{text}")
        print("=" * 60 + "\n")
        return False

    return deliver(cfg, to, subject, text, html)


def deliver(cfg, to, subject, text, html):
    """Отправляет через SMTP. True, если сервер принял письмо; при ошибке пишет причину в лог."""
    try:
        _send_smtp(cfg, to, subject, text, html)
        return True
    except (smtplib.SMTPException, OSError) as e:
        current_app.logger.error("Не удалось отправить письмо на %s: %s", to, e)
        return False


def _send_smtp(cfg, to, subject, text, html):
    msg = EmailMessage()
    msg["Subject"] = subject
    msg["From"] = formataddr((cfg.get("MAIL_SENDER_NAME") or "FitnessIT KBTU", cfg["MAIL_USERNAME"]))
    msg["To"] = to
    msg.set_content(text)
    msg.add_alternative(html, subtype="html")

    server = cfg.get("MAIL_SERVER") or "smtp.gmail.com"
    port = int(cfg.get("MAIL_PORT") or 587)
    if port == 465:
        with smtplib.SMTP_SSL(server, port, timeout=20, context=ssl.create_default_context()) as s:
            s.login(cfg["MAIL_USERNAME"], cfg["MAIL_PASSWORD"])
            s.send_message(msg)
    else:
        with smtplib.SMTP(server, port, timeout=20) as s:
            s.starttls(context=ssl.create_default_context())
            s.login(cfg["MAIL_USERNAME"], cfg["MAIL_PASSWORD"])
            s.send_message(msg)
