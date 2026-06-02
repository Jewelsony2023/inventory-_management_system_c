# Database Schema Design

## Core Entities

### 1. Products/SKUs
```sql
CREATE TABLE products (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    sku VARCHAR(50) UNIQUE NOT NULL,
    name VARCHAR(255) NOT NULL,
    description TEXT,
    category VARCHAR(100),
    brand VARCHAR(100),
    unit_of_measure VARCHAR(20) NOT NULL, -- pcs, kg, liters, etc.
    weight DECIMAL(10,3),
    dimensions JSONB, -- {length: x, width: y, height: z, unit: 'cm'}
    is_active BOOLEAN DEFAULT TRUE,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    updated_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    created_by UUID REFERENCES users(id),
    updated_by UUID REFERENCES users(id)
);

-- Indexes for common queries
CREATE INDEX idx_products_sku ON products(sku);
CREATE INDEX idx_products_category ON products(category);
CREATE INDEX idx_products_active ON products(is_active);
```

### 2. Inventory/Locations
```sql
CREATE TABLE locations (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    code VARCHAR(20) UNIQUE NOT NULL, -- WH01, A1-B2-S3, etc.
    name VARCHAR(100) NOT NULL,
    address TEXT,
    phone VARCHAR(20),
    manager_id UUID REFERENCES users(id),
    is_active BOOLEAN DEFAULT TRUE,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    updated_at TIMESTAMP WITH TIME ZONE DEFAULT NOW()
);

CREATE TABLE inventory (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    product_id UUID NOT NULL REFERENCES products(id),
    location_id UUID NOT NULL REFERENCES locations(id),
    quantity_on_hand DECIMAL(15,3) NOT NULL DEFAULT 0,
    quantity_allocated DECIMAL(15,3) NOT NULL DEFAULT 0, -- reserved for orders
    quantity_available GENERATED ALWAYS AS (quantity_on_hand - quantity_allocated) STORED,
    reorder_point DECIMAL(15,3),
    max_stock_level DECIMAL(15,3),
    safety_stock DECIMAL(15,3),
    last_counted TIMESTAMP WITH TIME ZONE,
    cycle_count_frequency INTEGER, -- days between counts
    is_active BOOLEAN DEFAULT TRUE,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    updated_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    UNIQUE(product_id, location_id)
);

-- Critical indexes for performance
CREATE INDEX idx_inventory_product_location ON inventory(product_id, location_id);
CREATE INDEX idx_inventory_available ON inventory(quantity_available);
CREATE INDEX idx_inventory_reorder ON inventory(quantity_available, reorder_point) WHERE quantity_available <= reorder_point;
```

### 3. Users & Roles
```sql
CREATE TABLE roles (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    name VARCHAR(50) UNIQUE NOT NULL, -- admin, manager, warehouse_staff, viewer
    permissions JSONB, -- array of permission strings
    description TEXT,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW()
);

CREATE TABLE users (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    email VARCHAR(255) UNIQUE NOT NULL,
    password_hash VARCHAR(255) NOT NULL,
    first_name VARCHAR(100) NOT NULL,
    last_name VARCHAR(100) NOT NULL,
    phone VARCHAR(20),
    role_id UUID NOT NULL REFERENCES roles(id),
    location_id UUID REFERENCES locations(id), -- primary location
    is_active BOOLEAN DEFAULT TRUE,
    is_verified BOOLEAN DEFAULT FALSE,
    last_login TIMESTAMP WITH TIME ZONE,
    failed_login_attempts INTEGER DEFAULT 0,
    locked_until TIMESTAMP WITH TIME ZONE,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    updated_at TIMESTAMP WITH TIME ZONE DEFAULT NOW()
);

CREATE INDEX idx_users_email ON users(email);
CREATE INDEX idx_users_role ON users(role_id);
CREATE INDEX idx_users_active ON users(is_active);
```

