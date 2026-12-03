-- ============================================================================
-- Opérations SQL de référence - Laboratory Equipment Inventory
-- Responsable : Fatima (Membre 2 - Database Developer)
-- Base cible : laboratoryinventory (Amazon RDS PostgreSQL)
--
-- Toutes les requêtes de l'application seront paramétrées via SQLAlchemy.
-- Les valeurs littérales ci-dessous servent à la documentation et aux tests
-- manuels dans pgAdmin 4.
--
-- IMPORTANT :
-- - Respecter les permissions définies dans roles_and_permissions.sql.
-- - Les employés ne peuvent pas consulter les statistiques ni la table users.
-- - Les opérations UPDATE et DELETE directes sont réservées aux admins.
-- - Ne pas exécuter les exemples destructifs sur des données réelles.
-- ============================================================================


-- ----------------------------------------------------------------------------
-- 1. CREATE : ajouter un équipement
-- ----------------------------------------------------------------------------

INSERT INTO equipment
    (name, category, description, serial_number, status, location, purchase_date)
VALUES
    ('Dell OptiPlex', 'Computer', 'Desktop PC',
     'PC003', 'Available', 'Lab A', DATE '2024-05-10')
ON CONFLICT (serial_number) DO NOTHING;

-- Résultat attendu (première exécution) : INSERT 0 1
--
-- Si le numéro de série existe déjà sans ON CONFLICT, PostgreSQL renvoie
-- une erreur UNIQUE (23505). Exemple à tester en environnement de test :
--
-- INSERT INTO equipment (name, category, serial_number)
-- VALUES ('PC doublon', 'Computer', 'PC001');


-- ----------------------------------------------------------------------------
-- 2. READ : consulter les équipements
-- ----------------------------------------------------------------------------

-- Tous les équipements
SELECT
    id, name, category, description, serial_number,
    status, location, purchase_date, created_at
FROM equipment
ORDER BY id;

-- Recherche par nom (exemple : %Dell%)
SELECT
    id, name, category, serial_number, status
FROM equipment
WHERE name ILIKE '%Dell%'
ORDER BY id;

-- Filtrer par catégorie
SELECT id, name, serial_number, status
FROM equipment
WHERE category = 'Computer';

-- Filtrer par statut
SELECT id, name, serial_number, status
FROM equipment
WHERE status = 'Under Maintenance';

-- Consulter le détail d'un équipement (exemple : id = 1)
SELECT *
FROM equipment
WHERE id = 1;


-- ----------------------------------------------------------------------------
-- 3. UPDATE : modifier les informations d'un équipement
-- ----------------------------------------------------------------------------

-- ADMIN UNIQUEMENT.
-- Exemple de modification : utiliser un équipement de test identifié.
--
-- UPDATE equipment
-- SET name = 'Dell OptiPlex 7010',
--     category = 'Computer',
--     description = 'Desktop computer, upgraded RAM',
--     location = 'Lab C',
--     purchase_date = DATE '2024-06-01'
-- WHERE serial_number = 'PC003';
--
-- Résultat attendu si l'équipement existe : UPDATE 1


-- ----------------------------------------------------------------------------
-- 4. Changer le statut d'un équipement
-- ----------------------------------------------------------------------------
-- ADMIN :
-- Peut modifier directement le statut avec UPDATE ou appeler la fonction.
--
-- EMPLOYÉ :
-- Ne possède pas le droit UPDATE direct.
-- Il doit utiliser la fonction sécurisée :
-- public.change_equipment_status(id, statut).
--
-- Statuts autorisés :
--   Available
--   In Use
--   Under Maintenance
--   Out of Service

-- Exemple ADMIN uniquement :
--
-- UPDATE equipment
-- SET status = 'Under Maintenance'
-- WHERE serial_number = 'PC003';

-- Exemple EMPLOYÉ ou ADMIN (testé en environnement de test) :
-- SELECT public.change_equipment_status(1, 'In Use');

-- La fonction refuse :
-- - un statut invalide ;
-- - un identifiant inexistant.
--
-- Exemple de statut invalide (à tester uniquement en environnement de test) :
-- SELECT public.change_equipment_status(1, 'Broken');


-- ----------------------------------------------------------------------------
-- 5. Statistiques du dashboard (ADMIN UNIQUEMENT)
-- ----------------------------------------------------------------------------
-- Les employés ne sont PAS autorisés à consulter cette vue.
-- L'accès est réservé au rôle lab_admin.

-- SELECT depuis la vue :
-- SELECT * FROM public.v_inventory_stats;

-- Équivalent sans vue (ADMIN UNIQUEMENT) :
--
-- SELECT
--     COUNT(*) AS total,
--     COUNT(*) FILTER (WHERE status = 'Available') AS available,
--     COUNT(*) FILTER (WHERE status = 'In Use') AS in_use,
--     COUNT(*) FILTER (WHERE status = 'Under Maintenance')
--         AS under_maintenance,
--     COUNT(*) FILTER (WHERE status = 'Out of Service')
--         AS out_of_service
-- FROM equipment;


