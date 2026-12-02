-- ============================================================================
-- Schéma de base de données - Laboratory Equipment Inventory (AWS RDS PostgreSQL)
-- Projet : lab-inventory-system
-- Responsable : Fatima (Membre 2 - Database Developer)
-- Validation : Nada (Membre 6) pour la table Users
-- Base cible : laboratoryinventory  |  Moteur : PostgreSQL  |  Région : eu-west-3
--
-- Ce script est IDEMPOTENT : il peut être réexécuté sans détruire les données.
-- Il ne contient AUCUN DROP TABLE afin de préserver la persistance après
-- redéploiement de l'application Elastic Beanstalk.
-- ============================================================================

-- ----------------------------------------------------------------------------
-- 1. Table Equipment (équipements du laboratoire)
-- ----------------------------------------------------------------------------
CREATE TABLE IF NOT EXISTS Equipment (
    Id           SERIAL       PRIMARY KEY,
    Name         VARCHAR(100) NOT NULL,
    Category     VARCHAR(50)  NOT NULL,
    Description  VARCHAR(255),
    SerialNumber VARCHAR(100) NOT NULL UNIQUE,   -- unicité du numéro de série
    Status       VARCHAR(30)  NOT NULL DEFAULT 'Available',
    Location     VARCHAR(100),
    PurchaseDate DATE,
    CreatedAt    TIMESTAMP    DEFAULT NOW(),

    CONSTRAINT CK_Equipment_Status
        CHECK (Status IN (
            'Available',
            'In Use',
            'Under Maintenance',
            'Out of Service'
        ))
);

-- ----------------------------------------------------------------------------
-- 2. Table Users (authentification) - proposition de Nada, validée par Fatima
--    IsActive permet de désactiver un compte sans le supprimer.
-- ----------------------------------------------------------------------------
CREATE TABLE IF NOT EXISTS Users (
    Id           SERIAL       PRIMARY KEY,
    Username     VARCHAR(50)  NOT NULL UNIQUE,
    Email        VARCHAR(100) UNIQUE,
    PasswordHash VARCHAR(255) NOT NULL,          -- hash argon2id, jamais le mot de passe en clair
    Role         VARCHAR(20)  NOT NULL DEFAULT 'employee',
    IsActive     BOOLEAN      NOT NULL DEFAULT TRUE,  -- désactivation sans suppression
    CreatedAt    TIMESTAMP    DEFAULT NOW(),

    CONSTRAINT CK_Users_Role
        CHECK (Role IN ('admin', 'employee'))
);

-- Sécurité / compatibilité : si une ancienne version de Users existe déjà
-- sans la colonne IsActive, exécuter la commande suivante une seule fois :
-- ALTER TABLE Users ADD COLUMN IsActive BOOLEAN NOT NULL DEFAULT TRUE;

-- ----------------------------------------------------------------------------
-- 3. Indexes (recherche par nom, filtres par catégorie/statut, connexion)
-- ----------------------------------------------------------------------------
CREATE INDEX IF NOT EXISTS idx_equipment_name     ON Equipment (Name);
CREATE INDEX IF NOT EXISTS idx_equipment_category ON Equipment (Category);
CREATE INDEX IF NOT EXISTS idx_equipment_status   ON Equipment (Status);
CREATE INDEX IF NOT EXISTS idx_users_email        ON Users (Email);

-- ----------------------------------------------------------------------------
-- 4. Vue utilitaire pour le dashboard (statistiques par statut)
--    Optionnelle : le backend peut l'utiliser ou faire ses propres requêtes.
-- ----------------------------------------------------------------------------
CREATE OR REPLACE VIEW v_inventory_stats AS
SELECT
    COUNT(*)                                                   AS total_equipment,
    COUNT(*) FILTER (WHERE Status = 'Available')               AS available,
    COUNT(*) FILTER (WHERE Status = 'In Use')                  AS in_use,
    COUNT(*) FILTER (WHERE Status = 'Under Maintenance')       AS under_maintenance,
    COUNT(*) FILTER (WHERE Status = 'Out of Service')          AS out_of_service
FROM Equipment;

-- ============================================================================
-- FIN DU SCHÉMA
-- Ordre d'exécution recommandé :
--   schema.sql -> roles_and_permissions.sql -> seed.sql -> operations.sql
-- ============================================================================
