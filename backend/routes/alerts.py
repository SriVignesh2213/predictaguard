"""
PredictaGuard 2.0 — Alert routes

POST /alerts/trigger/{machine_id} → send Twilio SMS + Gmail SMTP
"""
import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from datetime import datetime, timezone

from fastapi import APIRouter

from backend.config import settings
from backend.store import store
from backend.models.schemas import AlertRequest, AlertRecord

router = APIRouter(prefix="/alerts", tags=["alerts"])


def _send_sms(machine_id: str, domain: str, failure_prob: float, rul_hours: float, risk_level: str) -> bool:
    """Send Twilio SMS alert. Returns True if sent, False if skipped."""
    if not settings.twilio_account_sid:
        return False
    try:
        from twilio.rest import Client
        client = Client(settings.twilio_account_sid, settings.twilio_auth_token)
        body = (
            f"PredictaGuard ALERT | Machine: {machine_id} | Domain: {domain} | "
            f"Failure: {failure_prob * 100:.1f}% | RUL: {rul_hours}hrs | "
            f"Risk: {risk_level} | Action: Schedule maintenance NOW"
        )
        client.messages.create(
            body=body,
            from_=settings.twilio_from_number,
            to=settings.alert_to_number,
        )
        return True
    except Exception as e:
        print(f"[ALERT] SMS failed: {e}")
        return False


def _send_email(machine_id: str, domain: str, failure_prob: float,
                rul_hours: float, risk_level: str, sensors: dict | None = None,
                anomaly_score: float = 0.0) -> bool:
    """Send Gmail SMTP alert. Returns True if sent, False if skipped."""
    if not settings.smtp_user:
        return False
    try:
        subject = f"[PredictaGuard] {risk_level} ALERT — {domain} | Machine {machine_id}"

        sensor_table = ""
        if sensors:
            sensor_lines = "\n".join(f"  {k:.<30s} {v}" for k, v in sensors.items())
            sensor_table = f"\nSensor Values:\n{sensor_lines}\n"

        # Estimated downtime cost
        domain_costs = {"screw": 12000, "spinning": 18000, "pharma": 35000}
        hourly_cost = domain_costs.get(domain, 12000)
        est_cost = hourly_cost * failure_prob * rul_hours

        body = f"""
═══════════════════════════════════════════════
  PredictaGuard 2.0 — MAINTENANCE ALERT
═══════════════════════════════════════════════

  Machine .............. {machine_id}
  Domain ............... {domain}
  Risk Level ........... {risk_level}
  Failure Probability .. {failure_prob * 100:.1f}%
  Anomaly Score ........ {anomaly_score:.4f}
  Remaining Useful Life  {rul_hours} hours
{sensor_table}
  Estimated Downtime Cost: ₹{est_cost:,.0f}

  Recommended Action:
  → Schedule immediate maintenance inspection
  → Review sensor trends for degradation pattern
  → Prepare replacement parts if RUL < 10 hours

═══════════════════════════════════════════════
  Sent by PredictaGuard 2.0 at {datetime.now(timezone.utc).isoformat()}
═══════════════════════════════════════════════
"""
        msg = MIMEMultipart()
        msg["From"] = settings.smtp_user
        msg["To"] = settings.alert_email
        msg["Subject"] = subject
        msg.attach(MIMEText(body, "plain"))

        with smtplib.SMTP(settings.smtp_host, settings.smtp_port) as server:
            server.starttls()
            server.login(settings.smtp_user, settings.smtp_pass)
            server.send_message(msg)
        return True
    except Exception as e:
        print(f"[ALERT] Email failed: {e}")
        return False


@router.post("/trigger/{machine_id}", response_model=AlertRecord)
def trigger_alert(machine_id: str, req: AlertRequest):
    """Send Twilio SMS + Gmail SMTP alert, then log to store."""
    # Gather latest prediction data
    fp_deque = store["failure_predictions"].get(machine_id)
    latest_fp = fp_deque[-1] if fp_deque else None

    failure_prob = req.failure_prob or (latest_fp["failure_prob"] if latest_fp else 0.0)
    rul_hours = req.rul_hours or (latest_fp["rul_hours"] if latest_fp else 999.0)
    risk_level = req.risk_level or (latest_fp["risk_level"] if latest_fp else "LOW")
    domain = req.domain

    # Grab latest sensor values
    sr_deque = store["sensor_readings"].get(machine_id)
    sensors = sr_deque[-1]["sensors"] if sr_deque else None

    # Anomaly score
    ae_deque = store["anomaly_events"].get(machine_id)
    anomaly_score = ae_deque[-1]["anomaly_score"] if ae_deque else 0.0

    sms_sent = _send_sms(machine_id, domain, failure_prob, rul_hours, risk_level)
    email_sent = _send_email(machine_id, domain, failure_prob, rul_hours, risk_level,
                             sensors, anomaly_score)

    ts = datetime.now(timezone.utc).isoformat()
    alert_type = "both" if sms_sent and email_sent else ("sms" if sms_sent else ("email" if email_sent else "log_only"))

    record = AlertRecord(
        machine_id=machine_id,
        domain=domain,
        alert_type=alert_type,
        failure_prob=failure_prob,
        rul_hours=rul_hours,
        risk_level=risk_level,
        timestamp=ts,
        sms_sent=sms_sent,
        email_sent=email_sent,
    )

    with store["_lock"]:
        store["alert_log"].append(record.model_dump())

    return record
