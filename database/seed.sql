-- ============================================================================
-- Données initiales - Laboratory Equipment Inventory
-- Responsable : Fatima (Membre 2)
-- Base cible : laboratoryinventory (Amazon RDS PostgreSQL)
--
-- Les mots de passe ne sont jamais stockés en clair.
-- Les valeurs password_hash ci-dessous sont de vrais hashes Argon2id
-- générés avec argon2-cffi (format compatible avec le module de Nada).
-- Comptes de démonstration uniquement : remplacer les hashes avant toute
-- mise en production réelle.
--
-- ON CONFLICT DO NOTHING permet de relancer le script sans écraser
-- les données existantes ni provoquer d'erreur de conflit.
-- ============================================================================

-- ----------------------------------------------------------------------------
-- 1. Équipements d'exemple
-- ----------------------------------------------------------------------------
INSERT INTO equipment
    (name, category, description, serial_number, status, location, purchase_date)
VALUES
    ('Dell OptiPlex', 'Computer', 'Desktop computer - Lab A',
     'PC001', 'Available', 'Lab A', DATE '2023-01-15'),

    ('HP Monitor', 'Monitor', '24-inch LED monitor',
     'MON001', 'In Use', 'Lab A', DATE '2023-02-10'),

    ('Epson Projector', 'Projector', 'HD projector, ceiling mount',
     'PROJ001', 'Under Maintenance', 'Lab B', DATE '2022-11-05'),

    ('HP Printer', 'Printer', 'Laser printer, shared',
     'PR001', 'Out of Service', 'Lab B', DATE '2021-09-20')
ON CONFLICT (serial_number) DO NOTHING;

-- ----------------------------------------------------------------------------
-- 2. Équipement supplémentaire pour tester l'application
-- ----------------------------------------------------------------------------
INSERT INTO equipment
    (name, category, description, serial_number, status, location, purchase_date)
VALUES
    ('Dell Latitude', 'Computer', 'Laptop for mobility',
     'PC002', 'Available', 'Lab A', DATE '2024-03-01')
ON CONFLICT (serial_number) DO NOTHING;

-- ----------------------------------------------------------------------------
-- 3. Comptes utilisateurs initiaux (hashes Argon2id réels)
-- ----------------------------------------------------------------------------
INSERT INTO users
    (username, email, password_hash, role, is_active)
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
ON CONFLICT DO NOTHING;

-- ----------------------------------------------------------------------------
-- 4. Vérification après insertion
-- ----------------------------------------------------------------------------

-- Vérifier les équipements :
SELECT id, name, category, serial_number, status, location
FROM equipment
ORDER BY id;

-- Vérifier les utilisateurs :
SELECT id, username, email, role, is_active
FROM users
ORDER BY id;

-- Vérifier les statistiques :
SELECT * FROM v_inventory_stats;