### 4. Orders & Transactions
```sql
CREATE TABLE order_types (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    name VARCHAR(50) UNIQUE NOT NULL, -- purchase, sales, transfer, adjustment, return
    description TEXT,
    requires_approval BOOLEAN DEFAULT FALSE
);

CREATE TABLE orders (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    order_number VARCHAR(50) UNIQUE NOT NULL,
    order_type_id UUID NOT NULL REFERENCES order_types(id),
    status VARCHAR(20) NOT NULL, -- draft, pending, approved, processing, completed, cancelled, rejected
    priority VARCHAR(10) DEFAULT 'normal', -- low, normal, high, urgent
    location_id UUID NOT NULL REFERENCES locations(id), -- for sales/transfer: from location
    destination_location_id UUID REFERENCES locations(id), -- for transfers: to location
    supplier_id UUID REFERENCES suppliers(id), -- for purchase orders
    customer_id UUID REFERENCES customers(id), -- for sales orders
    created_by UUID NOT NULL REFERENCES users(id),
    approved_by UUID REFERENCES users(id),
    completed_by UUID REFERENCES users(id),
    order_date TIMESTAMP WITH TIME ZONE NOT NULL DEFAULT NOW(),
    required_date TIMESTAMP WITH TIME ZONE,
    completed_date TIMESTAMP WITH TIME ZONE,
    notes TEXT,
    total_amount DECIMAL(15,2),
    currency VARCHAR(3) DEFAULT 'USD',
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    updated_at TIMESTAMP WITH TIME ZONE DEFAULT NOW()
);

CREATE INDEX idx_orders_status ON orders(status);
CREATE INDEX idx_orders_date ON orders(order_date);
CREATE INDEX idx_orders_location ON orders(location_id);
CREATE INDEX idx_orders_number ON orders(order_number);

CREATE TABLE order_items (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    order_id UUID NOT NULL REFERENCES orders(id) ON DELETE CASCADE,
    product_id UUID NOT NULL REFERENCES products(id),
    quantity DECIMAL(15,3) NOT NULL,
    quantity_received DECIMAL(15,3) DEFAULT 0,
    quantity_shipped DECIMAL(15,3) DEFAULT 0,
    unit_price DECIMAL(10,2),
    discount_percent DECIMAL(5,2) DEFAULT 0,
    tax_amount DECIMAL(10,2) DEFAULT 0,
    total_price GENERATED ALWAYS AS (quantity * unit_price * (1 - discount_percent/100) + tax_amount) STORED,
    received_at TIMESTAMP WITH TIME ZONE,
    shipped_at TIMESTAMP WITH TIME ZONE,
    notes TEXT,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    updated_at TIMESTAMP WITH TIME ZONE DEFAULT NOW()
);

CREATE INDEX idx_order_items_order ON order_items(order_id);
CREATE INDEX idx_order_items_product ON order_items(product_id);
```

### 5. Stock Movements (Audit Trail)
```sql
CREATE TABLE stock_movements (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    inventory_id UUID NOT NULL REFERENCES inventory(id),
    movement_type VARCHAR(20) NOT NULL, -- receipt, issue, transfer_in, transfer_out, adjustment, cycle_count
    quantity_change DECIMAL(15,3) NOT NULL, -- positive for in, negative for out
    reference_type VARCHAR(50), -- order, po, adjustment, etc.
    reference_id UUID, -- FK to orders, adjustments, etc.
    reference_number VARCHAR(50), -- human-readable reference
    notes TEXT,
    performed_by UUID NOT NULL REFERENCES users(id),
    performed_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW()
);

CREATE INDEX idx_stock_movements_inventory ON stock_movements(inventory_id);
CREATE INDEX idx_stock_movements_date ON stock_movements(performed_at);
CREATE INDEX idx_stock_movements_type ON stock_movements(movement_type);
CREATE INDEX idx_stock_movements_reference ON stock_movements(reference_type, reference_id);
```

