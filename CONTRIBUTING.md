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

### 2. Commit Convention

Use descriptive commit messages:

```
<member>: add login and signup routes
<member>: create publisher order confirmation trigger
<member>: implement top customers report query
<template>: initial scaffold with Flask setup and base templates
```

### 3. File Ownership

Each file belongs to exactly one team member. If you need to modify a file outside your ownership:

1. **Talk to the owner first** — coordinate your changes
2. **If it's a shared file** (templates/components, utils/), both parties should agree on the change
3. **If you need to change schema.sql** — this is Member 1's domain. Any table/column change requires their approval and must be communicated to everyone

### 4. File Ownership Map

| Directory / File | Owner |
|-----------------|-------|
| `db/schema.sql` | Member 1 |
| `db/triggers.sql` | Member 1 |
| `db/seed_data.sql` | Member 1 |
| `docs/erd/` | Member 1 |
| `docs/relational-schema.md` | Member 1 |
| `app/extensions.py` | Member 2 |
| `app/models.py` | Member 2 |
| `app/routes/auth.py` | Member 2 |
| `app/routes/shared.py` | Member 2 |
| `app/utils/luhn.py` | Member 2 |
| `app/utils/helpers.py` | Member 2 |
| `app/utils/reports.py` | Member 3 |
| `app/routes/admin.py` | Member 3 |
| `templates/admin/` | Member 3 |
| `app/routes/customer.py` | Member 4 |
| `templates/customer/` | Member 4 |
| `app/__init__.py` | All (coordinate) |
| `config.py` | All (coordinate) |
| `templates/base.html` | All (coordinate) |
| `templates/components/` | All (coordinate) |
| `static/css/style.css` | All (coordinate) |

### 5. Adding a New Route

1. Add the route function in your ownership blueprint file (`routes/admin.py` or `routes/customer.py`)
2. Add the corresponding template in your template subdirectory
3. Register the route URL in `routes/__init__.py` if using blueprint URL prefixes
4. Test locally before committing

### 6. Adding a New Template

1. Place the template in the correct subdirectory (admin/, customer/, auth/, components/)
2. Extend `base.html` using `{% extends "base.html" %}`
3. Use existing components (`navbar.html`, `flash_messages.html`, `book_card.html`) where possible

### 7. Database Changes

1. **Never modify `schema.sql` without consulting Member 1**
2. Changes to tables, columns, or constraints require team notification
3. After any schema change, all members must re-run `init_db.py` or apply the migration
4. Document every schema change in `docs/relational-schema.md`

### 8. Testing Your Work

Before merging your branch:

- [ ] The application starts without errors (`python run.py`)
- [ ] All routes in your ownership area are accessible
- [ ] Forms submit and display appropriate feedback
- [ ] Database operations succeed (no SQL errors)
- [ ] No existing features are broken by your changes

### 9. Common Pitfalls

- **Circular imports:** If `app/__init__.py` imports from `app/routes/` and `app/routes/` imports from `app/`, you'll get a circular import error. Use lazy imports or the extensions pattern.
- **Schema drift:** If the database schema diverges from `schema.sql`, reinitialize: `python init_db.py`
- **Password hashes:** Never store plaintext passwords. Use the application's password hashing utility when creating test users.
- **Session persistence:** Cart items are tied to the logged-in customer's session. Logout clears the cart.

### 10. Questions or Issues

If you're stuck or unsure about a decision:

1. Check the `docs/design-notes.md` for existing decisions
2. Ask your teammates — don't guess
3. Document the answer in `docs/design-notes.md` for future reference
