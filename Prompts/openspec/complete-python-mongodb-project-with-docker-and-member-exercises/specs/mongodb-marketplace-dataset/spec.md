## ADDED Requirements

### Requirement: Fourteen-collection document model
The course database SHALL contain exactly these 14 collections: `campuses`, `roles`, `users`, `categories`, `items`, `saved_items`, `addresses`, `pickup_points`, `purchase_requests`, `orders`, `conversations`, `messages`, `reviews` and `reports`. Data of the 23 tables of the MySQL variant SHALL be preserved as follows: user-role links are embedded in `users`; photos and tag names are embedded in `items`; conversation participants are embedded in `conversations`; buyer and seller reviews share `reviews` with a `kind` field; item and order reports share `reports` with a `kind` field. The model SHALL be documented, with the mapping from every MySQL table.

#### Scenario: Collections after load
- **WHEN** the dataset has been loaded
- **THEN** the course database holds exactly the 14 collections listed above and no others

#### Scenario: No data lost in the mapping
- **WHEN** the embedded arrays are counted
- **THEN** `users.roles` totals 45 entries, `items.photos` 80, `items.tags` 53 and `conversations.participants` 155, equal to the MySQL link-table row counts

### Requirement: Seed data counts match the MySQL variant
The seed data SHALL contain: 5 campuses, 5 roles, 30 users, 10 categories, 40 items, 72 saved items, 10 addresses, 28 pickup points, 43 purchase requests, 29 orders, 59 conversations, 326 messages, 33 reviews (18 buyer, 15 seller) and 30 reports (15 item, 15 order). The seed SHALL be stored as JSON files that can be read without a database, and monetary values SHALL be stored so that no precision is lost.

#### Scenario: Row counts
- **WHEN** the loader finishes on an empty database
- **THEN** each collection has the document count listed above

#### Scenario: Money keeps its precision
- **WHEN** an item with asking price 95.00 is read back
- **THEN** the price is exactly 95.00, not a binary floating-point approximation

### Requirement: Load command
`load` SHALL create the collections, their validators and indexes, and insert the seed documents. It SHALL refuse to run when the course database already has documents, exit with status 1, and name the reset step. It SHALL print progress to standard error.

#### Scenario: Load into an empty database
- **WHEN** `load` runs against an empty course database
- **THEN** all 14 collections are created and filled, and the exit status is 0

#### Scenario: Load twice
- **WHEN** `load` runs again on a loaded database
- **THEN** nothing is changed, a message names the reset step, and the exit status is 1

### Requirement: Referential and uniqueness guarantees
The loaded database SHALL enforce unique identifiers in every collection and unique values where the domain requires them (for example a user's e-mail). Documents SHALL reference other collections by the numeric identifier used in the MySQL variant, so a brief's expected numbers can be compared across variants.

#### Scenario: Duplicate identifier rejected
- **WHEN** a document with an existing `_id` is inserted into `users`
- **THEN** the database rejects it

### Requirement: Status report
`status` SHALL print the server version and the document count of each of the 14 collections, and SHALL exit with status 1 and name `load` when the course database is empty.

#### Scenario: Status on a loaded database
- **WHEN** `status` runs on the loaded database
- **THEN** it prints 14 collection rows whose counts equal the seed counts

### Requirement: Data-health checks
`check` SHALL run the 14 data-health checks of the MySQL variant, translated to MongoDB (for example "order status does not match item status", "buyer is also the seller", "message written by a non-participant", "user e-mail domain differs from the campus domain"). It SHALL print one PASS or FAIL line per check with the number of offending documents, and SHALL exit with status 1 when any check fails.

#### Scenario: Seed data is healthy
- **WHEN** `check` runs on the freshly loaded dataset
- **THEN** all 14 checks print PASS and the exit status is 0

#### Scenario: Corrupted data is detected
- **WHEN** one order is changed so that its buyer is also the item's seller and `check` runs
- **THEN** the check "buyer is also the seller" prints FAIL with a count of 1 and the exit status is 1

### Requirement: Read-only reporting
`status` and `check` SHALL NOT insert, update or delete any document.

#### Scenario: Counts unchanged after reporting
- **WHEN** `status` and `check` run on a loaded database
- **THEN** every collection has the same document count as before
