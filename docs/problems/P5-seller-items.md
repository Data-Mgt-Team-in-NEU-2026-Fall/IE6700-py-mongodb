# P5 Items per Seller

- **Owner**: Eduardo Gonzalez (suggested, can be changed)
- **Collections**: 2: `items`, `users`
- **Status**: Open (not implemented yet)
- **Query file to write**: `queries/p5_seller_items.yaml`

## Question

How many items does each seller list, how many are sold, and is any seller suspended?

## Data needed

One row per seller with the seller's first name and `accountStatus` (from `users`), the number of items, the number of `SOLD` items, and the sum of `askingPrice`. Sort the result so that the order is always the same (use a tie-breaker).

## Expected results (seed data, verified)

- 6 sellers: Sophia (12) 4 items, 2 sold, 140.00; Leo (1) 2, 1, 265.00; Liam, Ivy and Owen 1 each; Chloe (26, `SUSPENDED`) 1.
- Totals: 10 items, 4 sold, value 563.00.

## How to implement

Follow [GUIDE.md](GUIDE.md): write the pipeline in `queries/p5_seller_items.yaml`, put the numbers above in its `expect` block, and check it with:

```bash
ie6700-mongo run queries/p5_seller_items.yaml
```
