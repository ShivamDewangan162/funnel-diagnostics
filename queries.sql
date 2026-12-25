-- 1. Escalation Share & CSAT Impact by Issue Category (CTE + Window Function)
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

-- 2. Top Bot Drop-Off Drivers in Escalated Tickets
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

-- 3. Repeat Contacts per Booking (Window Function)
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
