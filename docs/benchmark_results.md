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
| DB file size      | 31.48 MB |
| Total seed time   | 17.625 s |

## Live transactional write benchmark

| Metric          | Value            |
| --------------- | ---------------- |
| Total time      | 2.981 s          |
| Average latency | 14.906 ms/order  |
| Throughput      | 67.09 orders/sec |

## Index comparison

| Query Name                            | Without median (ms) | With median (ms) | Speedup | Reduction | Plan Change      |
| ------------------------------------- | ------------------- | ---------------- | ------- | --------- | ---------------- |
| Customer order history                | 12.472              | 0.231            | 52.18x  | 98.1%     | SCAN -> SEARCH   |
| Store incoming orders by status       | 13.750              | 0.493            | 21.90x  | 95.4%     | SCAN -> SEARCH   |
| Store menu and extras                 | 0.532               | 0.162            | 2.69x   | 62.8%     | SEARCH -> SEARCH |
| Order details lines and extras        | 13.172              | 0.084            | 156.16x | 99.4%     | SCAN -> SEARCH   |
| Courier ready and assigned deliveries | 9.328               | 0.230            | 40.61x  | 97.5%     | SCAN -> SCAN     |
| Store reviews and analytics           | 21.881              | 7.558            | 3.00x   | 66.7%     | SCAN -> SCAN     |

## Detailed EXPLAIN QUERY PLAN

### Customer order history

Before:
```text
6 | 0 | 216 | SCAN o
10 | 0 | 47 | SEARCH s USING INDEX sqlite_autoindex_stores_1 (store_id=?)
30 | 0 | 0 | USE TEMP B-TREE FOR ORDER BY
```

After:
```text
7 | 0 | 62 | SEARCH o USING INDEX idx_orders_customer_date (customer_id=?)
14 | 0 | 35 | SEARCH s USING INDEX sqlite_autoindex_stores_1 (store_id=?)
42 | 0 | 0 | USE TEMP B-TREE FOR LAST TERM OF ORDER BY
```

### Store incoming orders by status

Before:
```text
5 | 0 | 216 | SCAN o
26 | 0 | 45 | SEARCH c USING INTEGER PRIMARY KEY (rowid=?)
47 | 0 | 0 | USE TEMP B-TREE FOR ORDER BY
```

After:
```text
6 | 0 | 120 | SEARCH o USING INDEX idx_orders_store_status (store_id=? AND status=?)
32 | 0 | 39 | SEARCH c USING INTEGER PRIMARY KEY (rowid=?)
55 | 0 | 0 | USE TEMP B-TREE FOR ORDER BY
```

### Store menu and extras

Before:
```text
7 | 0 | 62 | SEARCH p USING INDEX sqlite_autoindex_products_1 (store_id=?)
14 | 0 | 45 | SEARCH c USING INTEGER PRIMARY KEY (rowid=?)
17 | 0 | 56 | SEARCH pe USING COVERING INDEX sqlite_autoindex_product_extras_1 (product_id=?) LEFT-JOIN
23 | 0 | 45 | SEARCH e USING INTEGER PRIMARY KEY (rowid=?) LEFT-JOIN
50 | 0 | 0 | USE TEMP B-TREE FOR ORDER BY
```

After:
```text
7 | 0 | 60 | SEARCH p USING INDEX sqlite_autoindex_products_1 (store_id=?)
14 | 0 | 26 | SEARCH c USING INTEGER PRIMARY KEY (rowid=?)
17 | 0 | 47 | SEARCH pe USING COVERING INDEX sqlite_autoindex_product_extras_1 (product_id=?) LEFT-JOIN
23 | 0 | 28 | SEARCH e USING INTEGER PRIMARY KEY (rowid=?) LEFT-JOIN
50 | 0 | 0 | USE TEMP B-TREE FOR ORDER BY
```

### Order details lines and extras

Before:
```text
10 | 0 | 216 | SCAN ol
14 | 0 | 45 | SEARCH p USING INTEGER PRIMARY KEY (rowid=?)
17 | 0 | 55 | SEARCH ole USING COVERING INDEX sqlite_autoindex_order_line_extras_1 (line_id=?) LEFT-JOIN
23 | 0 | 45 | SEARCH e USING INTEGER PRIMARY KEY (rowid=?) LEFT-JOIN
```

