-- Bookstore Database Triggers
DELIMITER //
CREATE TRIGGER LOW_STOCK
AFTER UPDATE ON books
FOR EACH ROW
BEGIN
    IF OLD.quantity_in_stock >= OLD.threshold
       AND NEW.quantity_in_stock < NEW.threshold
       AND (
           NOT (OLD.quantity_in_stock <=> NEW.quantity_in_stock) OR NOT (OLD.threshold <=> NEW.threshold)
       ) -- to skip updates on other columns
       -- <=> is null safe for more safety
    THEN
        INSERT INTO publisher_orders (isbn, quantity, `status`)
        VALUES (NEW.isbn, 20, 'pending');
    END IF;
END//
DELIMITER ;

DELIMITER //

CREATE TRIGGER PREVENT_NEGATIVE_STOCK
BEFORE UPDATE ON books
FOR EACH ROW
BEGIN
    IF NEW.quantity_in_stock < 0 THEN
        SIGNAL SQLSTATE '45000'
        SET MESSAGE_TEXT = 'quantity_in_stock cannot be negative';
    END IF;
END//

DELIMITER ;

-- This file should contain all database-level triggers.
