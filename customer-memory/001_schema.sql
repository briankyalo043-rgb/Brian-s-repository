CREATE TABLE customers (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    business_id UUID NOT NULL REFERENCES businesses(id),
    name TEXT, phone TEXT, email TEXT,
    created_at TIMESTAMPTZ DEFAULT NOW(), updated_at TIMESTAMPTZ DEFAULT NOW(),
    UNIQUE (business_id, phone));
CREATE TABLE customer_preferences (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    business_id UUID NOT NULL REFERENCES businesses(id),
    customer_id UUID NOT NULL REFERENCES customers(id),
    category TEXT NOT NULL, preference_value TEXT NOT NULL,
    confidence NUMERIC(4,3), source TEXT, updated_at TIMESTAMPTZ DEFAULT NOW());
CREATE TABLE memory_events (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    business_id UUID NOT NULL REFERENCES businesses(id),
    customer_id UUID NOT NULL REFERENCES customers(id),
    event_type TEXT NOT NULL, payload JSONB NOT NULL DEFAULT '{}',
    created_at TIMESTAMPTZ DEFAULT NOW());
CREATE INDEX idx_customer_business ON customers(business_id);
CREATE INDEX idx_memory_customer_time ON memory_events(customer_id, created_at DESC);
