# P3 Purchase Request Outcomes

- **Owner**: Yuan Xia (suggested, can be changed)
- **Collections**: 1: `purchase_requests`
- **Status**: Open (not implemented yet)
- **Query file to write**: `queries/p3_request_status.yaml`

## Question

How many purchase requests are accepted, pending or rejected, and what price do buyers offer?

## Data needed

One row per request `status` with the number of requests, the sum of `offeredPrice`, and the average offered price (2 decimals). Sort the result so that the order is always the same (use a tie-breaker).

## Expected results (seed data, verified)

- ACCEPTED 7 (offered 380.00, average 54.29), PENDING 2 (96.00, 48.00), REJECTED 1 (42.00, 42.00).
- Totals: 10 requests, 518.00 offered.

## How to implement

Follow [GUIDE.md](GUIDE.md): write the pipeline in `queries/p3_request_status.yaml`, put the numbers above in its `expect` block, and check it with:

```bash
ie6700-mongo run queries/p3_request_status.yaml
```