### 6. ML Predictions & Models
```sql
CREATE TABLE ml_models (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    name VARCHAR(100) NOT NULL, -- ARIMA, Prophet, LSTM, Isolation Forest, etc.
    version VARCHAR(20) NOT NULL,
    algorithm_type VARCHAR(50) NOT NULL, -- forecasting, anomaly_detection, classification
    is_active BOOLEAN DEFAULT TRUE,
    accuracy_score DECIMAL(5,4), -- MAPE, RMSE, etc.
    training_start TIMESTAMP WITH TIME ZONE,
    training_end TIMESTAMP WITH TIME ZONE,
    training_data_size INTEGER,
    hyperparameters JSONB,
    model_path VARCHAR(500), -- path to serialized model file
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    updated_at TIMESTAMP WITH TIME ZONE DEFAULT NOW()
);

CREATE UNIQUE INDEX idx_ml_models_name_version ON ml_models(name, version);

CREATE TABLE ml_predictions (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    product_id UUID NOT NULL REFERENCES products(id),
    location_id UUID REFERENCES locations(id),
    model_id UUID NOT NULL REFERENCES ml_models(id),
    prediction_type VARCHAR(50) NOT NULL, -- demand_forecast, reorder_point, anomaly_score
    prediction_date DATE NOT NULL, -- date for which prediction is made
    forecast_horizon INTEGER, -- days ahead for forecast
    predicted_value DECIMAL(15,3) NOT NULL,
    confidence_lower DECIMAL(15,3),
    confidence_upper DECIMAL(15,3),
    actual_value DECIMAL(15,3), -- filled in when actual data arrives
    error_percentage DECIMAL(5,2),
    features_used JSONB, -- feature names and values used for prediction
    shap_values JSONB, -- SHAP explainability values
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW()
);

CREATE INDEX idx_ml_predictions_product_location ON ml_predictions(product_id, location_id);
CREATE INDEX idx_ml_predictions_date ON ml_predictions(prediction_date);
CREATE INDEX idx_ml_predictions_model ON ml_predictions(model_id);
CREATE INDEX idx_ml_predictions_type ON ml_predictions(prediction_type);
```

### 7. Supplier & Customer Management
```sql
CREATE TABLE suppliers (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    code VARCHAR(20) UNIQUE NOT NULL,
    name VARCHAR(255) NOT NULL,
    contact_person VARCHAR(255),
    email VARCHAR(255),
    phone VARCHAR(20),
    address TEXT,
    tax_id VARCHAR(50),
    payment_terms VARCHAR(100), -- Net 30, etc.
    is_active BOOLEAN DEFAULT TRUE,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    updated_at TIMESTAMP WITH TIME ZONE DEFAULT NOW()
);

CREATE TABLE customers (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    code VARCHAR(20) UNIQUE NOT NULL,
    name VARCHAR(255) NOT NULL,
    contact_person VARCHAR(255),
    email VARCHAR(255),
    phone VARCHAR(20),
    address TEXT,
    tax_id VARCHAR(50),
    credit_limit DECIMAL(15,2),
    payment_terms VARCHAR(100),
    is_active BOOLEAN DEFAULT TRUE,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    updated_at TIMESTAMP WITH TIME ZONE DEFAULT NOW()
);

CREATE INDEX idx_suppliers_active ON suppliers(is_active);
CREATE INDEX idx_customers_active ON customers(is_active);
```

### 8. System Settings & Configuration
```sql
CREATE TABLE system_settings (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    category VARCHAR(50) NOT NULL, -- notifications, ml, inventory, ui
    setting_key VARCHAR(100) NOT NULL,
    setting_value JSONB,
    description TEXT,
    is_encrypted BOOLEAN DEFAULT FALSE,
    updated_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    updated_by UUID REFERENCES users(id),
    UNIQUE(category, setting_key)
);

CREATE INDEX idx_system_settings_category ON system_settings(category);
```

