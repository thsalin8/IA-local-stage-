import aiosmtplib
import json
from email.mime.multipart import MIMEMultipart
from email.mime.text import MIMEText
from jinja2 import Template
from backend.config import settings
from backend.models import Meeting

EMAIL_TEMPLATE = Template("""
<!DOCTYPE html>
<html lang="fr">
<head><meta charset="UTF-8"><style>
  body { font-family: Arial, sans-serif; max-width: 700px; margin: 0 auto; color: #333; }
  h1 { color: #1a5276; }
  h2 { color: #2874a6; border-bottom: 1px solid #eee; padding-bottom: 6px; }
  .action { background: #eaf4fb; padding: 8px 12px; margin: 6px 0; border-radius: 6px; }
  .footer { color: #999; font-size: 12px; margin-top: 30px; border-top: 1px solid #eee; padding-top: 10px; }
</style></head>
<body>
  <h1>Compte-rendu : {{ meeting.title }}</h1>
  <p>Bonjour,</p>
  <p>Le compte-rendu de <strong>{{ meeting.title }}</strong> par <strong>{{ meeting.organizer.full_name }}</strong> est disponible.</p>
  <h2>Résumé</h2>
  <p>{{ meeting.summary }}</p>
  {% if action_items %}
  <h2>Actions à réaliser</h2>
  {% for item in action_items %}
  <div class="action">
    <strong>{{ item.action }}</strong><br>
    {{ item.responsable }} | {{ item.deadline }}
  </div>
  {% endfor %}
  {% endif %}
  {% if decisions %}
  <h2>Décisions prises</h2>
  <ul>{% for d in decisions %}<li>{{ d }}</li>{% endfor %}</ul>
  {% endif %}
  <div class="footer">Message généré automatiquement.</div>
</body>
</html>
""")

async def send_meeting_notification(meeting: Meeting):
    if not meeting.recipients:
        return
    action_items = json.loads(meeting.action_items or "[]")
    decisions = json.loads(meeting.decisions or "[]")
    html_body = EMAIL_TEMPLATE.render(meeting=meeting, action_items=action_items, decisions=decisions)
    msg = MIMEMultipart("alternative")
    msg["Subject"] = f"[Compte-rendu] {meeting.title}"
    msg["From"] = settings.SMTP_FROM
    msg["To"] = ", ".join(r.email for r in meeting.recipients)
    msg.attach(MIMEText(html_body, "html", "utf-8"))
    await aiosmtplib.send(
        msg,
        hostname=settings.SMTP_HOST,
        port=settings.SMTP_PORT,
        username=settings.SMTP_USER or None,
        password=settings.SMTP_PASSWORD or None,
        use_tls=settings.SMTP_TLS,
    )
