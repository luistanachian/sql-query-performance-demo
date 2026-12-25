#!/usr/bin/env python3
"""Reproduce a synthetic SQLite order-history benchmark (stdlib only)."""
import argparse, json, random, sqlite3, statistics, time
from datetime import datetime, timedelta
from pathlib import Path

QUERY = """
SELECT created_at, order_id, total_cents
FROM orders
WHERE customer_id = ? AND status = ? AND created_at >= ?
ORDER BY created_at DESC, order_id DESC LIMIT 30
"""
INDEX = """CREATE INDEX ix_orders_lookup ON orders
(customer_id, status, created_at DESC, order_id DESC, total_cents)"""
PARAMS = (42, "paid", "2024-06-01")
SCHEMA = """CREATE TABLE orders (
order_id INTEGER PRIMARY KEY, customer_id INTEGER NOT NULL,
status TEXT NOT NULL, created_at TEXT NOT NULL, total_cents INTEGER NOT NULL
)"""
def generate(n):
    rng=random.Random(2407)
    days=[(datetime(2023,1,1)+timedelta(days=d)).date().isoformat() for d in range(730)]
    for i in range(1,n+1):
        yield i,rng.randrange(1,1001),rng.choice(["paid","paid","pending","cancelled"]),rng.choice(days),rng.randrange(100,100001)
def measure(db, runs):
    for _ in range(3): db.execute(QUERY,PARAMS).fetchall()
    timings=[]
    for _ in range(runs):
        t=time.perf_counter_ns()
        rows=db.execute(QUERY,PARAMS).fetchall()
        timings.append((time.perf_counter_ns()-t)/1e6)
    plan=[r[3] for r in db.execute("EXPLAIN QUERY PLAN "+QUERY,PARAMS)]
    return rows, {"median_ms":statistics.median(timings),"samples_ms":timings,"plan":plan}
def main():
    p=argparse.ArgumentParser();p.add_argument("--rows",type=int,default=400000);p.add_argument("--runs",type=int,default=21);p.add_argument("--output",default="results.json");args=p.parse_args()
    if args.rows < 1 or args.runs < 3: p.error("positive rows and at least 3 runs are required")
    db=sqlite3.connect(":memory:")
    db.execute(SCHEMA);db.executemany("INSERT INTO orders VALUES (?,?,?,?,?)",generate(args.rows));db.commit()
    before_rows,before=measure(db,args.runs)
    start=time.perf_counter();db.execute(INDEX);db.commit();build=(time.perf_counter()-start)*1000
    after_rows,after=measure(db,args.runs)
    assert before_rows==after_rows, "Query result mismatch!"
    assert "SCAN orders" in " ".join(before["plan"]), before
    assert "USING COVERING INDEX" in " ".join(after["plan"]), after
    result={"engine":"SQLite "+sqlite3.sqlite_version,"dataset":"synthetic, deterministic seed 2407","rows":args.rows,"runs":args.runs,"warmups_per_phase":3,"database":"in-memory","params":PARAMS,"baseline":before,"indexed":after,"result_count":len(after_rows),"same_ordered_results":True,"results":after_rows,"index_build_ms":build,"speedup":before["median_ms"]/after["median_ms"]}
    Path(args.output).write_text(json.dumps(result,indent=2)+"\n")
    print(f'{result["engine"]}: {args.rows:,} rows; {len(after_rows)} identical results; median {before["median_ms"]:.3f} ms -> {after["median_ms"]:.3f} ms')
if __name__=="__main__": main()
