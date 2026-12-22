-- =============================================================
-- Seed Data
-- =============================================================

-- Default admin account is seeded. 
INSERT INTO users (username, password_hash, first_name, last_name, email, phone, shipping_address, role)
VALUES (
    'admin',
    'pbkdf2:sha256:1000000$K6zv73L8yIeBxna7$cae1f0590d9627c6264e7a2a45289b1f3d7747a1641d5d2422e13161a05c8668',
    'System',
    'Administrator',
    'admin@bookstore.com',
    '+1-555-000-0001',
    NULL,
    'Admin'
);