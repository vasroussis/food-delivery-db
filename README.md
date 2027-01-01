# Food Delivery Platform

A food ordering and delivery application built with Python and SQLite-compatible SQL.
The schema and seed data are in `db/`, database operations are in `src/services.py`,
and the terminal interface is in `src/cli.py`.

## Shared cloud database setup

Clone the repository and enter its directory:

```powershell
git clone https://github.com/vasroussis/food-delivery-db.git
cd food-delivery-db
```

The application uses a shared Turso libSQL database through the `libsql` Python
driver. This keeps `db/schema.sql`, including its `CHECK`
constraints and triggers, without a PostgreSQL schema rewrite. Both computers connect
directly to the same persistent database; each new CLI query sees committed changes
from the other computer.

1. Create a free Turso account and install its CLI, then create a libSQL database:

   ```powershell
   turso db create food-delivery
   ```

2. Get the database URL and create a database auth token:

   ```powershell
   turso db show food-delivery --url
   turso db tokens create food-delivery
   ```

3. On Windows, use Python 3.10 for the currently available `libsql` wheel. Install
   project dependencies and create your local environment file:

   ```powershell
   py -3.10 -m venv .venv310
   .\.venv310\Scripts\Activate.ps1
   python -m pip install -r requirements.txt
   if (-not (Test-Path .env)) { Copy-Item .env.example .env }
   ```

   Put the URL and token from step 2 in `.env` as `TURSO_DATABASE_URL` and
   `TURSO_AUTH_TOKEN`. `.env` is ignored by Git. Each teammate should create their
   own database token and configure their own `.env`; share tokens only through a
   private channel, never in the repository.

4. Choose exactly one first-time setup:

   - To migrate the existing local `food_delivery.db` into an empty cloud database,
     run **before starting `main.py`**:

     ```powershell
     python -m src.database migrate
     ```

     The command imports local records and refuses to import into a non-empty cloud
     database. Provide a different local file with
     `python -m src.database migrate path\to\delivery.db`.
   - To start with the seeded sample data instead:

     ```powershell
     python -m src.database init
     ```

5. On both computers, start the app from the repository root:

   ```powershell
   python main.py
   ```

   Startup creates missing schema and seeds sample data only when the whole cloud
   database is empty. It does not reset or overwrite existing records. Changes from
   either computer are committed to the shared database as actions are performed.

### Run locally without Turso

   ```powershell
   python -m src.database init --local
   python main.py --local
   ```

`python -m src.database reset` and **5) Reset database to seed data** in the CLI erase and
re-seed the shared database. Use either only when both teammates intend to discard
all shared changes.

See the [Turso Python quickstart](https://docs.turso.tech/sdk/python/quickstart) and
[Turso SQL compatibility reference](https://docs.turso.tech/sql-reference/compatibility).

## Running tests

The 34 unit tests run locally on SQLite and do not require Turso credentials:

```powershell
python -m unittest discover -s tests -v
```

## Seed data and workflows

- 14 stores, 10 categories, 87 products, and 18 extra ingredients across Patras-themed
  cuisines; the seed also includes 20 customers, 34 addresses, and 8 couriers.
- 80 sample orders with 220 order lines, 112 selected extras, 80 payments, and 80
  deliveries. The dataset includes 40 reviews linked to delivered orders.
- Customer: browse/filter stores, inspect product extras, customize extras for selected
  units in a quantity, place orders, and view history.
- Customer: cancel and delete a `Pending` order (dependent order records are removed with it)
  and delete only their own reviews.
- Store: inspect incoming order lines and extras, advance `Pending` → `Preparing` → `Ready`,
  change current menu prices without changing historical order snapshots, and delete unused
  products. Products referenced by historical order lines cannot be deleted.
- Courier: view ready deliveries, self-assign, mark picked up, and mark delivered. The
  "My deliveries" list retains delivered jobs so their final status remains visible.
- Customer: submit one review per successfully delivered order.
- Customers sign in with a username and password. New customers can create a profile with
  their name, username, email, password, phone, and first delivery address. Usernames
  must be 5-30 characters and use letters, numbers, '.', '_' or '-'. The legacy Plus Code
  field is left blank for new profiles; orders use the saved delivery address.
- Analytics/Admin: view average customer ratings and delivered order value, submitted review
  comments, popular products and extras, and average pickup-to-delivery time per courier.

## SQL and local benchmark deliverables

- [`db/crud_examples.sql`](db/crud_examples.sql) demonstrates `INSERT`, `SELECT`, `UPDATE`,
  and safe, repeatable `DELETE` operations, including trigger-calculated totals and
  cascading cleanup. The product restriction example is described without executing a
  statement that would abort the script.
- [`db/queries.sql`](db/queries.sql) provides runnable examples for cuisine/status filters,
  joins, pagination, aggregations, analytics CTEs, and courier `UNION ALL` results.
- [`scripts/benchmark.py`](scripts/benchmark.py) benchmarks synthetic bulk data and
  representative indexed/unindexed queries using a local SQLite database only; it never
  connects to Turso. The generated benchmark output is available in
  [`docs/benchmark_results.md`](docs/benchmark_results.md).

Seeded customer usernames are `customer_1`, `customer_2`, and `customer_3`; their sample
password is `demo123`. Store and courier IDs are displayed in their respective menus.
These seeded credentials are for evaluation only, not production authentication. Customer
passwords are stored as salted PBKDF2 hashes. On startup, existing customer records without
usernames are assigned `customer_<customer_id>`, and legacy plaintext passwords are upgraded
to hashes.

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
- By default, application access uses the shared Turso database. Database access functions
  accept an explicit local SQLite path for testing and migration.
