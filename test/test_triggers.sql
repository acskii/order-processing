USE bookstore;

SET @test_isbn = '9780596517748';

-- everything runs in one transaction and is undone at the end,
-- so the test gives the same result every time and changes no data
START TRANSACTION;

DELETE FROM publisher_orders
WHERE isbn = @test_isbn AND status = 'pending';

UPDATE books
SET quantity_in_stock = 25, threshold = 5
WHERE isbn = @test_isbn;

-- case 1: normal deduction
UPDATE books
SET quantity_in_stock = quantity_in_stock - 1
WHERE isbn = @test_isbn;

SELECT
    quantity_in_stock,
    CASE
        WHEN quantity_in_stock = 24 THEN 'CASE 1 PASS: normal deduction succeeded'
        ELSE 'CASE 1 FAIL: unexpected stock after deduction'
    END AS result
FROM books
WHERE isbn = @test_isbn;

-- case 2: negative stock is blocked, ERROR 1644 is expected here
UPDATE books
SET quantity_in_stock = quantity_in_stock - 1000
WHERE isbn = @test_isbn;

SELECT
    quantity_in_stock,
    CASE
        WHEN quantity_in_stock = 24 THEN 'CASE 2 PASS: negative stock blocked'
        ELSE 'CASE 2 FAIL: stock changed'
    END AS result
FROM books
WHERE isbn = @test_isbn;

-- case 3: dropping below the threshold creates one pending order
UPDATE books
SET quantity_in_stock = 2
WHERE isbn = @test_isbn;

SELECT
    COUNT(*) AS pending_orders,
    CASE
        WHEN COUNT(*) = 1 THEN 'CASE 3 PASS: pending publisher order created'
        ELSE 'CASE 3 FAIL: expected one pending publisher order'
    END AS result
FROM publisher_orders
WHERE isbn = @test_isbn AND status = 'pending';

ROLLBACK;
