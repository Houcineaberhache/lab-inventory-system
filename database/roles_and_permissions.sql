-- ============================================================================
-- RÔLES ET PERMISSIONS - Laboratory Equipment Inventory
-- Responsable : Fatima (Membre 2)
-- Validation : Nada (Membre 6)
-- Cible : Amazon RDS PostgreSQL - laboratoryinventory
--
-- MATRICE DES PERMISSIONS :
-- employee : consulter les équipements + changer uniquement leur statut
-- admin    : CRUD équipements + gestion des comptes + consultation des stats
--
-- IMPORTANT :
-- Les rôles PostgreSQL sont différents des rôles applicatifs stockés
-- dans users.role.
-- Le backend FastAPI doit aussi vérifier les permissions applicatives.
-- ============================================================================

-- ----------------------------------------------------------------------------
-- 1. Création des rôles PostgreSQL
-- ----------------------------------------------------------------------------

DO $$
BEGIN
    IF NOT EXISTS (
        SELECT 1 FROM pg_roles WHERE rolname = 'lab_employee'
    ) THEN
        CREATE ROLE lab_employee NOLOGIN;
    END IF;

    IF NOT EXISTS (
        SELECT 1 FROM pg_roles WHERE rolname = 'lab_admin'
    ) THEN
        CREATE ROLE lab_admin NOLOGIN;
    END IF;
END
$$;

-- Le compte courant peut tester les deux rôles dans pgAdmin (SET ROLE ...).
-- Ne pas utiliser le master user RDS comme compte applicatif non filtré.
DO $$
BEGIN
    EXECUTE format(
        'GRANT lab_employee, lab_admin TO %I',
        current_user
    );
END
$$;

GRANT USAGE ON SCHEMA public TO lab_employee, lab_admin;

-- ----------------------------------------------------------------------------
-- 2. Permissions de l'employé
-- ----------------------------------------------------------------------------

REVOKE ALL ON equipment, users, v_inventory_stats FROM PUBLIC, lab_employee;

-- Consultation des équipements uniquement (aucun accès aux stats ni à users).
GRANT SELECT ON equipment TO lab_employee;

-- Aucun droit direct de modification sur les tables.
-- L'employé ne peut pas consulter la table users ni la vue v_inventory_stats.

-- ----------------------------------------------------------------------------
-- 3. Permissions de l'administrateur
-- ----------------------------------------------------------------------------

GRANT SELECT, INSERT, UPDATE, DELETE
ON equipment, users TO lab_admin;

GRANT SELECT ON v_inventory_stats TO lab_admin;

GRANT USAGE, SELECT
ON SEQUENCE equipment_id_seq, users_id_seq
TO lab_admin;

-- ----------------------------------------------------------------------------
-- 4. Fonction permettant à l'employé de modifier uniquement le statut
-- ----------------------------------------------------------------------------

CREATE OR REPLACE FUNCTION public.change_equipment_status(
    p_id INTEGER,
    p_status VARCHAR
)
RETURNS VOID
LANGUAGE plpgsql
SECURITY DEFINER
SET search_path = pg_catalog, public
AS $$
BEGIN
    IF p_status IS NULL OR p_status NOT IN (
        'Available',
        'In Use',
        'Under Maintenance',
        'Out of Service'
    ) THEN
        RAISE EXCEPTION 'Statut invalide : %', p_status;
    END IF;

    UPDATE public.equipment
    SET status = p_status
    WHERE id = p_id;

    IF NOT FOUND THEN
        RAISE EXCEPTION 'Équipement introuvable : %', p_id;
    END IF;
END;
$$;

-- Retirer le droit d'exécuter la fonction à PUBLIC.
REVOKE ALL ON FUNCTION public.change_equipment_status(INTEGER, VARCHAR)
FROM PUBLIC;

-- Autoriser les deux rôles à appeler la fonction.
GRANT EXECUTE
ON FUNCTION public.change_equipment_status(INTEGER, VARCHAR)
TO lab_employee, lab_admin;

-- ----------------------------------------------------------------------------
-- 5. Vérification des permissions
-- ----------------------------------------------------------------------------

SELECT
    has_table_privilege('lab_employee', 'equipment', 'SELECT')
        AS emp_select,
    has_table_privilege('lab_employee', 'equipment', 'INSERT')
        AS emp_insert,
    has_table_privilege('lab_employee', 'equipment', 'UPDATE')
        AS emp_update,
    has_table_privilege('lab_employee', 'equipment', 'DELETE')
        AS emp_delete,
    has_table_privilege('lab_employee', 'users', 'SELECT')
        AS emp_users,
    has_table_privilege('lab_employee', 'v_inventory_stats', 'SELECT')
        AS emp_stats,
    has_function_privilege(
        'lab_employee',
        'public.change_equipment_status(integer,character varying)',
        'EXECUTE'
    ) AS emp_change_status,
    has_table_privilege('lab_admin', 'equipment', 'SELECT')
        AS admin_select,
    has_table_privilege('lab_admin', 'equipment', 'INSERT')
        AS admin_insert,
    has_table_privilege('lab_admin', 'equipment', 'UPDATE')
        AS admin_update,
    has_table_privilege('lab_admin', 'equipment', 'DELETE')
        AS admin_delete,
    has_table_privilege('lab_admin', 'users', 'SELECT')
        AS admin_users,
    has_table_privilege('lab_admin', 'v_inventory_stats', 'SELECT')
        AS admin_stats,
    has_function_privilege(
        'lab_admin',
        'public.change_equipment_status(integer,character varying)',
        'EXECUTE'
    ) AS admin_change_status;

-- ----------------------------------------------------------------------------
-- FIN DU SCRIPT
-- ============================================================================
