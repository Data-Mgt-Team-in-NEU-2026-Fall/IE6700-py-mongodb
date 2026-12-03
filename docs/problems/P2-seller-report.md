# P2 Seller Order Report

- **Owner**: Eduardo Gonzalez (suggested, can be changed)
- **Collections**: 1: `orders`
- **Status**: Open (not implemented yet)
- **Query file to write**: `queries/p2_seller_report.yaml`

## Question

For each seller: how many orders, how many completed or cancelled, and how much did they earn?

## Data needed

One row per seller with the number of orders, completed orders, cancelled orders, and revenue (sum of `agreedPrice` of the completed orders only). Sort the result so that the order is always the same (use a tie-breaker).

## Expected results (seed data, verified)

- 4 sellers: 12 (3 orders, 2 completed, revenue 25.00), 1 (2, 1, 30.00), 22 (1, 1, 20.00), 20 (1, 0, 0).
- Totals: 7 orders, 4 completed, 1 cancelled, revenue 75.00.

## How to implement

Follow [GUIDE.md](GUIDE.md): write the pipeline in `queries/p2_seller_report.yaml`, put the numbers above in its `expect` block, and check it with:

```bash
ie6700-mongo run queries/p2_seller_report.yaml
```
