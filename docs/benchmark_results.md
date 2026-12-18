# Local SQLite Benchmark Report

## Dataset summary

| Table             | Rows     |
| ----------------- | -------- |
| stores            | 50       |
| categories        | 8        |
| products          | 500      |
| extra_ingredients | 15       |
| product_extras    | 2085     |
| customers         | 5000     |
| addresses         | 5050     |
| couriers          | 100      |
| orders            | 50000    |
| order_lines       | 150242   |
| order_line_extras | 82603    |
| payments          | 50000    |
| deliveries        | 50000    |
| reviews           | 18000    |
| DB file size      | 31.59 MB |
| Total seed time   | 47.733 s |

## Active SQLite PRAGMAs

| PRAGMA       | Active value |
| ------------ | ------------ |
| foreign_keys | 1            |
| journal_mode | wal          |
| synchronous  | 2 (FULL)     |

## Live transactional write benchmark

| Metric          | Value            |
| --------------- | ---------------- |
| Total time      | 2.343 s          |
| Average latency | 11.713 ms/order  |
| Throughput      | 85.37 orders/sec |

## Index comparison

| Query Name                            | Without median (ms) | With median (ms) | Speedup | Reduction | Plan Change      |
| ------------------------------------- | ------------------- | ---------------- | ------- | --------- | ---------------- |
| Customer order history                | 24.954              | 0.401            | 62.23x  | 98.4%     | SCAN -> SEARCH   |
| Store incoming orders by status       | 31.905              | 0.969            | 32.93x  | 97.0%     | SCAN -> SEARCH   |
| Store menu and extras                 | 0.432               | 0.723            | 0.60x   | -67.4%    | SEARCH -> SEARCH |
| Order details lines and extras        | 27.791              | 0.034            | 817.38x | 99.9%     | SCAN -> SEARCH   |
| Courier ready and assigned deliveries | 26.351              | 0.213            | 123.71x | 99.2%     | SCAN -> SCAN     |
| Store reviews and analytics           | 54.915              | 17.181           | 3.20x   | 68.7%     | SCAN -> SCAN     |

## Detailed EXPLAIN QUERY PLAN

### Customer order history

Before:
```text
6 | 0 | 0 | SCAN o
10 | 0 | 0 | SEARCH s USING INDEX sqlite_autoindex_stores_1 (store_id=?)
31 | 0 | 0 | USE TEMP B-TREE FOR ORDER BY
```

After:
```text
7 | 0 | 0 | SEARCH o USING INDEX idx_orders_customer_date (customer_id=?)
14 | 0 | 0 | SEARCH s USING INDEX sqlite_autoindex_stores_1 (store_id=?)
43 | 0 | 0 | USE TEMP B-TREE FOR RIGHT PART OF ORDER BY
```

### Store incoming orders by status

Before:
```text
5 | 0 | 0 | SCAN o
25 | 0 | 0 | SEARCH c USING INTEGER PRIMARY KEY (rowid=?)
46 | 0 | 0 | USE TEMP B-TREE FOR ORDER BY
```

After:
```text
6 | 0 | 0 | SEARCH o USING INDEX idx_orders_store_status (store_id=? AND status=?)
31 | 0 | 0 | SEARCH c USING INTEGER PRIMARY KEY (rowid=?)
54 | 0 | 0 | USE TEMP B-TREE FOR ORDER BY
```

### Store menu and extras

Before:
```text
7 | 0 | 0 | SEARCH p USING INDEX sqlite_autoindex_products_1 (store_id=?)
14 | 0 | 0 | SEARCH c USING INTEGER PRIMARY KEY (rowid=?)
17 | 0 | 0 | SEARCH pe USING COVERING INDEX sqlite_autoindex_product_extras_1 (product_id=?)
23 | 0 | 0 | SEARCH e USING INTEGER PRIMARY KEY (rowid=?)
50 | 0 | 0 | USE TEMP B-TREE FOR ORDER BY
```

After:
```text
7 | 0 | 0 | SEARCH p USING INDEX sqlite_autoindex_products_1 (store_id=?)
14 | 0 | 0 | SEARCH c USING INTEGER PRIMARY KEY (rowid=?)
17 | 0 | 0 | SEARCH pe USING COVERING INDEX sqlite_autoindex_product_extras_1 (product_id=?)
23 | 0 | 0 | SEARCH e USING INTEGER PRIMARY KEY (rowid=?)
50 | 0 | 0 | USE TEMP B-TREE FOR ORDER BY
```

### Order details lines and extras