-- ----------------------------------------------------------------------------
-- 6. DELETE : supprimer un équipement (ADMIN UNIQUEMENT)
-- ----------------------------------------------------------------------------

-- Exemple réservé à l'administrateur.
-- Garder cette requête commentée pour éviter une suppression accidentelle.
--
-- DELETE FROM equipment
-- WHERE serial_number = 'PC003';
--
-- Résultat attendu si l'équipement existe : DELETE 1


-- ----------------------------------------------------------------------------
-- 7. Gestion des utilisateurs (ADMIN UNIQUEMENT côté application)
-- ----------------------------------------------------------------------------

-- Créer un employé.
-- Le hash doit être un véritable hash Argon2id fourni ou généré
-- par le mécanisme d'authentification de Nada.
--
-- INSERT INTO users (username, email, password_hash, role)
-- VALUES (
--     'employee2',
--     'employee2@lab.local',
--     '<HASH_ARGON2ID_VALIDE>',
--     'employee'
-- );

-- Lister les comptes (ADMIN uniquement)
-- SELECT id, username, email, role, is_active, created_at
-- FROM users
-- ORDER BY id;

-- Désactiver un compte (ADMIN uniquement)
-- UPDATE users
-- SET is_active = FALSE
-- WHERE username = 'employee';

-- Réactiver un compte (ADMIN uniquement)
-- UPDATE users
-- SET is_active = TRUE
-- WHERE username = 'employee';

-- Rôle invalide : doit être refusé par la contrainte ck_users_role.
--
-- INSERT INTO users (username, email, password_hash, role)
-- VALUES ('bad', 'bad@lab.local', 'hash_test', 'manager');


-- ----------------------------------------------------------------------------
-- 8. MATRICE DES DROITS
-- ----------------------------------------------------------------------------
--
-- EMPLOYEE (lab_employee) :
--   - SELECT sur equipment.
--   - EXECUTE sur public.change_equipment_status(id, statut).
--   - Aucun accès à users.
--   - Aucun accès à v_inventory_stats.
--   - Aucun INSERT, DELETE ou UPDATE direct sur equipment.
--
-- ADMIN (lab_admin) :
--   - SELECT, INSERT, UPDATE, DELETE sur equipment.
--   - SELECT, INSERT, UPDATE, DELETE sur users.
--   - SELECT sur v_inventory_stats.
--   - USAGE et SELECT sur les séquences nécessaires.
--   - EXECUTE sur public.change_equipment_status.
--
-- IMPORTANT :
-- Les droits PostgreSQL sont définis dans roles_and_permissions.sql.
-- FastAPI doit également vérifier les rôles des utilisateurs authentifiés.


-- ----------------------------------------------------------------------------
-- 9. Tests des permissions dans pgAdmin 4
-- ----------------------------------------------------------------------------

-- À exécuter séparément après configuration des rôles.
--
-- Pour tester les droits EMPLOYEE :
--
-- SET ROLE lab_employee;
--
-- Cette requête doit fonctionner :
-- SELECT id, name, serial_number, status FROM equipment;
--
-- Cette fonction doit être accessible :
-- SELECT public.change_equipment_status(1, 'Out of Service');
--
-- Ces opérations doivent être refusées :
-- INSERT INTO equipment (name, category, serial_number)
-- VALUES ('X', 'Test', 'X001');
--
-- DELETE FROM equipment WHERE id = 1;
--
-- UPDATE equipment SET name = 'X' WHERE id = 1;
--
-- SELECT * FROM users;
--
-- SELECT * FROM public.v_inventory_stats;
--
-- RESET ROLE;
--
-- Pour tester les droits ADMIN :
--
-- SET ROLE lab_admin;
-- SELECT * FROM public.v_inventory_stats;
-- RESET ROLE;


-- ----------------------------------------------------------------------------
-- 10. Contrôle de persistance
-- ----------------------------------------------------------------------------
-- Objectif : vérifier que les données RDS restent présentes après
-- un redéploiement de l'application Elastic Beanstalk.
--
-- Créer une seule fois l'équipement de test :
--
-- INSERT INTO equipment
--     (name, category, description, serial_number, status, location)
-- VALUES
--     ('Dell Demo', 'Computer', 'Equipment for persistence testing',
--      'DELL-DEMO', 'Available', 'Lab Test')
-- ON CONFLICT (serial_number) DO NOTHING;
--
-- 1. Avant le redéploiement :
-- SELECT COUNT(*) AS nb_equipements FROM equipment;
-- SELECT id, name, status FROM equipment WHERE serial_number = 'DELL-DEMO';
--
-- 2. Redéployer l'application.
-- Le code change, mais la base de données RDS doit conserver ses données.
--
-- 3. Après le redéploiement :
-- SELECT COUNT(*) AS nb_equipements FROM equipment;
-- SELECT id, name, status FROM equipment WHERE serial_number = 'DELL-DEMO';

-- ============================================================================
-- FIN DU FICHIER operations.sql
-- ============================================================================
