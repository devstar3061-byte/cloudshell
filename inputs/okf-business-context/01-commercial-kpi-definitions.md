---
type: Metric
title: "TheLook Commercial KPI Definitions & Revenue Recognition"
description: "Canonical BigQuery definitions for Net Revenue, Gross Margin, VIP Completed Spend, and Traffic Source Attribution on bigquery-public-data.thelook_ecommerce."
status: stable
verified: human-reviewed
tags:
  - commercial
  - kpi
  - revenue
  - gross-margin
  - vip
---

# TheLook Commercial KPI Definitions & Revenue Recognition

## 1. Authoritative Data Sources

All commercial analytics MUST read from the public BigQuery dataset `bigquery-public-data.thelook_ecommerce` in read-only mode:

- `bigquery-public-data.thelook_ecommerce.order_items` (line-item fact table: `id`, `order_id`, `user_id`, `product_id`, `status`, `created_at`, `shipped_at`, `delivered_at`, `returned_at`, `sale_price`)
- `bigquery-public-data.thelook_ecommerce.orders` (order header table: `order_id`, `user_id`, `status`, `gender`, `created_at`, `num_of_item`)
- `bigquery-public-data.thelook_ecommerce.products` (product dimension: `id`, `cost`, `category`, `name`, `brand`, `retail_price`, `department`, `sku`, `distribution_center_id`)
- `bigquery-public-data.thelook_ecommerce.users` (customer dimension: `id`, `state`, `city`, `country`, `traffic_source`, `created_at`)

## 2. Mandatory Reporting Window Standard (UTC Half-Open Bounds)

Always filter calendar-year analytics using half-open UTC boundaries on `order_items.created_at`:

```sql
WHERE oi.created_at >= TIMESTAMP('2024-01-01 00:00:00 UTC')
  AND oi.created_at < TIMESTAMP('2025-01-01 00:00:00 UTC')
```

Never use local timezones or `BETWEEN '2024-01-01' AND '2024-12-31'` (which truncates December 31 timestamps).

## 3. Recognized Net Revenue & Gross Margin %

**Critical Accounting Pitfall:** `order_items.status` contains five distinct values: `Complete`, `Shipped`, `Processing`, `Cancelled`, and `Returned`. Summing `sale_price` across all statuses inflates 2024 sales nearly 4x (to over $1.56M). Only `status = 'Complete'` counts as recognized Net Revenue.

- **Net Revenue:** `ROUND(SUM(oi.sale_price), 2)` where `oi.status = 'Complete'`
- **Total COGS:** `ROUND(SUM(p.cost), 2)` joined on `oi.product_id = p.id` where `oi.status = 'Complete'`
- **Gross Profit:** `ROUND(SUM(oi.sale_price - p.cost), 2)` where `oi.status = 'Complete'`
- **Gross Margin %:** `ROUND(SAFE_DIVIDE(SUM(oi.sale_price - p.cost), SUM(oi.sale_price)) * 100, 2)` where `oi.status = 'Complete'`

### Certified SQL: Full-Year Net Revenue & Gross Margin

```sql
SELECT
  COUNT(*) AS completed_items,
  COUNT(DISTINCT oi.order_id) AS completed_orders,
  ROUND(SUM(oi.sale_price), 2) AS net_revenue,
  ROUND(SUM(p.cost), 2) AS total_cogs,
  ROUND(SUM(oi.sale_price - p.cost), 2) AS gross_profit,
  ROUND(SAFE_DIVIDE(SUM(oi.sale_price - p.cost), SUM(oi.sale_price)) * 100, 2) AS gross_margin_pct
FROM `bigquery-public-data.thelook_ecommerce.order_items` AS oi
JOIN `bigquery-public-data.thelook_ecommerce.products` AS p
  ON oi.product_id = p.id
WHERE oi.created_at >= TIMESTAMP('2024-01-01 00:00:00 UTC')
  AND oi.created_at < TIMESTAMP('2025-01-01 00:00:00 UTC')
  AND oi.status = 'Complete';
```

## 4. Annual VIP Completed Spend Qualification

VIP tier qualification MUST aggregate `SUM(oi.sale_price)` per `oi.user_id` strictly on `oi.status = 'Complete'` within the closed calendar year (UTC). Always consult the Agent Retrieval policy corpus (`VIP_Loyalty_and_Discount_Governance_2026.pdf`) for official spend thresholds, discretionary discount caps, and the category gross margin floor.

### Certified SQL: Annual VIP Cohort Summary

```sql
WITH user_spend AS (
  SELECT
    oi.user_id,
    ROUND(SUM(oi.sale_price), 2) AS completed_spend
  FROM `bigquery-public-data.thelook_ecommerce.order_items` AS oi
  WHERE oi.created_at >= TIMESTAMP('2024-01-01 00:00:00 UTC')
    AND oi.created_at < TIMESTAMP('2025-01-01 00:00:00 UTC')
    AND oi.status = 'Complete'
  GROUP BY oi.user_id
)
SELECT
  COUNT(*) AS total_buying_users,
  ROUND(SUM(completed_spend), 2) AS total_completed_revenue,
  COUNTIF(completed_spend >= 500) AS gold_vip_plus_users,
  ROUND(SUM(IF(completed_spend >= 500, completed_spend, 0)), 2) AS gold_vip_plus_revenue,
  ROUND(SAFE_DIVIDE(SUM(IF(completed_spend >= 500, completed_spend, 0)), SUM(completed_spend)) * 100, 2) AS gold_vip_plus_share_pct,
  COUNTIF(completed_spend >= 750) AS platinum_vip_plus_users,
  ROUND(SUM(IF(completed_spend >= 750, completed_spend, 0)), 2) AS platinum_vip_plus_revenue,
  ROUND(SAFE_DIVIDE(SUM(IF(completed_spend >= 750, completed_spend, 0)), SUM(completed_spend)) * 100, 2) AS platinum_vip_plus_share_pct,
  COUNTIF(completed_spend >= 1000) AS diamond_vip_users,
  ROUND(SUM(IF(completed_spend >= 1000, completed_spend, 0)), 2) AS diamond_vip_revenue
FROM user_spend;
```

## 5. Acquisition Channel (Traffic Source) Attribution

Join `order_items.user_id = users.id` and aggregate recognized `status = 'Complete'` revenue by `users.traffic_source` (`Search`, `Organic`, `Facebook`, `Email`, `Display`).
