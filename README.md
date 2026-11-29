# Risk Limits Monitor

Automated daily risk control for a book of Nordic power futures: position limits, historical
Value at Risk, a red / amber / green report and alerts. It runs every weekday morning on
GitHub Actions and fails loudly when a limit is breached.

> **Note:** positions and limits are fictitious. Prices are real ENTSO-E day-ahead prices
> (December 2025 - November 2026).

## Controls

| Control | Rule |
|---|---|
| Net position per bidding zone (MW) | Absolute net position compared with the zone limit: a short is as risky as a long |
| Historical VaR 95 % 1 day (EUR) | Book VaR compared with the VaR limit |
| Missing limit | A position in a zone without a limit is flagged, never shown as green |

Status: green below 80 % of the limit, amber from 80 %, red above 100 %.
Limits live in `limites.yaml`, separate from the code, so they can be changed without
touching it.

## Latest report

| Scope | Control | Value | Limit | Use | Status |
|---|---|---|---|---|---|
| DK_1 | Net position (MW) | 45 | 50 | 90 % | AMBER |
| FI | Net position (MW) | -5 | 25 | 20 % | GREEN |
| NO_1 | Net position (MW) | 60 | none | - | NO LIMIT |
| NO_2 | Net position (MW) | 10 | 40 | 25 % | GREEN |
| SE_3 | Net position (MW) | 15 | 40 | 38 % | GREEN |
| SE_4 | Net position (MW) | -35 | 30 | 117 % | RED |
| BOOK | VaR 95 % 1 day (EUR) | 464,604 | 550,000 | 84 % | AMBER |

Two alerts require action: SE_4 breaches its limit, and NO_1 has no limit at all.

## Value at Risk

- Historical simulation over 335 daily scenarios.
- Futures exposure in MWh = MW x delivery hours (744 for Dec-26, 2,160 for Q1-27, 8,760 for Cal-27).
- Forward prices are not freely available, so they are proxied by the 30-day moving average
  of day-ahead prices: day-ahead prices move about 36 EUR/MWh per day in DK1, far more than
  a quarterly contract.
- Summing the VaR of each zone gives 1.7 million EUR, versus 465,000 EUR for the book: the
  long Danish and short SE4 positions largely offset each other. VaR is not additive, and
  this hedge only holds as long as the two zones stay correlated.

## Tests

Nine `pytest` tests check the business rules, including edge cases: a position exactly at
its limit is amber, not red; a short position is measured in absolute value; a zone without
a limit can never be green; offsetting positions give zero VaR; doubling a position doubles
its VaR.

## Automation

The GitHub Actions workflow runs on every push and every weekday at 06:37 UTC. It installs
the dependencies, runs the tests, produces the report (kept as a downloadable artifact) and
exits with an error when a red or no-limit alert is raised, which marks the run as failed
and triggers a notification.

## How to run

```
pip install -r requirements.txt
pytest
python rapport.py
```

## About

Former CME futures and options trader (2 years) and MSc Finance student at
Université des Antilles, available from February 2027 for roles in trading,
risk control or middle office in the Nordics.