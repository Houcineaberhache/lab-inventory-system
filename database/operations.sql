-- ============================================================================
-- Opérations SQL de référence - Laboratory Equipment Inventory
-- Responsable : Fatima (Membre 2)
--
-- Toutes les requêtes sont paramétrables côté application via SQLAlchemy.
-- Les valeurs littérales ci-dessous servent à la documentation et aux tests
-- manuels dans la console RDS / pgAdmin.
-- ============================================================================

-- ----------------------------------------------------------------------------
-- CREATE : ajouter un équipement
-- ----------------------------------------------------------------------------
INSERT INTO Equipment
    (Name, Category, Description, SerialNumber, Status, Location, PurchaseDate)
VALUES
    ('Dell OptiPlex', 'Computer', 'Desktop PC', 'PC003', 'Available', 'Lab A', DATE '2024-05-10');

-- Résultat attendu : INSERT 0 1
-- Si le numéro de série existe déjà -> ERREUR (UNIQUE) :
-- INSERT INTO Equipment (Name, Category, SerialNumber) VALUES ('PC doublon','Computer','PC001');

-- ----------------------------------------------------------------------------
-- READ : consulter les équipements
-- ----------------------------------------------------------------------------
-- Tous les équipements
SELECT Id, Name, Category, Description, SerialNumber, Status, Location, PurchaseDate, CreatedAt
FROM Equipment
ORDER BY Id;

-- Recherche par nom (le backend utilisera un paramètre : %Dell%)
SELECT Id, Name, Category, SerialNumber, Status
FROM Equipment
WHERE Name ILIKE '%Dell%'
ORDER BY Id;

-- Filtre par catégorie
SELECT Id, Name, SerialNumber, Status FROM Equipment WHERE Category = 'Computer';

-- Filtre par statut
SELECT Id, Name, SerialNumber, Status FROM Equipment WHERE Status = 'Under Maintenance';

-- Détail d'un équipement (paramètre : Id)
SELECT * FROM Equipment WHERE Id = 1;

-- ----------------------------------------------------------------------------
-- UPDATE : modifier les informations
-- ----------------------------------------------------------------------------
UPDATE Equipment
SET Name        = 'Dell OptiPlex 7010',
    Category    = 'Computer',
    Description = 'Desktop computer, upgraded RAM',
    Location    = 'Lab C',
    PurchaseDate = DATE '2024-06-01'
WHERE Id = 1;

-- ----------------------------------------------------------------------------
-- Changer le statut (Available -> In Use -> Under Maintenance -> Out of Service)
-- ADMIN : UPDATE direct autorisé (droits complets).
-- EMPLOYÉ : droit UPDATE direct REFUSÉ ; il doit appeler la fonction sécurisée
--           change_equipment_status(id, statut) définie dans
--           roles_and_permissions.sql (elle ne modifie que la colonne Status).
-- ----------------------------------------------------------------------------
UPDATE Equipment SET Status = 'Under Maintenance' WHERE Id = 1;
-- Résultat attendu : UPDATE 1

SELECT change_equipment_status(1, 'In Use');
-- Réservé à lab_employee / lab_admin ; refuse un statut invalide ou un Id inconnu.

-- Statut invalide -> ERREUR (CK_Equipment_Status) :
-- UPDATE Equipment SET Status = 'Broken' WHERE Id = 1;

-- ----------------------------------------------------------------------------
-- Statistiques du dashboard (vue définie dans schema.sql)
-- ----------------------------------------------------------------------------
SELECT * FROM v_inventory_stats;

-- Équivalent sans vue :
SELECT
    COUNT(*) AS total,
    COUNT(*) FILTER (WHERE Status = 'Available')         AS available,
    COUNT(*) FILTER (WHERE Status = 'In Use')            AS in_use,
    COUNT(*) FILTER (WHERE Status = 'Under Maintenance') AS under_maintenance,
    COUNT(*) FILTER (WHERE Status = 'Out of Service')    AS out_of_service
FROM Equipment;

-- ----------------------------------------------------------------------------
-- DELETE : supprimer un équipement (réservé aux administrateurs côté API)
-- ----------------------------------------------------------------------------
DELETE FROM Equipment WHERE Id = 1;
-- Résultat attendu : DELETE 1

-- ----------------------------------------------------------------------------
-- Gestion des utilisateurs (admin uniquement côté application)
-- ----------------------------------------------------------------------------
-- Créer un employé (le hash doit être généré par le code Python, jamais en clair)
INSERT INTO Users (Username, Email, PasswordHash, Role)
VALUES ('employee2', 'employee2@lab.local', '<HASH_ARGON2_ICI>', 'employee');

-- Lister les comptes
SELECT Id, Username, Email, Role, IsActive, CreatedAt FROM Users ORDER BY Id;

-- Désactiver un compte sans le supprimer
UPDATE Users SET IsActive = FALSE WHERE Username = 'employee';

-- Réactiver
UPDATE Users SET IsActive = TRUE WHERE Username = 'employee';

-- Rôle invalide -> ERREUR (CK_Users_Role) :
-- INSERT INTO Users (Username, PasswordHash, Role) VALUES ('bad', 'hash', 'manager');

-- ----------------------------------------------------------------------------
-- MATRICE DE DROITS (voir roles_and_permissions.sql)
--   employee : SELECT sur Equipment + v_inventory_stats,
--              EXECUTE sur change_equipment_status(id, statut) uniquement.
--   admin    : ALL sur Equipment, Users, v_inventory_stats et séquences.
--   => Employé : consulter + changer statut. Admin : tout.
-- ----------------------------------------------------------------------------

-- Ce que l'employé PEUT faire :
SELECT Id, Name, SerialNumber, Status FROM Equipment;          -- OK
SELECT change_equipment_status(1, 'Out of Service');           -- OK

-- Ce que l'employé NE PEUT PAS faire (doit lever une erreur) :
-- INSERT INTO Equipment (Name, Category, SerialNumber) VALUES ('X','Test','X001');
-- DELETE FROM Equipment WHERE Id = 1;
-- UPDATE Equipment SET Name = 'X' WHERE Id = 1;
-- SELECT * FROM Users;

-- ----------------------------------------------------------------------------
-- Contrôle de persistance (à refaire après un redéploiement Elastic Beanstalk)
-- ----------------------------------------------------------------------------
-- 1. Noter le nombre d'enregistrements et un statut avant le déploiement
SELECT COUNT(*) AS nb_equipements FROM Equipment;
SELECT Id, Name, Status FROM Equipment WHERE SerialNumber = 'DELL-DEMO';

-- 2. Redéployer l'application (le code change, la base RDS reste intacte)

-- 3. Rejouer les mêmes requêtes : les résultats doivent être identiques
SELECT COUNT(*) AS nb_equipements FROM Equipment;
SELECT Id, Name, Status FROM Equipment WHERE SerialNumber = 'DELL-DEMO';
