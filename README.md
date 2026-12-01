# University Food Ordering and Delivery MVP

A small, modular food ordering demo built with Python's standard library and SQLite.
It is intended for a Databases course: the database schema and seed data are kept in
`db/`, SQL/business operations are in `src/services.py`, and the CLI is in `src/cli.py`.
No third-party packages are required.

## Run

From the repository root, run:

```powershell
python main.py
```

The application creates `food_delivery.db` on first run, executes the schema, loads
the sample data if the store table is empty, and opens the role menu. Delete that
database file to reset the demo.

## Sharing the live SQLite database

`food_delivery.db` is a tracked repository file so you and your coworker can keep the
same working database. Both users must close the application before syncing Git.

To send local database changes:

```powershell
git add .\food_delivery.db
git commit -m "Sync demo database"
git push origin main
```

To receive your coworker's database changes:

```powershell
git pull origin main
```

Git does not merge SQLite databases. Only one user should run the app and make database
changes at a time; then commit and push the database file before the other user continues.

## Demo data and workflows

- 3 stores, 10 products, 6 extra ingredients, 3 customers, and 2 couriers.
- 3 completed sample orders, with saved prices, payments, and deliveries. No ratings are
  pre-seeded; customers rate a store after a successful delivery.
- Customer: browse/filter stores, inspect product extras, place orders, and view history.
- Store: inspect incoming order lines and extras, advance `Pending` → `Preparing` → `Ready`,
  and change current menu prices without changing historical order snapshots.
- Courier: view ready deliveries, self-assign, mark picked up, and mark delivered. The
  "My deliveries" list retains delivered jobs so their final status remains visible.
- Customer: submit one review per successfully delivered order.
- Analytics/Admin: view average customer ratings and delivered order value, submitted review
  comments, popular products and extras, and average pickup-to-delivery time per courier.

Demo customer, store, courier IDs and sample data are displayed in their respective menus;
authentication is intentionally omitted.

## Database design notes

- `addresses` uses a `CHECK` constraint to require exactly one customer/store owner.
- Foreign keys are enabled on every application connection.
- `place_order` inserts the order, line items, selected extras, payment, and delivery in
  one SQLite transaction. Errors roll the full operation back.
- SQLite triggers recalculate `orders.total_amount` from line and extra price snapshots,
  service fee, and delivery cost.
- Ratings come only from customer-submitted reviews linked to delivered orders; stores with
  no reviews show `N/A`. Delivered order value uses historical order totals and is gross
  value (including fees), not net store income or profit.
- Existing reviews from older database versions are preserved as unlinked legacy rows and
  are excluded from rating averages.
- The default database path is `food_delivery.db` in the project root. Database access
  functions accept an alternate path to support tests and other front ends.