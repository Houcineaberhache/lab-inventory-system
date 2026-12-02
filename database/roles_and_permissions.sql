-- ============================================================================
-- RÔLES ET PERMISSIONS - Laboratory Equipment Inventory
-- Responsable : Fatima (Membre 2)  |  Validation : Nada (Membre 6)
-- Cible : Amazon RDS PostgreSQL (laboratoryinventory) - compatible pgAdmin 4
--
-- MATRICE DE DROITS (validée par l'équipe) :
--   employee : consulter les équipements + changerleur statut UNIQUEMENT
--   admin    : TOUS les droits (CRUD équipements, gestion des comptes, stats)
-- ============================================================================
--
-- IMPORTANT - Deux niveaux de sécurité :
--   1. Ce fichier applique les droits DANS LA BASE (moindre privilège).
--   2. Le backend FastAPI doit AUSSI vérifier le rôle de l'utilisateur connecté
--      (Users.Role) : l'application se connecte actuellement avec un seul
--      utilisateur PostgreSQL. Les rôles ci-dessous servent donc aux tests
--      pgAdmin et à une future connexion par rôle.
-- ============================================================================

-- ----------------------------------------------------------------------------
-- 1. Rôles de groupe (NOLOGIN = on ne s'y connecte pas directement)
--    PostgreSQL n'a pas de "CREATE ROLE IF NOT EXISTS" : on utilise un DO bloc.
-- ----------------------------------------------------------------------------
DO $$
BEGIN
    IF NOT EXISTS (SELECT 1 FROM pg_roles WHERE rolname = 'lab_employee') THEN
        CREATE ROLE lab_employee NOLOGIN;
    END IF;
    IF NOT EXISTS (SELECT 1 FROM pg_roles WHERE rolname = 'lab_admin') THEN
        CREATE ROLE lab_admin NOLOGIN;
    END IF;
END
$$;

-- L'utilisateur courant (master user RDS) doit être membre des deux rôles
-- pour pouvoir tester avec "SET ROLE lab_employee;" dans pgAdmin.
DO $$
BEGIN
    EXECUTE format('GRANT lab_employee, lab_admin TO %I', current_user);
END
$$;

-- PostgreSQL 15+ : le schéma public n'est plus accessible à tous par défaut.
GRANT USAGE ON SCHEMA public TO lab_employee, lab_admin;

-- ----------------------------------------------------------------------------
-- 2. Droits de l'EMPLOYÉ : lecture seule + fonction de changement de statut
--    (les identifiants PostgreSQL sont en minuscules : equipment, users)
-- ----------------------------------------------------------------------------
REVOKE ALL ON equipment, users FROM PUBLIC, lab_employee;

GRANT SELECT ON equipment TO lab_employee;
GRANT SELECT ON v_inventory_stats TO lab_employee;

-- ----------------------------------------------------------------------------
-- 3. Droits de l'ADMIN : tout sur les tables, vues et séquences
-- ----------------------------------------------------------------------------
GRANT ALL PRIVILEGES ON equipment, users, v_inventory_stats TO lab_admin;
GRANT USAGE, SELECT ON SEQUENCE equipment_id_seq, users_id_seq TO lab_admin;

-- ----------------------------------------------------------------------------
-- 4. Fonction sécurisée : l'employé peut changer UNIQUEMENT le statut
--    SECURITY DEFINER : la fonction s'exécute avec les droits du propriétaire,
--    ce qui permet de modifier la table sans donner de droit UPDATE direct.
--    Elle refuse tout statut hors de la liste autorisée (même contrainte
--    CK_Equipment_Status) et tout Id inexistant.
-- ----------------------------------------------------------------------------
CREATE OR REPLACE FUNCTION change_equipment_status(p_id INTEGER, p_status VARCHAR)
RETURNS VOID
LANGUAGE plpgsql
SECURITY DEFINER
SET search_path = public
AS $$
BEGIN
    IF p_status NOT IN ('Available', 'In Use', 'Under Maintenance', 'Out of Service') THEN
        RAISE EXCEPTION 'Statut invalide : %', p_status;
    END IF;

    UPDATE equipment SET status = p_status WHERE id = p_id;

    IF NOT FOUND THEN
        RAISE EXCEPTION 'Équipement introuvable : %', p_id;
    END IF;
END;
$$;

REVOKE ALL ON FUNCTION change_equipment_status(INTEGER, VARCHAR) FROM PUBLIC;
GRANT EXECUTE ON FUNCTION change_equipment_status(INTEGER, VARCHAR)
    TO lab_employee, lab_admin;

-- ----------------------------------------------------------------------------
-- 5. VÉRIFICATION DE LA MATRICE (à exécuter dans pgAdmin après le script)
--    Résultat attendu :
--      emp_select=true   emp_insert=false  emp_update=false  emp_delete=false
--      emp_users=false   emp_change_status=true
--      admin_select=true admin_insert=true admin_update=true admin_delete=true
--      admin_users=true  admin_change_status=true
-- ----------------------------------------------------------------------------
SELECT
    has_table_privilege('lab_employee', 'equipment', 'SELECT')  AS emp_select,
    has_table_privilege('lab_employee', 'equipment', 'INSERT')  AS emp_insert,
    has_table_privilege('lab_employee', 'equipment', 'UPDATE')  AS emp_update,
    has_table_privilege('lab_employee', 'equipment', 'DELETE')  AS emp_delete,
    has_table_privilege('lab_employee', 'users',     'SELECT')  AS emp_users,
    has_function_privilege('lab_employee',
        'change_equipment_status(integer,character varying)', 'EXECUTE') AS emp_change_status,
    has_table_privilege('lab_admin', 'equipment', 'SELECT')     AS admin_select,
    has_table_privilege('lab_admin', 'equipment', 'INSERT')     AS admin_insert,
    has_table_privilege('lab_admin', 'equipment', 'UPDATE')     AS admin_update,
    has_table_privilege('lab_admin', 'equipment', 'DELETE')     AS admin_delete,
    has_table_privilege('lab_admin', 'users',     'SELECT')     AS admin_users,
    has_function_privilege('lab_admin',
        'change_equipment_status(integer,character varying)', 'EXECUTE') AS admin_change_status;

-- ----------------------------------------------------------------------------
-- 6. TEST MANUEL DANS pgAdmin 4 (à décommenter ou copier dans Query Tool)
--
--    SET ROLE lab_employee;
--    SELECT Id, Name, Status FROM equipment;                       -- OK
--    SELECT change_equipment_status(1, 'In Use');                  -- OK (statut seulement)
--    UPDATE equipment SET Name = 'Hack' WHERE Id = 1;               -- REFUSÉ
--    DELETE FROM equipment WHERE Id = 1;                           -- REFUSÉ
--    INSERT INTO equipment (name, category, serialnumber)           -- REFUSÉ
--        VALUES ('Hack', 'Test', 'HACK001');
--    SELECT * FROM users;                                          -- REFUSÉ
--    RESET ROLE;
--
--    SET ROLE lab_admin;
--    SELECT * FROM users;                                          -- OK
--    DELETE FROM equipment WHERE Id = 1;                           -- OK
--    RESET ROLE;
-- ============================================================================
