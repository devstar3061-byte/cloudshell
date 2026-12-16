---
type: Policy
title: "TheLook Operations, Returns & Distribution Center Fulfillment Rules"
description: "Canonical BigQuery join paths, item return-rate denominators, and dock-to-carrier dispatch duration formulas for TheLook E-Commerce fulfillment analytics."
status: stable
verified: human-reviewed
tags:
  - operations
  - returns
  - distribution-centers
  - sla
  - fulfillment
---

# TheLook Operations, Returns & Distribution Center Fulfillment Rules

## 1. Distribution Center Join Path (Mandatory)

**Critical Schema Pitfall:** `order_items` and `orders` do NOT store `distribution_center_id`. To attribute order lines, returns, or shipping times to a fulfillment hub, you MUST join through `products`:

```sql
`bigquery-public-data.thelook_ecommerce.order_items` AS oi
JOIN `bigquery-public-data.thelook_ecommerce.products` AS p
  ON oi.product_id = p.id
JOIN `bigquery-public-data.thelook_ecommerce.distribution_centers` AS dc
  ON p.distribution_center_id = dc.id
```

TheLook operates 10 U.S. distribution centers: `Memphis TN`, `Chicago IL`, `Houston TX`, `Los Angeles CA`, `New Orleans LA`, `Port Authority of New York/New Jersey NY/NJ`, `Philadelphia PA`, `Mobile AL`, `Charleston SC`, and `Savannah GA`.

## 2. Canonical Item Return Rate %

Always calculate return rates across **all** `order_items` created in the UTC calendar year (do NOT filter out `Shipped`, `Processing`, or `Cancelled` from the denominator):

```sql
ROUND(SAFE_DIVIDE(COUNTIF(oi.status = 'Returned'), COUNT(*)) * 100, 2) AS return_rate_pct
```

### Certified SQL: Category Return Rate & Completed Margin

```sql
SELECT
  p.category,
  COUNT(*) AS total_items,
  COUNTIF(oi.status = 'Returned') AS returned_items,
  ROUND(SAFE_DIVIDE(COUNTIF(oi.status = 'Returned'), COUNT(*)) * 100, 2) AS return_rate_pct,
  ROUND(SUM(IF(oi.status = 'Complete', oi.sale_price, 0)), 2) AS completed_net_revenue,
  ROUND(SAFE_DIVIDE(
    SUM(IF(oi.status = 'Complete', oi.sale_price - p.cost, 0)),
    SUM(IF(oi.status = 'Complete', oi.sale_price, 0))
  ) * 100, 2) AS completed_gross_margin_pct
FROM `bigquery-public-data.thelook_ecommerce.order_items` AS oi
JOIN `bigquery-public-data.thelook_ecommerce.products` AS p
  ON oi.product_id = p.id
WHERE oi.created_at >= TIMESTAMP('2024-01-01 00:00:00 UTC')
  AND oi.created_at < TIMESTAMP('2025-01-01 00:00:00 UTC')
GROUP BY p.category
ORDER BY return_rate_pct DESC, returned_items DESC;
```

## 3. Canonical Dock-to-Carrier Dispatch Duration (Hours)

**Precision Pitfall:** Never use `TIMESTAMP_DIFF(oi.shipped_at, oi.created_at, HOUR)` directly because BigQuery truncates whole hours downward. Always compute fractional hours using `MINUTE / 60.0` over rows where both timestamps are non-null:

```sql
ROUND(AVG(IF(oi.shipped_at IS NOT NULL AND oi.created_at IS NOT NULL,
  TIMESTAMP_DIFF(oi.shipped_at, oi.created_at, MINUTE) / 60.0, NULL)), 2) AS avg_hours_to_ship
```

### Certified SQL: Distribution Center Returns & Outbound Dispatch SLA

```sql
SELECT
  dc.id AS dc_id,
  dc.name AS dc_name,
  COUNT(*) AS total_items,
  COUNTIF(oi.status = 'Returned') AS returned_items,
  ROUND(SAFE_DIVIDE(COUNTIF(oi.status = 'Returned'), COUNT(*)) * 100, 2) AS return_rate_pct,
  ROUND(AVG(IF(oi.shipped_at IS NOT NULL AND oi.created_at IS NOT NULL,
    TIMESTAMP_DIFF(oi.shipped_at, oi.created_at, MINUTE) / 60.0, NULL)), 2) AS avg_hours_to_ship
FROM `bigquery-public-data.thelook_ecommerce.order_items` AS oi
JOIN `bigquery-public-data.thelook_ecommerce.products` AS p
  ON oi.product_id = p.id
JOIN `bigquery-public-data.thelook_ecommerce.distribution_centers` AS dc
  ON p.distribution_center_id = dc.id
WHERE oi.created_at >= TIMESTAMP('2024-01-01 00:00:00 UTC')
  AND oi.created_at < TIMESTAMP('2025-01-01 00:00:00 UTC')
GROUP BY dc.id, dc.name
ORDER BY returned_items DESC, return_rate_pct DESC;
```

## 4. Policy Threshold & Citation Boundary

Operational SQL formulas and table relationships live in this Knowledge Catalog Context Set. Binding compliance thresholds (category QC audit triggers, hub return-rate audit thresholds, outbound dispatch hour caps, restocking fees, and escalation deadlines) live in the 3 policy PDFs indexed in Agent Retrieval (`thelook-hackathon-policies`). Always query Agent Retrieval and cite the exact document title, Clause ID, and page number before declaring any breach or recommending corrective action.
