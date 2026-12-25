USE bookstore;

SET @test_isbn = '9780596517748';

-- Clean previous pending test orders for a repeatable run
DELETE FROM publisher_orders
WHERE isbn = @test_isbn AND status = 'pending';

-- 1st CASE: normal deduction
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

-- 2nd CASE: -1000 is blocked by PREVENT_NEGATIVE_STOCK

UPDATE books
SET quantity_in_stock = quantity_in_stock - 1000
WHERE isbn = @test_isbn;

SELECT
    quantity_in_stock,
    CASE
        WHEN quantity_in_stock >= 0 THEN 'CASE 2 PASS: negative stock blocked'
        ELSE 'CASE 2 FAIL: negative stock allowed'
    END AS result
FROM books
WHERE isbn = @test_isbn;

-- 3rd CASE: below threshold -> pending publisher order
UPDATE books
SET quantity_in_stock = 2
WHERE isbn = @test_isbn;

SELECT
    COUNT(*) AS pending_orders,
    CASE
        WHEN COUNT(*) >= 1 THEN 'CASE 3 PASS: pending publisher order created'
        ELSE 'CASE 3 FAIL: no pending publisher order'
    END AS result
FROM publisher_orders
WHERE isbn = @test_isbn AND status = 'pending';
