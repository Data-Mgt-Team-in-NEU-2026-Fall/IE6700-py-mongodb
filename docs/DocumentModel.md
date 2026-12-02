# Document model

The MongoDB variant keeps the same Seattle campus marketplace as the MySQL
variant ([IE6700-py](https://github.com/Newbe36524/IE6700-py)). The 23 MySQL
tables become **14 collections** in the database `seattle_marketplace`.

Rules used for the mapping:

- **Embed what is read together.** Link tables that only exist to join two
  entities (user roles, item photos, item tags, conversation participants) are
  arrays inside their parent document.
- **Reference the rest.** Entities that problems join (items, users, orders,
  messages) stay separate collections and point to each other by id.
- **Keep MySQL ids as `_id`.** Each document's `_id` is the MySQL integer
  primary key, so expected numbers can be compared line by line with the MySQL
  variant. Collections without a single key (`saved_items`) have no `_id` and get
  a generated `ObjectId`.
- **Money is `Decimal128`.** The seed stores money as `{"$numberDecimal": "..."}`
  with the scale of the MySQL column, so no value is rounded on load.
- **Subtypes become one collection with a `kind` field.** Reviews and reports
  each merge a base table with its two subtypes.

## Mapping of the 23 MySQL tables

| MySQL tables | Collection | Shape |
| --- | --- | --- |
| Campus | `campuses` | one document per campus |
| Role | `roles` | one document per role |
| User, UserHasRole | `users` | `roles: [roleId, ...]` embedded; `campusId` reference |
| ItemCategory | `categories` | `parentId` (null for a top-level category) |
| SecondhandItem, ItemPhoto, ItemTag, ItemTags | `items` | `photos: [...]` and `tags: ["Like new", ...]` embedded; `categoryId`, `sellerId` references |
| SavedItem | `saved_items` | `userId`, `itemId`; no `_id` |
| Address | `addresses` | referenced by `pickup_points` |
| PickupPoint | `pickup_points` | `addressId`, `ownerId` references |
| PurchaseRequest | `purchase_requests` | `itemId`, `buyerId` references |
| TransactionOrder | `orders` | `_id` is `transactionId`; `itemId`, `buyerId`, `sellerId`, `pickupPointId` references, with the purchase-request fields copied in |
| Conversation, ConversationParticipant | `conversations` | `participants: [{userId}, ...]` embedded; `itemId`, `creatorId` references |
| Message | `messages` | separate collection: 326 documents, queried by conversation and time |
| TransactionReview, BuyerReview, SellerReview | `reviews` | `kind` is `BUYER` or `SELLER`; `orderId` references the order |
| Report, ItemReport, TransactionReport | `reports` | `kind` is `ITEM` (with `itemId`) or `ORDER` (with `orderId`) |

Count of MySQL tables in the mapping: 23 (Campus, Role, User, UserHasRole,
ItemCategory, SecondhandItem, ItemPhoto, ItemTag, ItemTags, SavedItem, Address,
PickupPoint, PurchaseRequest, TransactionOrder, Conversation,
ConversationParticipant, Message, TransactionReview, BuyerReview, SellerReview,
Report, ItemReport, TransactionReport).

## Fields per collection

Each list gives the fields after `_id`. The seed files in `mongo/seed/` hold
exactly these fields, and the validators in `src/ie6700_mongo/loader.py` require
the fields in **bold**.

| Collection | `_id` | Fields |
| --- | --- | --- |
| `campuses` | `campusId` | **campusName**, **emailDomain**, address, city, state, zipCode, longitude, latitude |
| `roles` | `roleId` | **roleName** |
| `users` | `userId` | **email**, firstName, lastName, phone, birthDate, dateJoined, **accountStatus** (ACTIVE or SUSPENDED), **campusId**, **primaryRoleId**, **roles** (array of roleId, embedded) |
| `categories` | `categoryId` | **categoryName**, description, **activeStatus**, parentId (null at the top) |
| `items` | `itemId` | **title**, description, askingPrice (Decimal128), listingDate, **status** (AVAILABLE, RESERVED, SOLD, REMOVED), brand, model, condition, yearAcquired, **categoryId**, **sellerId**, **photos** (embedded: photoId, photoURL, displayOrder), **tags** (embedded tag names) |
| `saved_items` | none (generated) | **userId**, **itemId**, **dateSaved**; unique on (userId, itemId) |
| `addresses` | `addressId` | **streetAddress**, **city**, **state**, **zipCode**, longitude, latitude |
| `pickup_points` | `pickupPointId` | **pickupPointName**, **addressId**, description, **activeStatus**, **ownerId** |
| `purchase_requests` | `purchaseRequestId` | **buyerId**, **itemId**, purchaseRequestDate, offeredPrice (Decimal128), message, **status** (PENDING, ACCEPTED, REJECTED) |
| `orders` | `transactionId` | **status** (PENDING, COMPLETED, CANCELLED), **itemId**, **buyerId**, **sellerId**, **pickupPointId**, purchaseRequestId, agreedPrice (Decimal128), transactionDate, pickupDateTime, completedAt, cancelledAt |
| `conversations` | `conversationId` | **itemId**, **creatorId**, **participants** (embedded `{userId}`), createdAt |
| `messages` | `messageId` | **conversationId**, **authorId**, **sentAt**, content |
| `reviews` | `reviewId` | **kind** (BUYER or SELLER), **orderId**, **authorId**, **recipientId**, **rating** (1 to 5), **reviewStatus** (PUBLISHED, FLAGGED, REMOVED), reviewDate, comment |
| `reports` | `reportId` | **kind** (ITEM or ORDER), **reporterId**, **reason**, **status** (RECEIVED, UNDER_REVIEW, RESOLVED, DISMISSED), itemId (kind ITEM) or orderId (kind ORDER), description, reportDate, resolutionNote, handledAt, handledById |

Enumerations are enforced by the `$jsonSchema` validators, so an unknown
status is rejected on insert.

## Reference diagram

The references that remain between the 14 collections. Embedded arrays (roles,
photos, tags, participants) are not drawn.

```mermaid
erDiagram
    CAMPUSES ||--o{ USERS : "campusId"
    ROLES ||--o{ USERS : "roles"
    USERS ||--o{ ITEMS : "sellerId"
    CATEGORIES ||--o{ ITEMS : "categoryId"
    ITEMS ||--o{ PURCHASE_REQUESTS : "itemId"
    ITEMS ||--o{ ORDERS : "itemId"
    PICKUP_POINTS ||--o{ ORDERS : "pickupPointId"
    ITEMS ||--o{ CONVERSATIONS : "itemId"
    CONVERSATIONS ||--o{ MESSAGES : "conversationId"
    ORDERS ||--o{ REVIEWS : "orderId"
    ORDERS ||--o{ REPORTS : "orderId (kind ORDER)"
    ITEMS ||--o{ REPORTS : "itemId (kind ITEM)"
    USERS ||--o{ REPORTS : "reporterId"
```

## Embedded totals

The link rows that were embedded are counted to check the conversion:

| Embedded array | Rows in MySQL | Count in MongoDB |
| --- | --- | --- |
| `users.roles` (UserHasRole) | 45 | 45 |
| `items.photos` (ItemPhoto) | 80 | 80 |
| `items.tags` (ItemTags) | 53 | 53 |
| `conversations.participants` (ConversationParticipant) | 155 | 155 |

The expected counts are in `tests/expected/row_counts.json`.
