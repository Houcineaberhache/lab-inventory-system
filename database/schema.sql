-- ============================================================================
-- Schéma de base de données - Laboratory Equipment Inventory
-- Projet : lab-inventory-system
-- Responsable : Fatima (Membre 2 - Database Developer)
-- Validation de la table users : avec Nada (Membre 6)
-- Base cible : laboratoryinventory | Amazon RDS PostgreSQL | Région : eu-west-3
--
-- Ce script est idempotent : il ne supprime aucune table ni aucune donnée.
-- ============================================================================

-- ----------------------------------------------------------------------------
-- 1. Table equipment
-- ----------------------------------------------------------------------------
CREATE TABLE IF NOT EXISTS equipment (
    id SERIAL PRIMARY KEY,
    name VARCHAR(100) NOT NULL,
    category VARCHAR(50) NOT NULL,
    description VARCHAR(255),
    serial_number VARCHAR(100) NOT NULL UNIQUE,
    status VARCHAR(30) NOT NULL DEFAULT 'Available',
    location VARCHAR(100),
    purchase_date DATE,
    created_at TIMESTAMP NOT NULL DEFAULT NOW(),
    CONSTRAINT ck_equipment_status
        CHECK (status IN (
            'Available',
            'In Use',
            'Under Maintenance',
            'Out of Service'
        ))
);

-- ----------------------------------------------------------------------------
-- 2. Table users
-- ----------------------------------------------------------------------------
CREATE TABLE IF NOT EXISTS users (
    id SERIAL PRIMARY KEY,
    username VARCHAR(50) NOT NULL UNIQUE,
    email VARCHAR(100) NOT NULL UNIQUE,
    password_hash VARCHAR(255) NOT NULL,
    role VARCHAR(20) NOT NULL DEFAULT 'employee',
    is_active BOOLEAN NOT NULL DEFAULT TRUE,
    created_at TIMESTAMP NOT NULL DEFAULT NOW(),
    CONSTRAINT ck_users_role
        CHECK (role IN ('admin', 'employee'))
);

-- ----------------------------------------------------------------------------
-- 3. Index de recherche sur equipment
-- ----------------------------------------------------------------------------
CREATE INDEX IF NOT EXISTS idx_equipment_name
    ON equipment (name);

CREATE INDEX IF NOT EXISTS idx_equipment_category
    ON equipment (category);

CREATE INDEX IF NOT EXISTS idx_equipment_status
    ON equipment (status);

-- Pas d'index supplémentaire sur users.email ou users.username :
-- la contrainte UNIQUE crée déjà un index automatique dans PostgreSQL.

-- ----------------------------------------------------------------------------
-- 4. Vue statistique pour le dashboard (accès admin uniquement)
-- ----------------------------------------------------------------------------
CREATE OR REPLACE VIEW v_inventory_stats AS
SELECT
    COUNT(*) AS total_equipment,
    COUNT(*) FILTER (WHERE status = 'Available') AS available,
    COUNT(*) FILTER (WHERE status = 'In Use') AS in_use,
    COUNT(*) FILTER (WHERE status = 'Under Maintenance') AS under_maintenance,
    COUNT(*) FILTER (WHERE status = 'Out of Service') AS out_of_service
FROM equipment;

-- ============================================================================
-- FIN DU SCHEMA
-- Ordre d'exécution dans pgAdmin 4 :
--   1. schema.sql
--   2. roles_and_permissions.sql
--   3. seed.sql
--   4. operations.sql (référence / tests manuels)
-- ============================================================================
