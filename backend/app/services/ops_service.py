from collections import Counter, defaultdict
from datetime import timedelta
from sqlalchemy import desc
from sqlalchemy.orm import Session

from app.db.models import (
    AuditLog,
    GatewayMetric,
    IncidentEvent,
    RefundRequest,
    Transaction,
    utc_now,
)


def _log_audit(db: Session, action_type: str, target: str, summary: str, actor: str = "ops_lead@webmorph.io") -> AuditLog:
    entry = AuditLog(actor=actor, action_type=action_type, target=target, summary=summary)
    db.add(entry)
    db.flush()
    return entry


def get_dashboard_data(db: Session, gateway_filter: str | None = None) -> dict:
    tx_query = db.query(Transaction).order_by(desc(Transaction.created_at))
    if gateway_filter and gateway_filter.lower() != "all":
        tx_query = tx_query.filter(Transaction.gateway.ilike(gateway_filter))

    all_tx = tx_query.all()
    gateways = db.query(GatewayMetric).order_by(GatewayMetric.id).all()
    events = db.query(IncidentEvent).order_by(desc(IncidentEvent.created_at)).all()
    refunds = db.query(RefundRequest).order_by(RefundRequest.status.desc(), desc(RefundRequest.created_at)).all()
    audits = db.query(AuditLog).order_by(desc(AuditLog.created_at)).limit(12).all()

    total_count = len(all_tx)
    success_tx = [t for t in all_tx if t.status == "success"]
    failed_tx = [t for t in all_tx if t.status == "failed"]
    pending_tx = [t for t in all_tx if t.status == "pending"]

    total_revenue = round(sum(t.amount for t in success_tx), 2)
    failed_value = round(sum(t.amount for t in failed_tx), 2)
    success_rate = round((len(success_tx) / total_count * 100), 2) if total_count else 0.0
    failure_rate = round((len(failed_tx) / total_count * 100), 2) if total_count else 0.0

    # Hourly transaction volume buckets (last 8 intervals of 3 hours)
    now = utc_now()
    volume_series = []
    for bucket_idx in range(7, -1, -1):
        start = now - timedelta(hours=(bucket_idx + 1) * 3)
        end = now - timedelta(hours=bucket_idx * 3)
        bucket_tx = [t for t in all_tx if start <= t.created_at < end]
        volume_series.append(
            {
                "label": end.strftime("%H:%M"),
                "total": len(bucket_tx),
                "failed": sum(1 for t in bucket_tx if t.status == "failed"),
            }
        )

    # Root cause distribution for failed transactions
    cause_counts = Counter(t.failure_reason or "Unknown Error" for t in failed_tx)
    root_causes = [
        {
            "reason": reason,
            "count": count,
            "share_pct": round(count / len(failed_tx) * 100, 1) if failed_tx else 0.0,
        }
        for reason, count in cause_counts.most_common(6)
    ]

    # Settlement queue grouped by merchant
    merchant_totals: dict[str, dict] = defaultdict(lambda: {"gross": 0.0, "tx_count": 0, "failed": 0})
    for t in all_tx:
        if t.status == "success":
            merchant_totals[t.merchant]["gross"] += t.amount
        if t.status == "failed":
            merchant_totals[t.merchant]["failed"] += 1
        merchant_totals[t.merchant]["tx_count"] += 1

    settlement_queue = [
        {
            "merchant": merchant,
            "amount": round(stats["gross"] * 0.985, 2),  # net of 1.5% MDR
            "fee": round(stats["gross"] * 0.015, 2),
            "tx_count": stats["tx_count"],
            "status": "Ready for T+0" if stats["gross"] > 250000 else "Queued T+1",
        }
        for merchant, stats in sorted(merchant_totals.items(), key=lambda x: x[1]["gross"], reverse=True)
    ]

    merchant_performance = [
        {
            "merchant": merchant,
            "revenue": round(stats["gross"], 2),
            "tx_count": stats["tx_count"],
            "failure_rate": round(stats["failed"] / stats["tx_count"] * 100, 1) if stats["tx_count"] else 0.0,
        }
        for merchant, stats in sorted(merchant_totals.items(), key=lambda x: x[1]["gross"], reverse=True)
    ]

    degraded_gateways = [g for g in gateways if g.status != "healthy"]

    return {
        "active_filter": gateway_filter or "all",
        "revenue_kpi": {
            "gross_revenue": total_revenue,
            "at_risk_value": failed_value,
            "avg_ticket": round(total_revenue / len(success_tx), 2) if success_tx else 0.0,
            "delta_pct": -4.2 if degraded_gateways else 6.8,
        },
        "transaction_volume": {
            "total_24h": total_count,
            "pending_count": len(pending_tx),
            "series": volume_series,
        },
        "success_failure_rate": {
            "success_rate": success_rate,
            "failure_rate": failure_rate,
            "success_count": len(success_tx),
            "failed_count": len(failed_tx),
        },
        "gateway_health": [
            {
                "gateway": g.gateway,
                "status": g.status,
                "uptime_pct": g.uptime_pct,
                "error_rate_pct": g.error_rate_pct,
                "active_route": g.active_route,
            }
            for g in gateways
        ],
        "gateway_latency": [
            {
                "gateway": g.gateway,
                "avg_latency_ms": g.avg_latency_ms,
                "threshold_ms": 1000,
                "breached": g.avg_latency_ms > 1000,
            }
            for g in gateways
        ],
        "failed_tx_table": [
            {
                "id": t.id,
                "tx_ref": t.tx_ref,
                "merchant": t.merchant,
                "gateway": t.gateway,
                "amount": t.amount,
                "failure_reason": t.failure_reason,
                "customer_email": t.customer_email,
                "created_at": t.created_at.isoformat(),
            }
            for t in failed_tx[:25]
        ],
        "root_cause_chart": root_causes,
        "settlement_queue": settlement_queue,
        "refund_queue": [
            {
                "id": r.id,
                "refund_ref": r.refund_ref,
                "tx_ref": r.tx_ref,
                "merchant": r.merchant,
                "customer_name": r.customer_name,
                "amount": r.amount,
                "reason": r.reason,
                "status": r.status,
                "created_at": r.created_at.isoformat(),
            }
            for r in refunds
        ],
        "dispute_tickets": [
            {
                "id": e.id,
                "severity": e.severity,
                "gateway": e.gateway,
                "title": e.title,
                "details": e.details,
                "status": e.status,
                "created_at": e.created_at.isoformat(),
            }
            for e in events
            if e.event_type == "dispute"
        ],
        "fraud_alerts": [
            {
                "id": e.id,
                "severity": e.severity,
                "gateway": e.gateway,
                "title": e.title,
                "details": e.details,
                "created_at": e.created_at.isoformat(),
            }
            for e in events
            if e.event_type == "fraud"
        ],
        "webhook_logs": [
            {
                "id": e.id,
                "severity": e.severity,
                "gateway": e.gateway,
                "title": e.title,
                "details": e.details,
                "created_at": e.created_at.isoformat(),
            }
            for e in events
            if e.event_type == "webhook"
        ],
        "merchant_performance": merchant_performance,
        "event_timeline": [
            {
                "id": e.id,
                "severity": e.severity,
                "gateway": e.gateway,
                "title": e.title,
                "details": e.details,
                "created_at": e.created_at.isoformat(),
            }
            for e in events
            if e.event_type == "timeline"
        ],
        "audit_trail": [
            {
                "id": a.id,
                "actor": a.actor,
                "action_type": a.action_type,
                "target": a.target,
                "summary": a.summary,
                "created_at": a.created_at.isoformat(),
            }
            for a in audits
        ],
        "export_center": {
            "settlement_total": round(sum(item["amount"] for item in settlement_queue), 2),
            "pending_refunds_count": sum(1 for r in refunds if r.status == "pending"),
            "failed_tx_count": len(failed_tx),
            "ready_reports": [
                {"id": "cfo_settlement", "label": "CFO Daily Settlement Summary (CSV)"},
                {"id": "failed_transactions", "label": "Failed Transactions Root-Cause Dump (CSV)"},
                {"id": "audit_trail", "label": "Compliance Audit Log (JSON)"},
            ],
        },
        # Data for the 2 task-injected operational widgets
        "emergency_alert": {
            "active": len(degraded_gateways) > 0,
            "severity": "critical" if degraded_gateways else "info",
            "headline": (
                f"{degraded_gateways[0].gateway} Gateway Degraded — {degraded_gateways[0].error_rate_pct}% Error Rate"
                if degraded_gateways
                else "All Payment Gateways Operating Normally"
            ),
            "details": (
                f"Active route {degraded_gateways[0].active_route} averaging {degraded_gateways[0].avg_latency_ms}ms latency. Immediate failover recommended."
                if degraded_gateways
                else "No active P1/P2 incidents."
            ),
            "affected_gateway": degraded_gateways[0].gateway if degraded_gateways else None,
        },
        "resolution_panel": {
            "retryable_failed_count": len(failed_tx),
            "degraded_gateways": [g.gateway for g in degraded_gateways],
            "fallback_route_suggestion": "NPCI-Backup-IN-South",
        },
    }


