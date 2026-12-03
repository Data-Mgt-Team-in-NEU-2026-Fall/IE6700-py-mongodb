# P6 Review Ratings by Account Status

- **Owner**: Yuan Xia (suggested, can be changed)
- **Collections**: 2: `reviews`, `users`
- **Status**: Open (not implemented yet)
- **Query file to write**: `queries/p6_review_ratings.yaml`

## Question

How good are the reviews users receive, and are suspended users rated lower?

## Data needed

One row per user who received reviews (`recipientId`) with the user's first name and `accountStatus` (from `users`), the number of published reviews, the number of flagged reviews, and the average rating of the published ones (2 decimals). Sort the result so that the order is always the same (use a tie-breaker).

## Expected results (seed data, verified)

- 6 users: Leo 5.00, Owen 5.00 (1 flagged review), Zoe 4.00, Sophia 4.00, Alex 3.00, Chloe (`SUSPENDED`) 2.00.
- Totals: 6 published reviews, 1 flagged.

## How to implement

Follow [GUIDE.md](GUIDE.md): write the pipeline in `queries/p6_review_ratings.yaml`, put the numbers above in its `expect` block, and check it with:

```bash
ie6700-mongo run queries/p6_review_ratings.yaml
```
