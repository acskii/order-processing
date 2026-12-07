# Contributing to the Bookstore Project

This document defines how the team should work together to build the Bookstore project without conflicts.

## Development Workflow

### 1. Branch Strategy

```
main        ← Always functional, integrates all work
├── member1/schema     ← Database schema, triggers, seed data
├── member2/core       ← App core, auth, search, shared utilities
├── member3/admin      ← Admin routes, reports, book management
└── member4/customer   ← Customer routes, cart, checkout, orders
```

- Each member works on their own branch
- Branches are merged into `main` when complete and tested
- Never commit directly to `main`

## 2. Commit Message Conventions

All commits must follow this structured format to ensure clarity, traceability, and easy merging.

### Format Structure

```text
[ACTION] Short title describing the change

- Detail of change 1
- Detail of change 2
- Detail of change 3
```

### Rules

- **Action:** A short keyword enclosed in square brackets indicating the type of change.
- **Title:** A concise summary in the imperative mood (e.g., "add route" not "added route"). Use lowercase for the title text.
- **Body:** A bulleted list detailing exactly what was changed. This helps reviewers understand the scope without reading every file.
- **One Change per Commit:** Keep commits focused. If you are fixing a bug and adding a feature, split them into two commits.

### Common Actions and When to Use Them

Use the action tags below to categorize your work. Choose the action that best represents the primary purpose of the commit.

| Action | Reason / When to Use | Example |
| :--- | :--- | :--- |
| `[feat]` | **New Feature:** Adding a new route, function, template, or user-facing capability. Use this when implementing something that didn't exist before. | `[feat] add customer checkout flow` |
| `[fix]` | **Bug Fix:** Correcting broken behavior, resolving errors, or patching logic defects found during testing or review. | `[fix] resolve cart quantity validation error` |
| `[db]` | **Database Changes:** Modifying `schema.sql`, `triggers.sql`, `seed_data.sql`, or ERD documentation. **Requires Member 1 approval** and team notification before merging. | `[db] add inventory tracking column to books table` |
| `[refactor]` | **Refactoring:** Restructuring code, renaming variables/functions, or optimizing logic **without changing external behavior**. Use this to improve readability or performance. | `[refactor] extract payment validation into helper` |
| `[ui]` | **Interface Changes:** Modifying templates, CSS, static assets, or components. Use this for visual updates or layout improvements. | `[ui] improve book card layout for mobile` |
| `[docs]` | **Documentation:** Updating `docs/`, `README.md`, or design notes. Use this when recording decisions or updating schema documentation. | `[docs] update ERD diagram and relational schema` |
| `[test]` | **Testing:** Adding new unit/integration tests or fixing existing test suites. | `[test] add unit tests for auth routes` |
| `[config]` | **Configuration:** Changes to `config.py`, `app/extensions.py`, environment variables, or package dependencies. | `[config] update database connection timeout` |

### Examples

**Feature Commit**

```text
[feat] add admin book management

- add route /admin/add-book for creating new books
- add route /admin/edit-book/:id for updating book details
- add templates/admin/add_book.html and edit_book.html
- add form validation for price and ISBN fields
```

**Database Commit**

```text
[db] add order history trigger

- modify schema.sql to add orders.created_at column
- create trigger in triggers.sql to auto-populate created_at
- update seed_data.sql with timestamped test orders
- update docs/relational-schema.md to reflect new column
```

**Fix Commit**

```text
[fix] correct search results pagination

- fix logic in app/routes/shared.py to handle page 0 requests
- update template/customer/search.html to disable prev button on page 1
- add test case for edge case pagination
```

### 3. File Ownership

Each file belongs to exactly one team member. If you need to modify a file outside your ownership:

1. **Talk to the owner first** — coordinate your changes
2. **If it's a shared file** (templates/components, utils/), both parties should agree on the change
3. **If you need to change schema.sql** — Any table/column change requires approval of member responsible for it and must be communicated to everyone

### 4. Adding a New Route

1. Add the route function in your ownership blueprint file (`routes/admin.py` or `routes/customer.py`)
2. Add the corresponding template in your template subdirectory
3. Register the route URL in `routes/__init__.py` if using blueprint URL prefixes
4. Test locally before committing

### 5. Adding a New Template

1. Place the template in the correct subdirectory (admin/, customer/, auth/, components/)
2. Extend `base.html` using `{% extends "base.html" %}`
3. Use existing components (`navbar.html`, `flash_messages.html`, `book_card.html`) where possible

### 6. Database Changes

1. **Never modify `schema.sql` without consulting member responsible for it**
2. Changes to tables, columns, or constraints require team notification
3. After any schema change, all members must re-run `init_db.py` or apply the migration

### 7. Testing Your Work

Before merging your branch:

- [ ] The application starts without errors (`python main.py`)
- [ ] All routes in your ownership area are accessible
- [ ] Forms submit and display appropriate feedback
- [ ] Database operations succeed (no SQL errors)
- [ ] No existing features are broken by your changes

### 8. Common Pitfalls

- **Circular imports:** If `app/__init__.py` imports from `app/routes/` and `app/routes/` imports from `app/`, you'll get a circular import error. Use lazy imports or the extensions pattern.
- **Schema drift:** If the database schema diverges from `schema.sql`, reinitialize: `python init_db.py`
- **Password hashes:** Never store plaintext passwords. Use the application's password hashing utility when creating test users.
- **Session persistence:** Cart items are tied to the logged-in customer's session. Logout clears the cart.

### 9. Questions or Issues

If you're stuck or unsure about a decision:

Ask your teammates — don't guess