def retry_failed_transactions(db: Session, gateway: str | None, tx_refs: list[str]) -> dict:
    query = db.query(Transaction).filter(Transaction.status == "failed")
    if tx_refs:
        query = query.filter(Transaction.tx_ref.in_(tx_refs))
    elif gateway and gateway.lower() != "all":
        query = query.filter(Transaction.gateway.ilike(gateway))

    targets = query.order_by(desc(Transaction.created_at)).limit(10).all()
    for tx in targets:
        tx.status = "success"
        tx.failure_reason = None

    audit = _log_audit(
        db,
        action_type="bulk_retry",
        target=gateway or "selected_tx",
        summary=f"Retried and recovered {len(targets)} failed transactions via simulated processor.",
    )
    db.commit()
    return {
        "status": "ok",
        "action_type": "bulk_retry",
        "message": f"Successfully recovered {len(targets)} failed transactions.",
        "affected_count": len(targets),
        "audit_id": audit.id,
    }


def trigger_gateway_failover(db: Session, gateway: str, fallback_route: str) -> dict:
    metric = db.query(GatewayMetric).filter(GatewayMetric.gateway.ilike(gateway)).first()
    if not metric:
        return {
            "status": "error",
            "action_type": "gateway_failover",
            "message": f"Gateway '{gateway}' not found.",
            "affected_count": 0,
        }

    previous_route = metric.active_route
    metric.active_route = fallback_route
    metric.status = "healthy"
    metric.avg_latency_ms = 340
    metric.error_rate_pct = 1.2
    metric.uptime_pct = 99.7
    metric.updated_at = utc_now()

    db.add(
        IncidentEvent(
            event_type="timeline",
            severity="info",
            gateway=metric.gateway,
            title=f"Failover completed: {previous_route} -> {fallback_route}",
            details="Traffic shifted to secondary switch; latency stabilized at 340ms.",
        )
    )
    audit = _log_audit(
        db,
        action_type="gateway_failover",
        target=metric.gateway,
        summary=f"Switched {metric.gateway} route from {previous_route} to {fallback_route}.",
    )
    db.commit()
    return {
        "status": "ok",
        "action_type": "gateway_failover",
        "message": f"{metric.gateway} failed over to {fallback_route}. Latency dropped to 340ms.",
        "affected_count": 1,
        "audit_id": audit.id,
    }


