# P4 Completed Orders versus Asking Price

- **Owner**: Kun Yu (suggested, can be changed)
- **Collections**: 2: `orders`, `items`
- **Query file**: [`queries/p4_order_prices.yaml`](../../queries/p4_order_prices.yaml)

## Question

For completed orders, how far below the asking price was the agreed price?

## The query

`$match` keeps `COMPLETED` orders, `$lookup` joins each order to its item through `itemId`, `$unwind` flattens the join, `$project` computes `difference` with `$subtract`.

## Expected results (seed data, verified)

- 4 orders: 4 Wireless mouse (15.00 to 15.00), 9 Bookshelf (35.00 to 30.00), 20 Yoga mat (10.00 to 10.00), 21 Rice cooker (25.00 to 20.00).
- Totals: asking 85.00, agreed 75.00, difference 10.00.

These numbers are the `expect` block of the query file. Run the check with:

```bash
ie6700-mongo run queries/p4_order_prices.yaml
```
