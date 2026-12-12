ALTER TABLE customers
  ADD UNIQUE (business_id, id),
  ADD CHECK (phone ~ '^\+[1-9][0-9]{7,14}$');
ALTER TABLE customer_preferences
  DROP CONSTRAINT customer_preferences_customer_id_fkey,
  ADD FOREIGN KEY (business_id, customer_id)
    REFERENCES customers (business_id, id) ON DELETE CASCADE,
  ADD UNIQUE (customer_id, category, preference_value),
  ADD CHECK (confidence BETWEEN 0 AND 1);
ALTER TABLE memory_events
  DROP CONSTRAINT memory_events_customer_id_fkey,
  ADD FOREIGN KEY (business_id, customer_id)
    REFERENCES customers (business_id, id) ON DELETE CASCADE;
DROP INDEX idx_customer_business;
