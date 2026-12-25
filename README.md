# SQL query tuning: order history lookup
AI-assisted demonstration • synthetic data.

![Demonstration overview](portfolio.png)

This standalone benchmark shows how a query-shaped covering index changes a scan and sort into an indexed lookup while preserving ordered query results. It simulates a customer order history screen; all records are deterministic, invented data.

## Run
Requires Python 3 (standard library only, bundled SQLite). No database credentials or data downloads.
```bash
python benchmark.py
```
This builds 400,000 synthetic rows in memory, checks the execution plan, measures 21 warmed runs of the same parameterized query, creates the covering index, repeats the same measurement, checks equality row-for-row, and saves timings, plans, and result rows to results.json. Optional: --rows, --runs, --output.

## Evidence
- baseline: full orders scan, temporary ordering structure
- indexed: covering-index range lookup in the desired ordering
- results.json includes actual samples, medians, and matching ordered results from this local demo.
- sql_server_example.sql is a separate illustrative T-SQL adaptation using a nonclustered index with INCLUDE columns. It has not been executed or timed on SQL Server.

## Limits
In-memory SQLite benchmark on synthetic data, one selective query and one machine. Not production results, cold-cache timings, write-throughput measurements, SQL Server timings or a performance guarantee. Indexes take space and add maintenance and write cost; index-build time is reported separately. A production investigation would additionally evaluate workload, parameter distributions, actual plans, logical reads, concurrent writes, and rollback strategy.
