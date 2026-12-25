USE bookstore;

-- 1st CASE: normal deduction
UPDATE books
SET quantity_in_stock = quantity_in_stock - 1
WHERE isbn = '9780596517748';

SELECT 'CASE 1 PASS: normal deduction' AS result;

-- 2nd CASE: negative stock
UPDATE books
SET quantity_in_stock = quantity_in_stock - 1000
WHERE isbn = '9780596517748';

SELECT 'CASE 2 FAIL: negative stock was allowed' AS result;

-- 3rd CASE: low stock 
UPDATE books
SET quantity_in_stock = 2
WHERE isbn = '9780596517748';

SELECT isbn, quantity, status
FROM publisher_orders
WHERE isbn = '9780596517748'
  AND status = 'pending';