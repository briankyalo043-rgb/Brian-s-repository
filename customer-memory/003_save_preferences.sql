CREATE TABLE single_value_categories (category TEXT PRIMARY KEY);
INSERT INTO single_value_categories VALUES ('fit');

CREATE FUNCTION save_preferences(
  p_business UUID, p_customer UUID, p_data JSONB
) RETURNS void LANGUAGE plpgsql AS $$
DECLARE
  p RECORD;
  only_one BOOLEAN;
BEGIN
  -- one save at a time per customer
  PERFORM 1 FROM customers
  WHERE id = p_customer AND business_id = p_business
  FOR NO KEY UPDATE;
  IF NOT FOUND THEN
    RAISE EXCEPTION 'customer not found';
  END IF;

  INSERT INTO memory_events
    (business_id, customer_id, event_type, payload)
  VALUES
    (p_business, p_customer, 'preferences_received', p_data);

  FOR p IN
    SELECT * FROM jsonb_to_recordset(p_data -> 'preferences')
      AS x(category text, value text,
           source text, confidence numeric)
  LOOP
    only_one := EXISTS (SELECT 1 FROM single_value_categories
                        WHERE category = p.category);

    -- guesses never beat stronger info
    CONTINUE WHEN
      p.source IS DISTINCT FROM 'explicit_customer_request'
      AND EXISTS (
        SELECT 1 FROM customer_preferences
        WHERE customer_id = p_customer
          AND category = p.category
          AND (only_one OR preference_value = p.value)
          AND (source = 'explicit_customer_request'
               OR confidence > p.confidence));

    IF only_one THEN
      DELETE FROM customer_preferences
      WHERE customer_id = p_customer
        AND category = p.category
        AND preference_value <> p.value;
    END IF;

    INSERT INTO customer_preferences
      (business_id, customer_id, category,
       preference_value, source, confidence)
    VALUES
      (p_business, p_customer, p.category,
       p.value, p.source, p.confidence)
    ON CONFLICT (customer_id, category, preference_value)
    DO UPDATE SET
      source = EXCLUDED.source,
      confidence = EXCLUDED.confidence,
      updated_at = NOW();
  END LOOP;
END $$;
