from __future__ import annotations
import random
from datetime import datetime
from ..common import event, time_at
from .metrics import ale, incident_cost


def financial_impact(count: int, rng: random.Random, start: datetime) -> list[dict]:
    rows = []
    for i in range(count):
        label = rng.choices(("benign", "suspicious", "malicious-simulated"), (.55, .30, .15))[0]
        response = round(rng.uniform(300, 18000), 2)
        recovery = round(rng.uniform(200, 30000), 2)
        downtime_hours = round(rng.uniform(.1, 48 if label != "benign" else 8), 2)
        hourly = round(rng.uniform(100, 2500), 2)
        downtime_cost = round(downtime_hours * hourly, 2)
        business_loss = round(rng.uniform(0, 55000 if label != "benign" else 5000), 2)
        total = incident_cost(response, recovery, downtime_cost, business_loss)
        rows.append(event(rng, "synthetic_economics", "financial_impact", label, {
            "response_cost_eur": response, "recovery_cost_eur": recovery,
            "downtime_hours": downtime_hours, "hourly_impact_eur": hourly,
            "downtime_cost_eur": downtime_cost, "business_loss_eur": business_loss,
            "incident_total_eur": total, "currency": "EUR",
        }, time_at(start, rng, i * 3600), f"impact-{i // 2:05d}"))
    return rows


def security_budget(count: int, rng: random.Random, start: datetime) -> list[dict]:
    rows = []
    for i in range(count):
        budget = round(rng.uniform(5000, 150000), 2)
        software = round(budget * rng.uniform(.15, .45), 2)
        staff = round(budget * rng.uniform(.2, .5), 2)
        hardware = round(budget * rng.uniform(.05, .25), 2)
        training = round(budget * rng.uniform(.02, .12), 2)
        maintenance = round(max(0, budget - software - staff - hardware - training), 2)
        rows.append(event(rng, "synthetic_economics", "security_budget", "benign", {
            "organization_id": f"org_{i % 3 + 1}", "annual_budget_eur": budget,
            "software_eur": software, "staff_eur": staff, "hardware_eur": hardware,
            "training_eur": training, "maintenance_eur": maintenance,
            "ale_before_eur": ale(round(rng.uniform(5000, 90000), 2), round(rng.uniform(.1, 3), 2)),
            "currency": "EUR",
        }, time_at(start, rng, i * 86400), f"budget-{i:05d}"))
    return rows


def business_continuity(count: int, rng: random.Random, start: datetime) -> list[dict]:
    rows = []
    for i in range(count):
        label = rng.choices(("benign", "suspicious", "malicious-simulated"), (.5, .32, .18))[0]
        downtime = round(rng.uniform(.1, 40 if label != "benign" else 3), 2)
        rto = round(rng.uniform(1, 24), 2)
        rows.append(event(rng, "synthetic_economics", "business_continuity", label, {
            "downtime_hours": downtime, "services_affected": rng.randint(1, 12),
            "delayed_transactions": rng.randint(0, 10000),
            "estimated_loss_eur": round(downtime * rng.uniform(100, 1800), 2),
            "rto_hours": rto, "rpo_minutes": rng.randint(5, 720),
            "rto_breached": int(downtime > rto), "currency": "EUR",
        }, time_at(start, rng, i * 7200), f"continuity-{i // 2:05d}"))
    return rows


def transactions(count: int, rng: random.Random, start: datetime) -> list[dict]:
    rows = []
    for i in range(count):
        label = rng.choices(("benign", "suspicious", "malicious-simulated"), (.92, .06, .02))[0]
        typical = round(rng.uniform(8, 500), 2)
        amount = round(typical * (rng.uniform(2, 15) if label != "benign" else rng.uniform(.3, 2)), 2)
        rows.append(event(rng, "synthetic_transaction", "transaction", label, {
            "amount_eur": amount, "customer_id": f"customer_{rng.randint(1, 500):04d}",
            "transactions_last_hour": rng.randint(1, 30 if label != "benign" else 5),
            "deviation_from_typical": round(amount / typical, 3),
            "risk_score": round(min(1, (amount / typical) / 15 + rng.random() * .15), 4),
            "merchant_category": rng.choice(("retail", "travel", "utilities", "digital_services")),
            "currency": "EUR",
        }, time_at(start, rng, i * 60), f"transaction-{i // 10:05d}"))
    return rows
