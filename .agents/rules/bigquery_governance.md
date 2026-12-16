# Rule: BigQuery Governance & Analytical SQL Discipline

- **MUST** restrict all runtime BigQuery queries via BigQuery MCP (`https://bigquery.googleapis.com/mcp`) to read-only `SELECT` statements over `bigquery-public-data.thelook_ecommerce` (`orders`, `order_items`, `products`, `users`, `distribution_centers`).
- **NEVER** run DDL or DML (`DROP`, `TRUNCATE`, `DELETE`, `UPDATE`, `INSERT`, `MERGE`) against any BigQuery table.
- **MUST** query Knowledge Catalog (`thelook-hackathon-context`) **before** authoring analytical SQL so every query honors certified rules:
  - Half-open UTC calendar window: `created_at >= TIMESTAMP('2024-01-01 00:00:00 UTC') AND created_at < TIMESTAMP('2025-01-01 00:00:00 UTC')`.
  - Recognized Net Revenue and VIP spend filter strictly on `order_items.status = 'Complete'`.
  - Return rate denominator includes ALL created `order_items` (`SAFE_DIVIDE(COUNTIF(status = 'Returned'), COUNT(*)) * 100`).
  - Distribution center analytics MUST join `order_items -> products (product_id = id) -> distribution_centers (distribution_center_id = id)`.
  - Dispatch hours MUST use `AVG(TIMESTAMP_DIFF(shipped_at, created_at, MINUTE) / 60.0)`.
- **MUST** avoid `SELECT *` on fact tables and validate SQL syntax cleanly before returning final numbers.