After:
```text
11 | 0 | 50 | SEARCH ol USING INDEX idx_order_lines_order (order_id=?)
18 | 0 | 36 | SEARCH p USING INTEGER PRIMARY KEY (rowid=?)
21 | 0 | 42 | SEARCH ole USING COVERING INDEX sqlite_autoindex_order_line_extras_1 (line_id=?) LEFT-JOIN
27 | 0 | 28 | SEARCH e USING INTEGER PRIMARY KEY (rowid=?) LEFT-JOIN
```

### Courier ready and assigned deliveries

Before:
```text
1 | 0 | 0 | COMPOUND QUERY
2 | 1 | 0 | LEFT-MOST SUBQUERY
4 | 2 | 0 | CO-ROUTINE ready_deliveries
12 | 4 | 216 | SCAN o
16 | 4 | 46 | SEARCH d USING INDEX sqlite_autoindex_deliveries_1 (order_id=?)
25 | 4 | 47 | SEARCH s USING INDEX sqlite_autoindex_stores_1 (store_id=?)
39 | 2 | 49 | SCAN ready_deliveries
50 | 1 | 0 | UNION ALL
52 | 50 | 0 | CO-ROUTINE assigned_deliveries
60 | 52 | 216 | SCAN d
81 | 52 | 45 | SEARCH o USING INTEGER PRIMARY KEY (rowid=?)
84 | 52 | 47 | SEARCH s USING INDEX sqlite_autoindex_stores_1 (store_id=?)
103 | 52 | 0 | USE TEMP B-TREE FOR ORDER BY
113 | 50 | 59 | SCAN assigned_deliveries
```

After:
```text
1 | 0 | 0 | COMPOUND QUERY
2 | 1 | 0 | LEFT-MOST SUBQUERY
4 | 2 | 0 | CO-ROUTINE ready_deliveries
12 | 4 | 113 | SEARCH d USING INDEX idx_deliveries_status_courier (status=? AND courier_id=?)
19 | 4 | 42 | SEARCH o USING INTEGER PRIMARY KEY (rowid=?)
24 | 4 | 35 | SEARCH s USING INDEX sqlite_autoindex_stores_1 (store_id=?)
38 | 2 | 49 | SCAN ready_deliveries
49 | 1 | 0 | UNION ALL
51 | 49 | 0 | CO-ROUTINE assigned_deliveries
60 | 51 | 113 | SEARCH d USING INDEX idx_deliveries_courier_assigned (courier_id=?)
84 | 51 | 42 | SEARCH o USING INTEGER PRIMARY KEY (rowid=?)
87 | 51 | 35 | SEARCH s USING INDEX sqlite_autoindex_stores_1 (store_id=?)
101 | 49 | 59 | SCAN assigned_deliveries
```

### Store reviews and analytics

Before:
```text
3 | 0 | 0 | MATERIALIZE ratings
10 | 3 | 216 | SCAN reviews
51 | 0 | 0 | MATERIALIZE delivered_orders
60 | 51 | 216 | SCAN o
66 | 51 | 46 | SEARCH d USING INDEX sqlite_autoindex_deliveries_1 (order_id=?)
109 | 0 | 47 | SEARCH s USING INDEX sqlite_autoindex_stores_1 (store_id=?)
118 | 0 | 82 | SCAN r LEFT-JOIN
137 | 0 | 47 | SEARCH v USING AUTOMATIC COVERING INDEX (store_id=?) LEFT-JOIN
```

After:
```text
3 | 0 | 0 | MATERIALIZE ratings
11 | 3 | 110 | SEARCH reviews USING INDEX idx_reviews_store (store_id=?)
55 | 0 | 0 | MATERIALIZE delivered_orders
65 | 55 | 104 | SEARCH o USING INDEX idx_orders_store_status (store_id=? AND status=?)
73 | 55 | 43 | SEARCH d USING INDEX sqlite_autoindex_deliveries_1 (order_id=?)
116 | 0 | 35 | SEARCH s USING INDEX sqlite_autoindex_stores_1 (store_id=?)
125 | 0 | 82 | SCAN r LEFT-JOIN
144 | 0 | 47 | SEARCH v USING AUTOMATIC COVERING INDEX (store_id=?) LEFT-JOIN
```

