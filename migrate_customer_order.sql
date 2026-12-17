-- Migration script for pre-order customer check & optional guest orders
USE Restaurant_db;

ALTER TABLE `ORDER`
    ADD COLUMN customer_id INT NULL AFTER campaign_id,
    ADD CONSTRAINT fk_order_customer FOREIGN KEY (customer_id) REFERENCES CUSTOMER(customer_id);

ALTER TABLE PAYMENT
    MODIFY COLUMN customer_id INT NULL;

DROP TRIGGER IF EXISTS trg_after_payment_insert;
DELIMITER //
CREATE TRIGGER trg_after_payment_insert
AFTER INSERT ON PAYMENT
FOR EACH ROW
BEGIN
    IF NEW.customer_id IS NOT NULL THEN
        UPDATE CUSTOMER
        SET total_points = total_points + FLOOR(NEW.final_amount / 10)
        WHERE customer_id = NEW.customer_id;
    END IF;
END //
DELIMITER ;
