# -*- coding: utf-8 -*-
"""
============================================================================
Test local de la base de données - Laboratory Equipment Inventory
Responsable : Fatima (Membre 2 - Database Developer)
============================================================================

Pourquoi SQLite ?
    Permet d'exécuter une batterie de tests complète hors-ligne (sans serveur
    PostgreSQL local) avant le déploiement sur Amazon RDS.
    Le schéma local suit exactement les noms snake_case de database/schema.sql.

    Différences SQLite <-> PostgreSQL (schema.sql) :
        SERIAL                 -> INTEGER PRIMARY KEY AUTOINCREMENT
        NOW()                  -> CURRENT_TIMESTAMP
        ILIKE                  -> LIKE
        DATE '2023-01-15'      -> '2023-01-15'
        FILTER (WHERE ...)     -> SUM(CASE WHEN ... THEN 1 ELSE 0 END)

Usage :
    python database/local_test.py

Sorties :
    - database/lab_inventory_local.db   (base locale générée)
    - database/testing_results.txt      (rapport de tests)
============================================================================
"""

from __future__ import annotations

import os
import sqlite3
import sys
from datetime import datetime
from pathlib import Path

from argon2 import PasswordHasher
from argon2.exceptions import VerifyMismatchError

BASE_DIR = Path(__file__).resolve().parent
DB_PATH = BASE_DIR / "lab_inventory_local.db"
RESULTS_PATH = BASE_DIR / "testing_results.txt"

# Vrais hashes argon2id générés avec argon2-cffi (identiques à seed.sql)
ADMIN_USERNAME = "admin"
ADMIN_HASH = (
    "$argon2id$v=19$m=65536,t=3,p=4$EjUFnH+08vtN4v+E2jx2ng$"
    "BOHl28ysvnU08JAh+GQK1y2JcNBjhukdOAK8HWRKEgo"
)
EMP_USERNAME = "employee"
EMP_HASH = (
    "$argon2id$v=19$m=65536,t=3,p=4$sQ+5eO93Aqsmjgyq+dOAUw$"
    "mgPPaTdzdbf5YwqhCgTgBPtou80uU4/0UiByiSXC05Q"
)


class Report:
    def __init__(self) -> None:
        self.lines: list[str] = []
        self.passed = 0
        self.failed = 0

    def title(self, text: str) -> None:
        self.lines.append("")
        self.lines.append(text)
        self.lines.append("-" * len(text))

    def check(self, name: str, condition: bool, detail: str = "") -> None:
        status = "PASS" if condition else "FAIL"
        if condition:
            self.passed += 1
        else:
            self.failed += 1
        line = f"[{status}] {name}"
        if detail:
            line += f"  -> {detail}"
        self.lines.append(line)

    def info(self, text: str) -> None:
        self.lines.append(f"       {text}")

    def save(self) -> None:
        header = [
            "=" * 78,
            "RAPPORT DE TESTS - BASE DE DONNEES LOCALE (Fatima, Membre 2)",
            "Projet : lab-inventory-system / Laboratory Equipment Inventory",
            f"Date   : {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}",
            f"Fichier: {DB_PATH}",
            "=" * 78,
        ]
        summary = [
            "",
            "=" * 78,
            f"RESULTAT : {self.passed} test(s) reussi(s), {self.failed} echec(s).",
            "CONCLUSION : " + (
                "Toutes les taches de la Membre 2 sont validees localement."
                if self.failed == 0
                else "Certains tests ont echoue - voir les lignes [FAIL]."
            ),
            "=" * 78,
        ]
        RESULTS_PATH.write_text(
            "\n".join(header + self.lines + summary) + "\n", encoding="utf-8"
        )


def connect() -> sqlite3.Connection:
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn


