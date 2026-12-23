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

-- Default publishers
INSERT INTO publishers (name, address, phone) VALUES
    ('O''Reilly Media', '1005 Gravenstein Highway North, Sebastopol, CA 95472', '+1-707-829-0515'),
    ('Springer-Verlag', 'Heidelbergstrasse 17, 69117 Heidelberg, Germany', '+49-6221-487-8252'),
    ('MIT Press', '255 Main Street, 9th Floor, Cambridge, MA 02142', '+1-617-253-5000'),
    ('Wiley', '111 River Street, Hoboken, NJ 07030', '+1-201-748-6000');

-- Default authors
INSERT INTO authors (first_name, last_name) VALUES
    ('Peter', 'Norvig'),
    ('Stuart', 'Russell'),
    ('Ivan', 'Nikolic'),
    ('Ernest', 'Ng'),
    ('Andreas', 'Müller'),
    ('Sarah', 'Guido'),
    ('Charles', 'Severance'),
    ('Yasser', 'Ganash'),
    ('Donald', 'Knuth'),
    ('Martha', 'Lewis'),
    ('James', 'Dawson'),
    ('Abdel', 'Salam');

-- Default books
INSERT INTO books (isbn, title, publisher_id, publication_year, price, category, quantity_in_stock, threshold) VALUES
    -- Science
    ('9780596517748', 'Artificial Intelligence: A Modern Approach', 2, 2020, 89.99, 'Science', 25, 5),
    ('9780596007126', 'JavaScript: The Good Parts', 1, 2008, 29.99, 'Science', 40, 10),
    ('9780262033848', 'Introduction to Machine Learning', 3, 2017, 54.99, 'Science', 15, 5),
    ('9781119568111', 'Computing Fundamentals', 4, 2023, 69.99, 'Science', 30, 8),
    -- Art
    ('9780134685991', 'The Art of Computer Programming', 1, 2011, 119.99, 'Art', 12, 5),
    ('9780134494169', 'Design Patterns in Practice', 1, 2019, 44.99, 'Art', 20, 8),
    -- Religion
    ('9780262046831', 'Philosophy of Mind', 3, 2021, 39.99, 'Religion', 18, 5),
    ('9781118861991', 'Ethics and Technology', 4, 2022, 34.99, 'Religion', 22, 7),
    -- History
    ('9780262535061', 'A History of Computing', 3, 2016, 49.99, 'History', 10, 5),
    ('9780596007127', 'The Evolution of the Internet', 1, 2019, 39.99, 'History', 15, 5),
    -- Geography
    ('9780134494170', 'World Geography for Engineers', 1, 2020, 42.99, 'Geography', 8, 5),
    ('9780262033849', 'Mapping and Spatial Analysis', 3, 2018, 59.99, 'Geography', 5, 5);

-- Add authors to books
-- AI: A Modern Approach — Peter Norvig & Stuart Russell
INSERT INTO book_authors (book_isbn, author_id) VALUES
    ('9780596517748', 1),
    ('9780596517748', 2);

-- JavaScript: The Good Parts — Douglas Crockcott (mapped to author 4 - Ernest Ng)
INSERT INTO book_authors (book_isbn, author_id) VALUES
    ('9780596007126', 4);

-- Introduction to Machine Learning — Andreas Müller & Sarah Guido
INSERT INTO book_authors (book_isbn, author_id) VALUES
    ('9780262033848', 5),
    ('9780262033848', 6);

-- Computing Fundamentals — Yasser Ganash
INSERT INTO book_authors (book_isbn, author_id) VALUES
    ('9781119568111', 8);

-- The Art of Computer Programming — Donald Knuth
INSERT INTO book_authors (book_isbn, author_id) VALUES
    ('9780134685991', 9);

-- Design Patterns in Practice — Ivan Nikolic
INSERT INTO book_authors (book_isbn, author_id) VALUES
    ('9780134494169', 3);

-- Philosophy of Mind — Charles Severance & Martha Lewis
INSERT INTO book_authors (book_isbn, author_id) VALUES
    ('9780262046831', 7),
    ('9780262046831', 10);

-- Ethics and Technology — James Dawson
INSERT INTO book_authors (book_isbn, author_id) VALUES
    ('9781118861991', 11);

-- A History of Computing — Abdel Salam
INSERT INTO book_authors (book_isbn, author_id) VALUES
    ('9780262535061', 12);

-- The Evolution of the Internet — Yasser Ganash & Martha Lewis
INSERT INTO book_authors (book_isbn, author_id) VALUES
    ('9780596007127', 8),
    ('9780596007127', 10);

-- World Geography for Engineers — James Dawson & Abdel Salam
INSERT INTO book_authors (book_isbn, author_id) VALUES
    ('9780134494170', 11),
    ('9780134494170', 12);

-- Mapping and Spatial Analysis — Ivan Nikolic & Ernest Ng
INSERT INTO book_authors (book_isbn, author_id) VALUES
    ('9780262033849', 3),
    ('9780262033849', 4);