### 9. Notifications & Alerts
```sql
CREATE TABLE notification_templates (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    name VARCHAR(100) UNIQUE NOT NULL,
    subject_template TEXT NOT NULL,
    body_template TEXT NOT NULL,
    channel VARCHAR(20) NOT NULL, -- email, sms, push, in_app
    is_active BOOLEAN DEFAULT TRUE,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW()
);

CREATE TABLE notifications (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    template_id UUID REFERENCES notification_templates(id),
    recipient_type VARCHAR(20) NOT NULL, -- user, role, location
    recipient_id UUID, -- FK to users, roles, locations
    subject TEXT NOT NULL,
    body TEXT NOT NULL,
    channel VARCHAR(20) NOT NULL,
    status VARCHAR(20) DEFAULT 'pending', -- pending, sent, failed, read
    scheduled_for TIMESTAMP WITH TIME ZONE,
    sent_at TIMESTAMP WITH TIME ZONE,
    read_at TIMESTAMP WITH TIME ZONE,
    related_entity_type VARCHAR(50), -- order, inventory, product, etc.
    related_entity_id UUID,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW()
);

CREATE INDEX idx_notifications_status ON notifications(status);
CREATE INDEX idx_notifications_scheduled ON notifications(scheduled_for);
CREATE INDEX idx_notifications_recipient ON notifications(recipient_type, recipient_id);
```

## ML Ensemble Table for Model Selection
```sql
CREATE TABLE ml_model_performance (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    product_id UUID NOT NULL REFERENCES products(id),
    model_id UUID NOT NULL REFERENCES ml_models(id),
    evaluation_period_start DATE NOT NULL,
    evaluation_period_end DATE NOT NULL,
    mape DECIMAL(5,4), -- Mean Absolute Percentage Error
    rmse DECIMAL(10,4), -- Root Mean Square Error
    mae DECIMAL(10,4), -- Mean Absolute Error
    bias DECIMAL(10,4), -- Forecast bias
    hit_rate DECIMAL(5,4), -- Percentage of predictions within confidence interval
    sample_size INTEGER,
    evaluated_at TIMESTAMP WITH TIME ZONE DEFAULT NOW()
);

CREATE INDEX idx_ml_performance_product ON ml_model_performance(product_id);
CREATE INDEX idx_ml_performance_model ON ml_model_performance(model_id);
CREATE INDEX idx_ml_performance_period ON ml_model_performance(evaluation_period_start, evaluation_period_end);
```

## Views for Common Queries
```sql
-- Current inventory summary
CREATE VIEW v_current_inventory AS
SELECT 
    p.sku,
    p.name as product_name,
    l.code as location_code,
    l.name as location_name,
    i.quantity_on_hand,
    i.quantity_allocated,
    i.quantity_available,
    i.reorder_point,
    i.max_stock_level,
    CASE 
        WHEN i.quantity_available <= 0 THEN 'OUT_OF_STOCK'
        WHEN i.quantity_available <= i.reorder_point THEN 'LOW_STOCK'
        WHEN i.quantity_available >= i.max_stock_level THEN 'OVERSTOCK'
        ELSE 'NORMAL'
    END as stock_status,
    i.last_counted,
    i.updated_at
FROM inventory i
JOIN products p ON i.product_id = p.id
JOIN locations l ON i.location_id = l.id
WHERE i.is_active = TRUE AND p.is_active = TRUE AND l.is_active = TRUE;

-- Recent stock movements
CREATE VIEW v_recent_movements AS
SELECT 
    sm.movement_type,
    sm.quantity_change,
    p.sku,
    p.name as product_name,
    l.code as location_code,
    sm.reference_number,
    u.first_name || ' ' || u.last_name as performed_by_name,
    sm.performed_at
FROM stock_movements sm
JOIN inventory i ON sm.inventory_id = i.id
JOIN products p ON i.product_id = p.id
JOIN locations l ON i.location_id = l.id
JOIN users u ON sm.performed_by = u.id
WHERE sm.performed_at >= NOW() - INTERVAL '7 days'
ORDER BY sm.performed_at DESC;
```