def build_schema(conn: sqlite3.Connection) -> None:
    """Schéma local équivalent à database/schema.sql (adapté à SQLite)."""
    conn.executescript(
        """
        DROP VIEW IF EXISTS v_inventory_stats;
        DROP TABLE IF EXISTS equipment;
        DROP TABLE IF EXISTS users;

        CREATE TABLE equipment (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name VARCHAR(100) NOT NULL,
            category VARCHAR(50) NOT NULL,
            description VARCHAR(255),
            serial_number VARCHAR(100) NOT NULL UNIQUE,
            status VARCHAR(30) NOT NULL DEFAULT 'Available',
            location VARCHAR(100),
            purchase_date DATE,
            created_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
            CONSTRAINT ck_equipment_status
                CHECK (status IN ('Available', 'In Use', 'Under Maintenance', 'Out of Service'))
        );

        CREATE TABLE users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            username VARCHAR(50) NOT NULL UNIQUE,
            email VARCHAR(100) NOT NULL UNIQUE,
            password_hash VARCHAR(255) NOT NULL,
            role VARCHAR(20) NOT NULL DEFAULT 'employee',
            is_active BOOLEAN NOT NULL DEFAULT 1,
            created_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
            CONSTRAINT ck_users_role CHECK (role IN ('admin', 'employee'))
        );

        CREATE INDEX idx_equipment_name ON equipment (name);
        CREATE INDEX idx_equipment_category ON equipment (category);
        CREATE INDEX idx_equipment_status ON equipment (status);

        CREATE VIEW v_inventory_stats AS
        SELECT
            COUNT(*) AS total_equipment,
            SUM(CASE WHEN status = 'Available' THEN 1 ELSE 0 END) AS available,
            SUM(CASE WHEN status = 'In Use' THEN 1 ELSE 0 END) AS in_use,
            SUM(CASE WHEN status = 'Under Maintenance' THEN 1 ELSE 0 END) AS under_maintenance,
            SUM(CASE WHEN status = 'Out of Service' THEN 1 ELSE 0 END) AS out_of_service
        FROM equipment;
        """
    )
    conn.commit()


def seed(conn: sqlite3.Connection) -> None:
    """Données d'exemple (identiques à database/seed.sql)."""
    conn.executemany(
        """
        INSERT INTO equipment
            (name, category, description, serial_number, status, location, purchase_date)
        VALUES (?, ?, ?, ?, ?, ?, ?)
        """,
        [
            ("Dell OptiPlex", "Computer", "Desktop computer - Lab A", "PC001", "Available", "Lab A", "2023-01-15"),
            ("HP Monitor", "Monitor", "24-inch LED monitor", "MON001", "In Use", "Lab A", "2023-02-10"),
            ("Epson Projector", "Projector", "HD projector, ceiling mount", "PROJ001", "Under Maintenance", "Lab B", "2022-11-05"),
            ("HP Printer", "Printer", "Laser printer, shared", "PR001", "Out of Service", "Lab B", "2021-09-20"),
            ("Dell Latitude", "Computer", "Laptop for mobility", "PC002", "Available", "Lab A", "2024-03-01"),
        ],
    )
    conn.executemany(
        """
        INSERT INTO users (username, email, password_hash, role, is_active)
        VALUES (?, ?, ?, ?, ?)
        """,
        [
            (ADMIN_USERNAME, "admin@lab.local", ADMIN_HASH, "admin", 1),
            (EMP_USERNAME, "employee@lab.local", EMP_HASH, "employee", 1),
        ],
    )
    conn.commit()


def scalar(conn: sqlite3.Connection, sql: str, params: tuple = ()) -> object:
    row = conn.execute(sql, params).fetchone()
    return row[0] if row else None


