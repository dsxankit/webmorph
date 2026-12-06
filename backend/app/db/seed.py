import random
from datetime import timedelta
from sqlalchemy.orm import Session

from app.db.database import SessionLocal, init_db
from app.db.models import (
    AuditLog,
    GatewayMetric,
    IncidentEvent,
    RefundRequest,
    Transaction,
    utc_now,
)

MERCHANTS = [
    "FreshKart Retail",
    "MetroMart Stores",
    "QuickRide Mobility",
    "CloudBite Foods",
    "UrbanStyle Apparel",
    "MedPlus Express",
]

GATEWAYS = ["UPI", "Card", "NetBanking", "Wallet"]

FAILURE_REASONS = {
    "UPI": [
        "UPI Gateway Timeout (504)",
        "NPCI Switch Unreachable",
        "VPA Verification Timeout",
        "Insufficient Balance",
    ],
    "Card": [
        "3DS Authentication Timeout",
        "Issuer Bank Declined",
        "Suspected Fraud Block",
    ],
    "NetBanking": [
        "Bank Portal Session Expired",
        "Bank Core Timeout",
    ],
    "Wallet": [
        "Wallet Token Expired",
        "Daily Limit Exceeded",
    ],
}


def seed_database(db: Session, force_reset: bool = False) -> dict:
    if force_reset:
        db.query(Transaction).delete()
        db.query(GatewayMetric).delete()
        db.query(IncidentEvent).delete()
        db.query(RefundRequest).delete()
        db.query(AuditLog).delete()
        db.commit()

    if db.query(Transaction).count() > 0:
        return {"seeded": False, "message": "Database already contains data."}

    rng = random.Random(42)
    now = utc_now()

    # 1. Seed 520 transactions across the last 24 hours
    # Deliberately create a dense UPI timeout spike in the last 2 hours for demos
    transactions: list[Transaction] = []
    for i in range(1, 521):
        is_recent_spike = i <= 65
        if is_recent_spike:
            minutes_ago = rng.randint(1, 115)
            gateway = "UPI" if rng.random() < 0.78 else rng.choice(GATEWAYS)
            status = "failed" if (gateway == "UPI" and rng.random() < 0.72) else "success"
            reason = (
                "UPI Gateway Timeout (504)"
                if status == "failed" and gateway == "UPI" and rng.random() < 0.65
                else (rng.choice(FAILURE_REASONS[gateway]) if status == "failed" else None)
            )
        else:
            minutes_ago = rng.randint(120, 1435)
            gateway = rng.choices(GATEWAYS, weights=[48, 28, 14, 10])[0]
            roll = rng.random()
            if roll < 0.87:
                status = "success"
                reason = None
            elif roll < 0.94:
                status = "failed"
                reason = rng.choice(FAILURE_REASONS[gateway])
            elif roll < 0.98:
                status = "pending"
                reason = None
            else:
                status = "refunded"
                reason = None

        transactions.append(
            Transaction(
                tx_ref=f"TXN-2026-{10000 + i}",
                merchant=rng.choice(MERCHANTS),
                gateway=gateway,
                amount=round(rng.uniform(149.0, 18500.0), 2),
                status=status,
                failure_reason=reason,
                customer_email=f"user{rng.randint(100, 999)}@example.com",
                created_at=now - timedelta(minutes=minutes_ago),
            )
        )
    db.add_all(transactions)

    # 2. Seed Gateway Health & Latency metrics (UPI visibly degraded)
    db.add_all(
        [
            GatewayMetric(
                gateway="UPI",
                status="degraded",
                uptime_pct=93.4,
                avg_latency_ms=2840,
                error_rate_pct=18.6,
                active_route="NPCI-Primary-IN-West",
                updated_at=now - timedelta(minutes=1),
            ),
            GatewayMetric(
                gateway="Card",
                status="healthy",
                uptime_pct=99.82,
                avg_latency_ms=310,
                error_rate_pct=1.4,
                active_route="Visa-Mastercard-Direct",
                updated_at=now - timedelta(minutes=1),
            ),
            GatewayMetric(
                gateway="NetBanking",
                status="healthy",
                uptime_pct=99.45,
                avg_latency_ms=640,
                error_rate_pct=2.8,
                active_route="Aggregator-BankSwitch-A",
                updated_at=now - timedelta(minutes=1),
            ),
            GatewayMetric(
                gateway="Wallet",
                status="healthy",
                uptime_pct=99.91,
                avg_latency_ms=220,
                error_rate_pct=0.9,
                active_route="Wallet-Core-Edge",
                updated_at=now - timedelta(minutes=1),
            ),
        ]
    )

    # 3. Seed Incident Timeline, Webhook Logs, Fraud Alerts, and Dispute Tickets
    events = [
        # Timeline events (linked to UPI failure investigation)
        IncidentEvent(
            event_type="timeline",
            severity="critical",
            gateway="UPI",
            title="UPI p95 latency breached 2,500ms threshold",
            details="NPCI-Primary-IN-West returning HTTP 504 timeouts on 18.6% of collect requests.",
            created_at=now - timedelta(minutes=14),
        ),
        IncidentEvent(
            event_type="timeline",
            severity="critical",
            gateway="UPI",
            title="Auto-retry queue backpressure warning",
            details="42 failed UPI transactions queued for manual inspection or bulk retry.",
            created_at=now - timedelta(minutes=27),
        ),
        IncidentEvent(
            event_type="timeline",
            severity="warning",
            gateway="UPI",
            title="Upstream bank switch packet drops detected",
            details="Intermittent TLS handshake resets observed between edge proxy and NPCI node.",
            created_at=now - timedelta(minutes=52),
        ),
        IncidentEvent(
            event_type="timeline",
            severity="info",
            gateway="Card",
            title="Scheduled Card 3DS certificate rotation completed",
            details="Zero downtime observed across Visa and Mastercard routes.",
            created_at=now - timedelta(hours=3),
        ),
        # Webhook logs
        IncidentEvent(
            event_type="webhook",
            severity="critical",
            gateway="UPI",
            title="POST /webhooks/upi-callback -> 504 Gateway Timeout",
            details="Retry 3/5 failed for FreshKart Retail order batch #882.",
            created_at=now - timedelta(minutes=9),
        ),
        IncidentEvent(
            event_type="webhook",
            severity="warning",
            gateway="UPI",
            title="POST /webhooks/payment-failed -> 429 Rate Limited",
            details="Downstream merchant endpoint throttled burst failure notifications.",
            created_at=now - timedelta(minutes=21),
        ),
        IncidentEvent(
            event_type="webhook",
            severity="info",
            gateway="Card",
            title="POST /webhooks/settlement-ready -> 200 OK",
            details="Daily Card settlement batch delivered in 142ms.",
            created_at=now - timedelta(minutes=44),
        ),
        # Fraud alerts
        IncidentEvent(
            event_type="fraud",
            severity="critical",
            gateway="Card",
            title="Velocity spike: 11 card attempts from single BIN",
            details="Blocked ₹48,900 across 3 merchant terminals within 4 minutes.",
            created_at=now - timedelta(minutes=18),
        ),
        IncidentEvent(
            event_type="fraud",
            severity="warning",
            gateway="UPI",
            title="Anomalous refund-to-purchase ratio on UrbanStyle",
            details="6 duplicate refund triggers flagged for manual review.",
            created_at=now - timedelta(hours=1, minutes=12),
        ),
        IncidentEvent(
            event_type="fraud",
            severity="warning",
            gateway="Wallet",
            title="Geo-mismatch login before high-value wallet debit",
            details="Transaction held pending step-up OTP confirmation.",
            created_at=now - timedelta(hours=2, minutes=5),
        ),
        # Dispute tickets
        IncidentEvent(
            event_type="dispute",
            severity="warning",
            gateway="UPI",
            title="DISP-401: Amount debited, order marked failed",
            details="Customer charged ₹2,450 at MetroMart Stores during UPI timeout window.",
            created_at=now - timedelta(minutes=34),
        ),
        IncidentEvent(
            event_type="dispute",
            severity="warning",
            gateway="Card",
            title="DISP-402: Duplicate swipe chargeback claim",
            details="QuickRide Mobility trip billed twice; ₹1,180 under review.",
            created_at=now - timedelta(hours=2, minutes=20),
        ),
        IncidentEvent(
            event_type="dispute",
            severity="info",
            gateway="NetBanking",
            title="DISP-403: Delayed merchant confirmation",
            details="Reconciliation pending bank T+1 settlement file.",
            created_at=now - timedelta(hours=4),
        ),
    ]
    db.add_all(events)

    # 4. Seed 12 Pending Customer Refunds (for Scenario 4 Accessible Refund Workflow)
    refund_customers = [
        ("Aarav Sharma", "UPI timeout debit reversal", 1499.0),
        ("Priya Nair", "Duplicate order charge", 2850.0),
        ("Rohan Verma", "Item out of stock after payment", 890.0),
        ("Sneha Kulkarni", "UPI timeout debit reversal", 4200.0),
        ("Vikram Patel", "Cancelled Express delivery", 640.0),
        ("Ananya Iyer", "Merchant partial fulfillment", 1950.0),
        ("Kabir Malhotra", "UPI timeout debit reversal", 3120.0),
        ("Meera Joshi", "Accidental double checkout", 760.0),
        ("Devansh Gupta", "Service outage credit", 1599.0),
        ("Neha Reddy", "UPI timeout debit reversal", 5400.0),
        ("Arjun Singh", "Returned apparel order", 2299.0),
        ("Kavya Menon", "Duplicate billing correction", 1120.0),
    ]
    refunds = [
        RefundRequest(
            refund_ref=f"RFD-90{i:02d}",
            tx_ref=f"TXN-2026-{10000 + i}",
            merchant=MERCHANTS[i % len(MERCHANTS)],
            customer_name=name,
            amount=amount,
            reason=reason,
            status="pending",
            created_at=now - timedelta(minutes=15 * i),
            updated_at=now - timedelta(minutes=15 * i),
        )
        for i, (name, reason, amount) in enumerate(refund_customers, start=1)
    ]
    db.add_all(refunds)

    # 5. Seed Initial Audit Trail entries
    db.add_all(
        [
            AuditLog(
                actor="system_monitor",
                action_type="alert_triggered",
                target="UPI",
                summary="Raised P1 degradation alert after UPI error rate crossed 15%.",
                created_at=now - timedelta(minutes=14),
            ),
            AuditLog(
                actor="finance_bot",
                action_type="settlement_batch",
                target="BATCH-2026-1206-AM",
                summary="Prepared morning settlement ledger (₹14.8L across 6 merchants).",
                created_at=now - timedelta(hours=2),
            ),
            AuditLog(
                actor="ops_lead@webmorph.io",
                action_type="policy_check",
                target="RefundQueue",
                summary="Verified daily refund auto-approval threshold at ₹10,000.",
                created_at=now - timedelta(hours=4),
            ),
        ]
    )

    db.commit()
    return {
        "seeded": True,
        "transactions": len(transactions),
        "gateways": 4,
        "events": len(events),
        "refunds": len(refunds),
    }


if __name__ == "__main__":
    init_db()
    with SessionLocal() as session:
        result = seed_database(session, force_reset=True)
        print("Seed complete:", result)