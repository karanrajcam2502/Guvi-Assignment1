
CREATE DATABASE IF NOT EXISTS project1
    CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;

USE project1;

-- ------------------------------------------------------------
-- Table: warehouses
-- (created first / no dependencies)
-- ------------------------------------------------------------
DROP TABLE IF EXISTS warehouses;
CREATE TABLE warehouses (
    warehouse_id  VARCHAR(50)  PRIMARY KEY,
    city          VARCHAR(100) NOT NULL,
    state         VARCHAR(50)  NOT NULL,
    capacity      INT          NOT NULL,
    INDEX idx_warehouse_city (city),
    INDEX idx_warehouse_state (state)
) ENGINE=InnoDB;

-- ------------------------------------------------------------
-- Table: courier_staff
-- ------------------------------------------------------------
DROP TABLE IF EXISTS courier_staff;
CREATE TABLE courier_staff (
    courier_id    VARCHAR(50)   PRIMARY KEY,
    name          VARCHAR(150)  NOT NULL,
    rating        DECIMAL(3,1)  NOT NULL,
    vehicle_type  VARCHAR(50)   NOT NULL,
    INDEX idx_courier_rating (rating)
) ENGINE=InnoDB;

-- ------------------------------------------------------------
-- Table: routes
-- ------------------------------------------------------------
DROP TABLE IF EXISTS routes;
CREATE TABLE routes (
    route_id       VARCHAR(50)     PRIMARY KEY,
    origin         VARCHAR(100)    NOT NULL,
    destination    VARCHAR(100)    NOT NULL,
    distance_km    DECIMAL(10,2)   NOT NULL,
    avg_time_hours DECIMAL(5,2)    NOT NULL,
    INDEX idx_route_origin_dest (origin, destination)
) ENGINE=InnoDB;

-- ------------------------------------------------------------
-- Table: shipments
-- ------------------------------------------------------------
DROP TABLE IF EXISTS shipments;
CREATE TABLE shipments (
    shipment_id    VARCHAR(50)   PRIMARY KEY,
    order_date     DATE          NOT NULL,
    origin         VARCHAR(100)  NOT NULL,
    destination    VARCHAR(100)  NOT NULL,
    weight         DECIMAL(10,2) NOT NULL,
    courier_id     VARCHAR(50),
    status         VARCHAR(50)   NOT NULL,
    delivery_date  DATE NULL,
    CONSTRAINT fk_shipments_courier
        FOREIGN KEY (courier_id) REFERENCES courier_staff(courier_id)
        ON DELETE SET NULL,
    INDEX idx_shipments_status (status),
    INDEX idx_shipments_origin_dest (origin, destination),
    INDEX idx_shipments_order_date (order_date),
    INDEX idx_shipments_courier (courier_id)
) ENGINE=InnoDB;

-- ------------------------------------------------------------
-- Table: shipment_tracking
-- ------------------------------------------------------------
DROP TABLE IF EXISTS shipment_tracking;
CREATE TABLE shipment_tracking (
    tracking_id  INT PRIMARY KEY,
    shipment_id  VARCHAR(50)  NOT NULL,
    status       VARCHAR(50)  NOT NULL,
    timestamp    DATETIME     NOT NULL,
    CONSTRAINT fk_tracking_shipment
        FOREIGN KEY (shipment_id) REFERENCES shipments(shipment_id)
        ON DELETE CASCADE,
    INDEX idx_tracking_shipment (shipment_id),
    INDEX idx_tracking_status (status)
) ENGINE=InnoDB;

-- ------------------------------------------------------------
-- Table: costs
-- ------------------------------------------------------------
DROP TABLE IF EXISTS costs;
CREATE TABLE costs (
    shipment_id  VARCHAR(50) PRIMARY KEY,
    fuel_cost    DECIMAL(15,2) NOT NULL,
    labor_cost   DECIMAL(15,2) NOT NULL,
    misc_cost    DECIMAL(15,2) NOT NULL,
    CONSTRAINT fk_costs_shipment
        FOREIGN KEY (shipment_id) REFERENCES shipments(shipment_id)
        ON DELETE CASCADE
) ENGINE=InnoDB;