def run() -> int:
    report = Report()

    # --- 1. Schéma -----------------------------------------------------------
    report.title("1. STRUCTURE DE LA BASE (schema.sql)")
    build_schema(conn := connect())
    tables = {
        r[0]
        for r in conn.execute("SELECT name FROM sqlite_master WHERE type='table'")
    }
    views = {
        r[0]
        for r in conn.execute("SELECT name FROM sqlite_master WHERE type='view'")
    }
    report.check("Table equipment créée", "equipment" in tables)
    report.check("Table users créée", "users" in tables)
    report.check("Vue v_inventory_stats créée", "v_inventory_stats" in views)

    eq_cols = {r[1] for r in conn.execute("PRAGMA table_info(equipment)")}
    us_cols = {r[1] for r in conn.execute("PRAGMA table_info(users)")}
    expected_eq = {
        "id", "name", "category", "description", "serial_number",
        "status", "location", "purchase_date", "created_at",
    }
    expected_us = {
        "id", "username", "email", "password_hash", "role", "is_active", "created_at",
    }
    report.check("Colonnes equipment conformes", expected_eq == eq_cols,
                 f"{len(expected_eq)} colonnes attendues")
    report.check("Colonnes users conformes (dont is_active de Nada)",
                 expected_us == us_cols, f"{len(expected_us)} colonnes attendues")
    eq_pk = [r[1] for r in conn.execute("PRAGMA table_info(equipment)") if r[5] == 1]
    us_pk = [r[1] for r in conn.execute("PRAGMA table_info(users)") if r[5] == 1]
    report.check("Clé primaire equipment = id", eq_pk == ["id"], str(eq_pk))
    report.check("Clé primaire users = id", us_pk == ["id"], str(us_pk))
    report.check("serial_number unique",
                 _has_unique(conn, "equipment", "serial_number"))

    # --- 2. Contraintes ------------------------------------------------------
    report.title("2. CONTRAINTES (CHECK, UNIQUE, DEFAULT)")
    default_status = scalar(
        conn,
        "INSERT INTO equipment (name, category, serial_number) "
        "VALUES ('DefaultTest','Test','DEF001') RETURNING status",
    )
    conn.rollback()
    report.check("Défaut status = 'Available'", default_status == "Available",
                 str(default_status))
    default_role = scalar(
        conn,
        "INSERT INTO users (username, email, password_hash) "
        "VALUES ('deftest','deftest@lab.local','hash') RETURNING role",
    )
    conn.rollback()
    report.check("Défaut role = 'employee'", default_role == "employee", str(default_role))
    default_active = scalar(
        conn,
        "INSERT INTO users (username, email, password_hash) "
        "VALUES ('deftest2','deftest2@lab.local','hash') RETURNING is_active",
    )
    conn.rollback()
    report.check("Défaut is_active = TRUE", default_active == 1, str(default_active))

    try:
        conn.execute(
            "INSERT INTO equipment (name, category, serial_number, status) "
            "VALUES ('Bad','Test','BAD001','Broken')"
        )
        conn.rollback()
        report.check("ck_equipment_status refuse un statut invalide", False)
    except sqlite3.IntegrityError:
        conn.rollback()
        report.check("ck_equipment_status refuse un statut invalide", True,
                     "'Broken' rejeté")

    try:
        conn.execute(
            "INSERT INTO users (username, email, password_hash, role) "
            "VALUES ('badrole','bad@lab.local','hash','manager')"
        )
        conn.rollback()
        report.check("ck_users_role refuse un rôle invalide", False)
    except sqlite3.IntegrityError:
        conn.rollback()
        report.check("ck_users_role refuse un rôle invalide", True, "'manager' rejeté")

    try:
        conn.execute(
            "INSERT INTO equipment (name, category, serial_number) "
            "VALUES ('Doublon','Test','DUP001')"
        )
        conn.execute(
            "INSERT INTO equipment (name, category, serial_number) "
            "VALUES ('Doublon2','Test','DUP001')"
        )
        conn.rollback()
        report.check("serial_number unique (UNIQUE)", False)
    except sqlite3.IntegrityError:
        conn.rollback()
        report.check("serial_number unique (UNIQUE)", True, "doublon rejeté")

    # --- 3. Données d'exemple ------------------------------------------------
    report.title("3. DONNÉES D'EXEMPLE (seed.sql)")
    seed(conn)
    nb_eq = scalar(conn, "SELECT COUNT(*) FROM equipment")
    nb_users = scalar(conn, "SELECT COUNT(*) FROM users")
    report.check("5 équipements insérés", nb_eq == 5, f"count={nb_eq}")
    report.check("2 comptes insérés (admin + employee)", nb_users == 2,
                 f"count={nb_users}")

    expected_serials = {"PC001", "MON001", "PROJ001", "PR001", "PC002"}
    serials = {r[0] for r in conn.execute("SELECT serial_number FROM equipment")}
    report.check("Numéros de série conformes au cahier des charges",
                 serials == expected_serials, ", ".join(sorted(serials)))

    roles = dict(conn.execute("SELECT username, role FROM users").fetchall())
    report.check("Rôle admin attribué", roles.get(ADMIN_USERNAME) == "admin")
    report.check("Rôle employee attribué", roles.get(EMP_USERNAME) == "employee")

    ph = PasswordHasher()
    stored = dict(conn.execute("SELECT username, password_hash FROM users").fetchall())
    report.check("Aucun mot de passe en clair",
                 all(str(h).startswith("$argon2id$") for h in stored.values()))
    report.check("Hash argon2id pour admin",
                 str(stored.get(ADMIN_USERNAME, "")).startswith("$argon2id$"))
    report.check("Hash argon2id pour employee",
                 str(stored.get(EMP_USERNAME, "")).startswith("$argon2id$"))
    for label, env_var, key in (
        ("admin", "LOCAL_TEST_ADMIN_PASSWORD", ADMIN_USERNAME),
        ("employee", "LOCAL_TEST_EMP_PASSWORD", EMP_USERNAME),
    ):
        pwd = os.getenv(env_var)
        if not pwd:
            report.info(f"Vérification hash {label} ignorée ({env_var} non définie)")
            continue
        try:
            ph.verify(stored[key], pwd)
            report.check(f"Hash {label} vérifiable", True, "mot de passe correct")
        except VerifyMismatchError:
            report.check(f"Hash {label} vérifiable", False)

    # --- 4. READ -------------------------------------------------------------
    report.title("4. LECTURE / RECHERCHE / FILTRES")
    all_rows = conn.execute("SELECT * FROM equipment ORDER BY id").fetchall()
    report.check("SELECT * retourne tous les équipements", len(all_rows) == 5)
    dell = conn.execute(
        "SELECT name FROM equipment WHERE name LIKE '%Dell%'"
    ).fetchall()
    report.check("Recherche par nom '%Dell%'", len(dell) == 2,
                 ", ".join(r[0] for r in dell))
    computers = conn.execute(
        "SELECT name FROM equipment WHERE category = 'Computer'"
    ).fetchall()
    report.check("Filtre catégorie 'Computer'", len(computers) == 2)
    maintenance = conn.execute(
        "SELECT name FROM equipment WHERE status = 'Under Maintenance'"
    ).fetchall()
    report.check("Filtre statut 'Under Maintenance'", len(maintenance) == 1,
                 maintenance[0][0] if maintenance else "")
    detail = conn.execute(
        "SELECT name, serial_number FROM equipment WHERE id = 1"
    ).fetchone()
    report.check("Détail par id", detail is not None and detail[1] == "PC001")

    # --- 5. CREATE -----------------------------------------------------------
    report.title("5. CRÉATION (CREATE)")
    conn.execute(
        "INSERT INTO equipment (name, category, serial_number, status, location) "
        "VALUES ('Dell Precision','Computer','PC003','Available','Lab C')"
    )
    conn.commit()
    nb_after_create = scalar(conn, "SELECT COUNT(*) FROM equipment")
    report.check("Nouvel équipement créé", nb_after_create == 6,
                 f"count={nb_after_create}")

    # --- 6. UPDATE + statuts -------------------------------------------------
    report.title("6. MISE À JOUR ET GESTION DES STATUTS")
    conn.execute(
        "UPDATE equipment SET name='Dell OptiPlex 7010', location='Lab C' "
        "WHERE serial_number='PC001'"
    )
    updated = conn.execute(
        "SELECT name, location FROM equipment WHERE serial_number='PC001'"
    ).fetchone()
    report.check("Informations mises à jour",
                 updated[0] == "Dell OptiPlex 7010" and updated[1] == "Lab C",
                 f"{updated[0]} / {updated[1]}")

    conn.execute(
        "UPDATE equipment SET status='Under Maintenance' WHERE serial_number='PC001'"
    )
    conn.execute(
        "UPDATE equipment SET status='In Use' WHERE serial_number='PC003'"
    )
    conn.commit()
    st_pc001 = scalar(conn, "SELECT status FROM equipment WHERE serial_number='PC001'")
    st_pc003 = scalar(conn, "SELECT status FROM equipment WHERE serial_number='PC003'")
    report.check("Changement de statut Available -> Under Maintenance",
                 st_pc001 == "Under Maintenance", str(st_pc001))
    report.check("Changement de statut Available -> In Use",
                 st_pc003 == "In Use", str(st_pc003))

    stats = conn.execute("SELECT * FROM v_inventory_stats").fetchone()
    report.check("Statistiques dashboard cohérentes",
                 (stats["total_equipment"], stats["available"], stats["in_use"],
                  stats["under_maintenance"], stats["out_of_service"])
                 == (6, 1, 2, 2, 1),
                 f"total={stats['total_equipment']}, dispo={stats['available']}, "
                 f"utilisé={stats['in_use']}, maintenance={stats['under_maintenance']}, "
                 f"hors service={stats['out_of_service']}")

    # --- 7. Rôles ------------------------------------------------------------
    report.title("7. COMPTES ET RÔLES")
    conn.execute("UPDATE users SET is_active=0 WHERE username=?", (EMP_USERNAME,))
    conn.commit()
    inactive = scalar(conn, "SELECT is_active FROM users WHERE username=?",
                      (EMP_USERNAME,))
    report.check("Désactivation d'un compte sans suppression", inactive == 0,
                 f"is_active={inactive}")
    conn.execute("UPDATE users SET is_active=1 WHERE username=?", (EMP_USERNAME,))
    conn.commit()
    report.check("Réactivation du compte",
                 scalar(conn, "SELECT is_active FROM users WHERE username=?",
                        (EMP_USERNAME,)) == 1)

    # --- 8. DELETE -----------------------------------------------------------
    report.title("8. SUPPRESSION (DELETE)")
    conn.execute("DELETE FROM equipment WHERE serial_number='PC003'")
    conn.commit()
    nb_after_delete = scalar(conn, "SELECT COUNT(*) FROM equipment")
    report.check("Équipement supprimé", nb_after_delete == 5,
                 f"count={nb_after_delete}")
    report.check("Équipement supprimé absent de la table",
                 scalar(conn, "SELECT COUNT(*) FROM equipment "
                              "WHERE serial_number='PC003'") == 0)

    # --- 9. Persistance ------------------------------------------------------
    report.title("9. PERSISTANCE APRÈS 'REDÉPLOIEMENT'")
    before = {
        "nb": scalar(conn, "SELECT COUNT(*) FROM equipment"),
        "status": scalar(conn, "SELECT status FROM equipment WHERE serial_number='PC001'"),
        "name": scalar(conn, "SELECT name FROM equipment WHERE serial_number='PC001'"),
        "users": scalar(conn, "SELECT COUNT(*) FROM users"),
        "hash": scalar(conn, "SELECT password_hash FROM users WHERE username=?",
                       (ADMIN_USERNAME,)),
    }
    report.info(f"Avant fermeture : {before['nb']} équipements, "
                f"PC001 = {before['name']} / {before['status']}, "
                f"{before['users']} comptes")
    conn.close()

    conn2 = connect()
    after = {
        "nb": scalar(conn2, "SELECT COUNT(*) FROM equipment"),
        "status": scalar(conn2, "SELECT status FROM equipment WHERE serial_number='PC001'"),
        "name": scalar(conn2, "SELECT name FROM equipment WHERE serial_number='PC001'"),
        "users": scalar(conn2, "SELECT COUNT(*) FROM users"),
        "hash": scalar(conn2, "SELECT password_hash FROM users WHERE username=?",
                       (ADMIN_USERNAME,)),
    }
    report.info(f"Après reconnexion : {after['nb']} équipements, "
                f"PC001 = {after['name']} / {after['status']}, "
                f"{after['users']} comptes")
    report.check("Nombre d'équipements conservé", before["nb"] == after["nb"])
    report.check("Statut modifié conservé", before["status"] == after["status"],
                 str(after["status"]))
    report.check("Nom modifié conservé", before["name"] == after["name"])
    report.check("Comptes utilisateurs conservés", before["users"] == after["users"])
    report.check("Hash du mot de passe conservé", before["hash"] == after["hash"])
    report.info("Conclusion : les données survivent au redémarrage de "
                "l'application, car elles sont stockées dans la base.")
    original_status = after["status"]
    conn2.close()

    # --- 10. Droits par rôle ------------------------------------------------
    report.title("10. DROITS PAR RÔLE (employee vs admin)")
    report.info("Matrice : employee = consultation + statut seulement | admin = tout")
    report.info("Enforcement local via SQLite authorizer (équivalent des rôles "
                "PostgreSQL lab_employee / lab_admin)")

    emp_conn = connect()
    emp_conn.set_authorizer(_role_authorizer("employee"))

    visible = emp_conn.execute("SELECT id, name, status FROM equipment").fetchall()
    report.check("Employé peut consulter les équipements", len(visible) == 5,
                 f"{len(visible)} lignes visibles")

    emp_conn.execute("UPDATE equipment SET status='In Use' WHERE id=1")
    report.check("Employé peut changer le statut",
                 scalar(emp_conn, "SELECT status FROM equipment WHERE id=1") == "In Use")
    emp_conn.execute(
        "UPDATE equipment SET status=? WHERE id=1", (original_status,)
    )

    _expect_denied(emp_conn,
                   "UPDATE equipment SET name='Hack' WHERE id=1",
                   report, "Employé ne peut PAS modifier un autre champ que status")
    _expect_denied(emp_conn,
                   "INSERT INTO equipment (name, category, serial_number) "
                   "VALUES ('Hack','Test','HACK001')",
                   report, "Employé ne peut PAS créer d'équipement")
    _expect_denied(emp_conn,
                   "DELETE FROM equipment WHERE id=1",
                   report, "Employé ne peut PAS supprimer d'équipement")
    _expect_denied(emp_conn,
                   "SELECT * FROM users",
                   report, "Employé ne peut PAS consulter les comptes")
    _expect_denied(emp_conn,
                   "SELECT * FROM v_inventory_stats",
                   report, "Employé ne peut PAS consulter les statistiques")
    _expect_denied(emp_conn,
                   "UPDATE users SET is_active=0 WHERE username='employee'",
                   report, "Employé ne peut PAS gérer les comptes")
    emp_conn.commit()
    emp_conn.close()

    admin_conn = connect()
    admin_conn.execute("SELECT * FROM equipment").fetchall()
    admin_conn.execute("SELECT * FROM users").fetchall()
    admin_conn.execute("SELECT * FROM v_inventory_stats").fetchall()
    report.check("Admin peut consulter équipements, comptes et statistiques", True)

    admin_conn.execute(
        "INSERT INTO equipment (name, category, serial_number) "
        "VALUES ('AdminTest','Test','ADM001')"
    )
    admin_conn.execute(
        "UPDATE equipment SET name='AdminTest2' WHERE serial_number='ADM001'"
    )
    admin_conn.execute("DELETE FROM equipment WHERE serial_number='ADM001'")
    admin_conn.execute("UPDATE users SET is_active=0 WHERE username='employee'")
    report.check("Admin peut créer, modifier, supprimer et gérer les comptes", True)
    admin_conn.rollback()
    admin_conn.close()

    report.save()
    print(f"\nRapport écrit dans : {RESULTS_PATH}")
    print(f"Base locale       : {DB_PATH}")
    print(f"Résultat          : {report.passed} PASS / {report.failed} FAIL\n")
    return 0 if report.failed == 0 else 1


