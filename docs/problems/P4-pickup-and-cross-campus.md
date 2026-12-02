# P4 Pickup Points and Cross-Campus Transactions

- **Owner**: Kun Yu (suggested, can be changed)
- **Status**: Not started

## 1. Business Question

Do buyers and sellers come from the same campus? Which pickup points are used most, and does every order use an active pickup point owned by the item's seller?

## 2. Data Needed

One aggregation returns the orders grouped by buyer campus, seller campus, and pickup point (id, name, owner, active flag), with the number of orders and the number of orders whose pickup point is owned by the item's seller. Campuses, users, and pickup points are linked through ids, never names. No parameters apart from `--top`, which Python applies.

## 3. Python Analysis

- Cross-campus orders = count of orders whose buyer campus differs from the seller campus; print the count and the share.
- Campus matrix = count of orders by (buyer campus, seller campus), with row and column totals.
- Top N pickup points (default 5, option `--top`) = count of orders by `pickupPointId`, ties by name; show whether each is active. Never merge points that share a name.
- Ownership check = orders whose pickup point is owned by the seller ÷ all orders.

## 4. Expected Results (Seed Data, verified)

Verified on the sandbox on 2026-12-02 (after `mongo/reset.sh --load`).

- 29 orders; 22 cross-campus (75.9%); the matrix cells add up to 29.
- Top 5 by `pickupPointId`: Library entrance (Ethan) 3, Student Union lobby (Sophia) 3, then Library entrance (Leo), Library entrance (Max), Library entrance (Noah) with 2 each. All are active. Pickup points 1 and 13 are both named "Library entrance (Leo)" and must stay separate.
- All 29 orders use an active pickup point owned by the item's seller.

## 5. Acceptance Criteria

- The matrix total, the cross-campus plus same-campus count, and the ownership denominator are all 29.
- Same-named pickup points stay separate in the Top N table.
- Ownership result is 29 ÷ 29.
