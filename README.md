Customer Servicing Funnel & Drop-Off Diagnostics (SQL & Python)

End-to-end product analytics investigation of 12,000 airline post-sales customer support tickets and booking logs using SQL (CTEs, window functions, cohort segmentation) and Python to isolate human-agent escalation drivers and design self-service interventions.

Key Diagnostic Findings


Issue Category	Total Tickets	Human Escalations	Escalation Rate	Share of All Escalations	Avg CSAT
Refund Status & Timeline
	4,293	2,618	61.0%	48.4%	2.98
Flight Cancellation Request
	2,981	1,183	39.7%	21.9%	3.51
Date / Flight Rescheduling
	2,120	729	34.4%	13.5%	3.66
Name Correction / Medical Waiver
	587	512	87.2%	9.5%	2.32
Web Check-in & Seat Failure
	1,190	203	17.1%	3.8%	4.07
Baggage / Special Meal Add-on
	829	162	19.5%	3.0%	4.00

Key Diagnostic FindingsExport to Sheets

Top Bot Drop-Off Root Causes

1. Refund Status & Timeline (48.4% of total escalations): Driven by lack of live bank UTR visibility (20.3%) and ambiguous 5–7 business day SLA messaging (11.2%).
2. Flight Cancellation Penalty Shock (21.9% of total escalations): Saver-fare users attempting to cancel within 24 hours of departure drop out of self-service flows when hit with non-refundable fee rules without upfront breakdown.

Prioritized Product Interventions

1. Live Bank UTR & Stage-by-Stage Refund Tracker: Surface real-time ARN/UTR reference numbers and milestone timestamps inside the booking card to deflect status-check escalations.
2. Interactive Penalty & Refund Preview Calculator: Display transparent fee vs. statutory tax refund breakdowns before confirmation on <24h Saver cancellations.
3. Proactive Delay & Refund SLA Push Alerts: Trigger automated WhatsApp/App notifications at T+24h and T+72h post-cancellation to cut repeat ticket touches.