def _role_authorizer(role: str):
    """Applique la matrice de droits au niveau base (équivalent des rôles SQL)."""
    def authorize(action, arg1, arg2, dbname, trigger):
        if role == "admin":
            return sqlite3.SQLITE_OK
        table = (arg1 or "").lower()
        column = (arg2 or "").lower()

        if action in (sqlite3.SQLITE_SELECT, sqlite3.SQLITE_FUNCTION,
                      sqlite3.SQLITE_PRAGMA, sqlite3.SQLITE_TRANSACTION):
            return sqlite3.SQLITE_OK
        if action == sqlite3.SQLITE_READ:
            return sqlite3.SQLITE_DENY if table in ("users", "v_inventory_stats") else sqlite3.SQLITE_OK
        if action == sqlite3.SQLITE_UPDATE:
            if table == "equipment" and column == "status":
                return sqlite3.SQLITE_OK
            return sqlite3.SQLITE_DENY
        if action in (sqlite3.SQLITE_INSERT, sqlite3.SQLITE_DELETE):
            return sqlite3.SQLITE_DENY
        return sqlite3.SQLITE_OK
    return authorize


def _expect_denied(conn: sqlite3.Connection, sql: str,
                   report: Report, label: str) -> None:
    """Vérifie qu'une action refusée par la base lève bien une erreur."""
    try:
        conn.execute(sql)
        conn.rollback()
        report.check(label, False, "action autorisée (refus attendu)")
    except sqlite3.DatabaseError:
        conn.rollback()
        report.check(label, True, "refusé par la base")


def _has_unique(conn: sqlite3.Connection, table: str, column: str) -> bool:
    """Vérifie qu'une contrainte UNIQUE existe sur (table, column)."""
    for idx in conn.execute(f"PRAGMA index_list({table})"):
        if idx["unique"]:
            cols = [c["name"] for c in conn.execute(f"PRAGMA index_info({idx['name']})")]
            if cols == [column]:
                return True
    return False


if __name__ == "__main__":
    sys.exit(run())