def process_refund(db: Session, refund_id: int, decision: str) -> dict:
    refund = db.query(RefundRequest).filter(RefundRequest.id == refund_id).first()
    if not refund:
        return {
            "status": "error",
            "action_type": "refund_decision",
            "message": f"Refund #{refund_id} not found.",
            "affected_count": 0,
        }

    refund.status = decision
    refund.updated_at = utc_now()

    if decision == "approved":
        tx = db.query(Transaction).filter(Transaction.tx_ref == refund.tx_ref).first()
        if tx:
            tx.status = "refunded"

    audit = _log_audit(
        db,
        action_type=f"refund_{decision}",
        target=refund.refund_ref,
        summary=f"Marked {refund.refund_ref} (₹{refund.amount:,.2f} for {refund.customer_name}) as {decision}.",
    )
    db.commit()
    return {
        "status": "ok",
        "action_type": f"refund_{decision}",
        "message": f"Refund {refund.refund_ref} marked as {decision}.",
        "affected_count": 1,
        "audit_id": audit.id,
    }


def escalate_incident(db: Session, gateway: str, severity: str, note: str) -> dict:
    event = IncidentEvent(
        event_type="timeline",
        severity="critical" if severity == "critical" else "warning",
        gateway=gateway,
        title=f"Incident escalated ({severity.upper()}) for {gateway}",
        details=note,
    )
    db.add(event)
    audit = _log_audit(
        db,
        action_type="escalate_incident",
        target=gateway,
        summary=f"Escalated {gateway} incident ({severity}): {note}",
    )
    db.commit()
    return {
        "status": "ok",
        "action_type": "escalate_incident",
        "message": f"Incident escalated for {gateway} and logged to timeline.",
        "affected_count": 1,
        "audit_id": audit.id,
    }


def export_report(db: Session, report_type: str, fmt: str) -> dict:
    dashboard = get_dashboard_data(db)
    if report_type == "cfo_settlement":
        rows = dashboard["settlement_queue"]
        csv_lines = ["merchant,net_settlement,fee,tx_count,status"] + [
            f"{r['merchant']},{r['amount']},{r['fee']},{r['tx_count']},{r['status']}" for r in rows
        ]
    elif report_type == "failed_transactions":
        rows = dashboard["failed_tx_table"]
        csv_lines = ["tx_ref,merchant,gateway,amount,failure_reason"] + [
            f"{r['tx_ref']},{r['merchant']},{r['gateway']},{r['amount']},{r['failure_reason']}" for r in rows
        ]
    else:
        rows = dashboard["audit_trail"]
        csv_lines = ["actor,action_type,target,summary,created_at"] + [
            f"{r['actor']},{r['action_type']},{r['target']},\"{r['summary']}\",{r['created_at']}" for r in rows
        ]

    audit = _log_audit(
        db,
        action_type="export_report",
        target=report_type,
        summary=f"Generated {report_type}.{fmt} report ({len(rows)} records).",
    )
    db.commit()
    return {
        "status": "ok",
        "action_type": "export_report",
        "message": f"Exported {report_type}.{fmt} ({len(rows)} rows).",
        "affected_count": len(rows),
        "audit_id": audit.id,
        "payload": {
            "filename": f"{report_type}.{fmt}",
            "content": "\n".join(csv_lines) if fmt == "csv" else rows,
        },
    }