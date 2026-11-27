# Reorder Point Planner

A small stockroom can use this command-line tool to find items with too little stock to cover expected demand during supplier lead time. It demonstrates Python CSV validation, parameterized SQLite inserts, and SQL calculation of each item's demand and buffer into a reorder point.

## Run locally

Use Python 3.9 or newer. There are no external dependencies.

```sh
python3 planner.py demo.csv
python3 -m unittest -v
```

The demo input is synthetic. Demand is units per day, lead time is days, and the buffer is units.

```csv
sku,on_hand,daily_demand,lead_days,buffer
CABLE,12,5,3,4
ADAPTER,10,2,4,2
```

Expected output:

```csv
sku,reorder_point,order_units
ADAPTER,10,0
CABLE,19,7
```

The reorder point is daily demand times lead time plus the buffer. Order units are the positive shortfall below that point. The model assumes constant demand and lead time, ignores open purchase orders and minimum order sizes, and places no real orders.

## Resume bullet

Built a Python and SQLite inventory planner that converts validated CSV records into SKU-level replenishment quantities, with automated coverage for CLI output and duplicate SKU rejection.
