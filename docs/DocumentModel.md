# Document model

The MongoDB variant keeps a small part of the Seattle campus marketplace of the
MySQL variant ([IE6700-py](https://github.com/Data-Mgt-Team-in-NEU-2026-Fall/IE6700-py)).
The course asks for 3 to 5 collections with 5 to 10 records each, so the
database `seattle_marketplace` has **5 collections and 43 documents**. The
documents are a consistent subset of the MySQL sample data: the same ids, titles,
prices and statuses, so numbers can be compared with the MySQL variant.

Rules used for the mapping:

- **Keep MySQL ids as `_id`.** Each document's `_id` is the MySQL integer primary key.
- **Reference by id.** Items, orders, requests and reviews point to users and items by id,
  so the problems can join them with `$lookup`.
- **Embed what is read together.** An item's tags are an array inside the item; the
  item's category and the user's campus are stored as their names (no extra collections).
- **Money is `Decimal128`.** The seed stores money as `{"$numberDecimal": "..."}`.
- **Left out on purpose:** campuses, roles, categories, addresses, pickup points,
  saved items, conversations, messages and reports.

## Collections

| Collection | Documents | `_id` | Fields |
| --- | --- | --- | --- |
| `users` | 9 | `userId` | firstName, lastName, email, campus (name), accountStatus (ACTIVE or SUSPENDED) |
| `items` | 10 | `itemId` | title, askingPrice (Decimal128), status (AVAILABLE, RESERVED, SOLD), category (name), sellerId, tags (array), listingDate |
| `purchase_requests` | 10 | `purchaseRequestId` | itemId, buyerId, offeredPrice (Decimal128), purchaseRequestDate, status (PENDING, ACCEPTED, REJECTED) |
| `orders` | 7 | `transactionId` | itemId, buyerId, sellerId, agreedPrice (Decimal128), status (PENDING, COMPLETED, CANCELLED), transactionDate |
| `reviews` | 7 | `reviewId` | orderId, authorId, recipientId, kind (BUYER or SELLER), rating (1 to 5), reviewStatus (PUBLISHED or FLAGGED), reviewDate |

There are no validators or indexes: with this few documents they add nothing.

## Reference diagram

```mermaid
erDiagram
    USERS ||--o{ ITEMS : "sellerId"
    ITEMS ||--o{ PURCHASE_REQUESTS : "itemId"
    USERS ||--o{ PURCHASE_REQUESTS : "buyerId"
    ITEMS ||--o{ ORDERS : "itemId"
    USERS ||--o{ ORDERS : "buyerId, sellerId"
    ORDERS ||--o{ REVIEWS : "orderId"
    USERS ||--o{ REVIEWS : "authorId, recipientId"
```

The expected counts are in `tests/expected/row_counts.json`.
