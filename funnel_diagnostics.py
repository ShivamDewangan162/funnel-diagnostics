import sqlite3
import random
import pandas as pd
import numpy as np
from datetime import datetime, timedelta

np.random.seed(42)
random.seed(42)

def generate_dataset(n_tickets=12000):
    issue_types = [
        "Refund Status & Timeline",
        "Flight Cancellation Request",
        "Date / Flight Rescheduling",
        "Web Check-in & Seat Failure",
        "Baggage / Special Meal Add-on",
        "Name Correction / Medical Waiver"
    ]
    weights = [0.36, 0.24, 0.18, 0.10, 0.07, 0.05]
    channels = ["Self-Service Bot", "App Help Center", "Direct Call Escalation"]
    fare_classes = ["Saver", "Flexi", "Corporate"]

    rows = []
    base_date = datetime(2026, 9, 1)

    for i in range(1, n_tickets + 1):
        booking_id = f"BKG{100000 + random.randint(1, 8800)}"
        issue = np.random.choice(issue_types, p=weights)
        fare = np.random.choice(fare_classes, p=[0.62, 0.28, 0.10])
        created_at = base_date + timedelta(minutes=random.randint(0, 90 * 24 * 60))
        hours_to_dep = random.choice([2, 6, 14, 36, 72, 168, 360])

        # Realistic self-service containment vs. human escalation logic
        if issue == "Refund Status & Timeline":
            entry_channel = np.random.choice(channels, p=[0.65, 0.25, 0.10])
            escalated_to_human = 1 if (entry_channel == "Direct Call Escalation" or random.random() < 0.58) else 0
            bot_dropoff_step = np.random.choice(["None", "No Live Bank UTR Shown", "Confusing 5-7 Day SLA"], p=[0.35, 0.42, 0.23])
        elif issue == "Flight Cancellation Request":
            entry_channel = np.random.choice(channels, p=[0.55, 0.30, 0.15])
            escalated_to_human = 1 if (hours_to_dep < 24 and fare == "Saver" and random.random() < 0.65) or random.random() < 0.28 else 0
            bot_dropoff_step = "Penalty Shock (<24h Saver)" if escalated_to_human else "None"
        elif issue == "Date / Flight Rescheduling":
            entry_channel = np.random.choice(channels, p=[0.50, 0.30, 0.20])
            escalated_to_human = 1 if random.random() < 0.34 else 0
            bot_dropoff_step = "Fare Difference Unclear" if escalated_to_human else "None"
        elif issue == "Name Correction / Medical Waiver":
            entry_channel = np.random.choice(channels, p=[0.30, 0.20, 0.50])
            escalated_to_human = 1 if random.random() < 0.88 else 0
            bot_dropoff_step = "Document Upload Required" if escalated_to_human else "None"
        else:
            entry_channel = np.random.choice(channels, p=[0.60, 0.30, 0.10])
            escalated_to_human = 1 if random.random() < 0.18 else 0
            bot_dropoff_step = "UI Validation Error" if escalated_to_human else "None"

        resolution_mins = random.randint(18, 65) if escalated_to_human else random.randint(1, 5)
        csat = random.choice([1, 2, 3]) if escalated_to_human else random.choice([4, 5])

        rows.append({
            "ticket_id": f"TKT{200000 + i}",
            "booking_id": booking_id,
            "created_at": created_at.strftime("%Y-%m-%d %H:%M:%S"),
            "issue_category": issue,
            "fare_class": fare,
            "hours_to_departure": hours_to_dep,
            "entry_channel": entry_channel,
            "escalated_to_human": escalated_to_human,
            "bot_dropoff_step": bot_dropoff_step,
            "resolution_mins": resolution_mins,
            "csat_score": csat
        })

    df = pd.DataFrame(rows)
    df.to_csv("airline_servicing_tickets.csv", index=False)
    return df

def run_sql_diagnostics(df):
    conn = sqlite3.connect(":memory:")
    df.to_sql("tickets", conn, index=False, if_exists="replace")

    print("\n================ 1. ESCALATION SHARE BY ISSUE CATEGORY (CTE + WINDOW) ================")
    q1 = """
    WITH category_stats AS (
        SELECT
            issue_category,
            COUNT(*) AS total_tickets,
            SUM(escalated_to_human) AS human_escalations,
            ROUND(AVG(escalated_to_human) * 100.0, 1) AS escalation_rate_pct,
            ROUND(AVG(resolution_mins), 1) AS avg_resolution_mins,
            ROUND(AVG(csat_score), 2) AS avg_csat
        FROM tickets
        GROUP BY issue_category
    )
    SELECT
        issue_category,
        total_tickets,
        human_escalations,
        escalation_rate_pct,
        ROUND(human_escalations * 100.0 / SUM(human_escalations) OVER (), 1) AS share_of_all_escalations_pct,
        avg_resolution_mins,
        avg_csat
    FROM category_stats
    ORDER BY human_escalations DESC;
    """
    df_q1 = pd.read_sql_query(q1, conn)
    print(df_q1.to_string(index=False))

    print("\n================ 2. TOP BOT DROP-OFF DRIVERS IN ESCALATED TICKETS ================")
    q2 = """
    SELECT
        issue_category,
        bot_dropoff_step,
        COUNT(*) AS escalated_count,
        ROUND(COUNT(*) * 100.0 / (SELECT SUM(escalated_to_human) FROM tickets), 1) AS pct_of_total_escalations
    FROM tickets
    WHERE escalated_to_human = 1 AND bot_dropoff_step != 'None'
    GROUP BY issue_category, bot_dropoff_step
    ORDER BY escalated_count DESC
    LIMIT 6;
    """
    df_q2 = pd.read_sql_query(q2, conn)
    print(df_q2.to_string(index=False))

    print("\n================ 3. REPEAT CONTACTS PER BOOKING (WINDOW FUNCTION) ================")
    q3 = """
    WITH booking_touches AS (
        SELECT
            booking_id,
            issue_category,
            COUNT(*) OVER (PARTITION BY booking_id) AS touches_per_booking
        FROM tickets
    )
    SELECT
        issue_category,
        COUNT(*) AS total_tickets,
        SUM(CASE WHEN touches_per_booking >= 2 THEN 1 ELSE 0 END) AS repeat_contact_tickets,
        ROUND(SUM(CASE WHEN touches_per_booking >= 2 THEN 1 ELSE 0 END) * 100.0 / COUNT(*), 1) AS repeat_contact_rate_pct
    FROM booking_touches
    GROUP BY issue_category
    ORDER BY repeat_contact_rate_pct DESC;
    """
    df_q3 = pd.read_sql_query(q3, conn)
    print(df_q3.to_string(index=False))

if __name__ == "__main__":
    df = generate_dataset(12000)
    print(f"Generated {len(df):,} post-sales servicing tickets -> airline_servicing_tickets.csv")
    run_sql_diagnostics(df)
