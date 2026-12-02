-- ============================================================================
-- Données initiales - Laboratory Equipment Inventory
-- Responsable : Fatima (Membre 2)
-- Base cible : laboratoryinventory (Amazon RDS PostgreSQL)
--
-- IMPORTANT :
--  - Les mots de passe ne sont JAMAIS stockés en clair. Les hashes ci-dessous
--    sont de vrais hashes argon2id générés avec argon2-cffi (PasswordHasher).
--  - Comptes de DÉMONSTRATION uniquement. À changer avant toute mise en
--    production réelle. Nada (Membre 6) générera les hashes définitifs.
--  - `ON CONFLICT ... DO NOTHING` rend ce script réexécutable sans doublons
--    et sans écraser des données déjà présentes dans RDS.
-- ============================================================================

-- ----------------------------------------------------------------------------
-- 1. Équipements d'exemple (4 enregistrements du cahier des charges)
-- ----------------------------------------------------------------------------
INSERT INTO Equipment
    (Name, Category, Description, SerialNumber, Status, Location, PurchaseDate)
VALUES
    ('Dell OptiPlex',  'Computer',  'Desktop computer - Lab A',   'PC001',   'Available',         'Lab A', DATE '2023-01-15'),
    ('HP Monitor',     'Monitor',   '24-inch LED monitor',        'MON001',  'In Use',            'Lab A', DATE '2023-02-10'),
    ('Epson Projector','Projector', 'HD projector, ceiling mount', 'PROJ001', 'Under Maintenance', 'Lab B', DATE '2022-11-05'),
    ('HP Printer',     'Printer',   'Laser printer, shared',      'PR001',   'Out of Service',    'Lab B', DATE '2021-09-20')
ON CONFLICT (SerialNumber) DO NOTHING;

-- Un enregistrement supplémentaire pour tester l'ajout via l'application
INSERT INTO Equipment
    (Name, Category, Description, SerialNumber, Status, Location, PurchaseDate)
VALUES
    ('Dell Latitude', 'Computer', 'Laptop for mobility', 'PC002', 'Available', 'Lab A', DATE '2024-03-01')
ON CONFLICT (SerialNumber) DO NOTHING;

-- ----------------------------------------------------------------------------
-- 2. Comptes utilisateurs initiaux
--    admin    / Admin@123  -> rôle admin    (accès complet)
--    employee / Emp@123    -> rôle employee (lecture + changement de statut)
--
--    Hashes argon2id (m=65536, t=3, p=4) générés par :
--        from argon2 import PasswordHasher
--        PasswordHasher().hash('Admin@123')
-- ----------------------------------------------------------------------------
INSERT INTO Users
    (Username, Email, PasswordHash, Role, IsActive)
VALUES
    (
        'admin',
        'admin@lab.local',
        '$argon2id$v=19$m=65536,t=3,p=4$EjUFnH+08vtN4v+E2jx2ng$BOHl28ysvnU08JAh+GQK1y2JcNBjhukdOAK8HWRKEgo',
        'admin',
        TRUE
    ),
    (
        'employee',
        'employee@lab.local',
        '$argon2id$v=19$m=65536,t=3,p=4$sQ+5eO93Aqsmjgyq+dOAUw$mgPPaTdzdbf5YwqhCgTgBPtou80uU4/0UiByiSXC05Q',
        'employee',
        TRUE
    )
ON CONFLICT (Username) DO NOTHING;

-- ----------------------------------------------------------------------------
-- 3. Vérification rapide après insertion
-- ----------------------------------------------------------------------------
-- SELECT Id, Name, Category, SerialNumber, Status FROM Equipment ORDER BY Id;
-- SELECT Id, Username, Email, Role, IsActive FROM Users ORDER BY Id;
-- SELECT * FROM v_inventory_stats;