Before:
```text
10 | 0 | 0 | SCAN ol
14 | 0 | 0 | SEARCH p USING INTEGER PRIMARY KEY (rowid=?)
17 | 0 | 0 | SEARCH ole USING COVERING INDEX sqlite_autoindex_order_line_extras_1 (line_id=?)
23 | 0 | 0 | SEARCH e USING INTEGER PRIMARY KEY (rowid=?)
```

After:
```text
11 | 0 | 0 | SEARCH ol USING INDEX idx_order_lines_order (order_id=?)
18 | 0 | 0 | SEARCH p USING INTEGER PRIMARY KEY (rowid=?)
21 | 0 | 0 | SEARCH ole USING COVERING INDEX sqlite_autoindex_order_line_extras_1 (line_id=?)
27 | 0 | 0 | SEARCH e USING INTEGER PRIMARY KEY (rowid=?)
```

### Courier ready and assigned deliveries

Before:
```text
1 | 0 | 0 | COMPOUND QUERY
2 | 1 | 0 | LEFT-MOST SUBQUERY
4 | 2 | 0 | CO-ROUTINE ready_deliveries
11 | 4 | 0 | SCAN o
15 | 4 | 0 | SEARCH d USING INDEX sqlite_autoindex_deliveries_1 (order_id=?)
24 | 4 | 0 | SEARCH s USING INDEX sqlite_autoindex_stores_1 (store_id=?)
39 | 2 | 0 | SCAN ready_deliveries
50 | 1 | 0 | UNION ALL
52 | 50 | 0 | CO-ROUTINE assigned_deliveries
59 | 52 | 0 | SCAN d
79 | 52 | 0 | SEARCH o USING INTEGER PRIMARY KEY (rowid=?)
82 | 52 | 0 | SEARCH s USING INDEX sqlite_autoindex_stores_1 (store_id=?)
102 | 52 | 0 | USE TEMP B-TREE FOR ORDER BY
112 | 50 | 0 | SCAN assigned_deliveries
```

After:
```text
1 | 0 | 0 | COMPOUND QUERY
2 | 1 | 0 | LEFT-MOST SUBQUERY
4 | 2 | 0 | CO-ROUTINE ready_deliveries
11 | 4 | 0 | SEARCH d USING INDEX idx_deliveries_status_courier (status=? AND courier_id=?)
18 | 4 | 0 | SEARCH o USING INTEGER PRIMARY KEY (rowid=?)
23 | 4 | 0 | SEARCH s USING INDEX sqlite_autoindex_stores_1 (store_id=?)
38 | 2 | 0 | SCAN ready_deliveries
49 | 1 | 0 | UNION ALL
51 | 49 | 0 | CO-ROUTINE assigned_deliveries
59 | 51 | 0 | SEARCH d USING INDEX idx_deliveries_courier_assigned (courier_id=?)
82 | 51 | 0 | SEARCH o USING INTEGER PRIMARY KEY (rowid=?)
85 | 51 | 0 | SEARCH s USING INDEX sqlite_autoindex_stores_1 (store_id=?)
100 | 49 | 0 | SCAN assigned_deliveries
```

### Store reviews and analytics

Before:
```text
3 | 0 | 0 | MATERIALIZE ratings
10 | 3 | 0 | SCAN reviews
51 | 0 | 0 | MATERIALIZE delivered_orders
60 | 51 | 0 | SCAN o
66 | 51 | 0 | SEARCH d USING INDEX sqlite_autoindex_deliveries_1 (order_id=?)
109 | 0 | 0 | SEARCH s USING INDEX sqlite_autoindex_stores_1 (store_id=?)
116 | 0 | 0 | SCAN r
133 | 0 | 0 | SEARCH v USING AUTOMATIC COVERING INDEX (store_id=?)
```

After:
```text
3 | 0 | 0 | MATERIALIZE ratings
11 | 3 | 0 | SEARCH reviews USING INDEX idx_reviews_store (store_id=?)
55 | 0 | 0 | MATERIALIZE delivered_orders
65 | 55 | 0 | SEARCH o USING INDEX idx_orders_store_status (store_id=? AND status=?)
73 | 55 | 0 | SEARCH d USING INDEX sqlite_autoindex_deliveries_1 (order_id=?)
116 | 0 | 0 | SEARCH s USING INDEX sqlite_autoindex_stores_1 (store_id=?)
123 | 0 | 0 | SCAN r
140 | 0 | 0 | SEARCH v USING AUTOMATIC COVERING INDEX (store_id=?)
```

