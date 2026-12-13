NEW = {"name": "Epson Projector", "category": "Projector", "serial_number": "PROJ001",
       "location": "Lab B", "purchase_date": "2022-11-05"}


def test_list_is_plain_array_with_total_header(employee):
    r = employee.get("/api/equipment")
    assert isinstance(r.json(), list) and len(r.json()) == 2   # frontend expects an array
    assert r.headers["X-Total-Count"] == "2"


def test_list_filters(employee):
    assert len(employee.get("/api/equipment?q=dell").json()) == 1
    assert len(employee.get("/api/equipment?category=Monitor").json()) == 1
    assert len(employee.get("/api/equipment?status=In Use").json()) == 1
    assert len(employee.get("/api/equipment?limit=1").json()) == 1


def test_admin_crud_cycle(admin):
    r = admin.post("/api/equipment", json=NEW)
    assert r.status_code == 201
    eid = r.json()["id"]
    assert r.json()["status"] == "Available"           # default status

    upd = {**NEW, "name": "Epson EB-X", "status": "Under Maintenance"}
    r = admin.put(f"/api/equipment/{eid}", json=upd)
    assert r.status_code == 200 and r.json()["name"] == "Epson EB-X"

    assert admin.get(f"/api/equipment/{eid}").json()["status"] == "Under Maintenance"
    assert admin.delete(f"/api/equipment/{eid}").status_code == 204
    assert admin.get(f"/api/equipment/{eid}").status_code == 404


def test_duplicate_serial_number(admin):
    assert admin.post("/api/equipment", json={**NEW, "serial_number": "PC001"}).status_code == 409


def test_validation(admin):
    assert admin.post("/api/equipment", json={**NEW, "name": "   "}).status_code == 422
    assert admin.post("/api/equipment", json={**NEW, "status": "Broken"}).status_code == 422
    assert admin.post("/api/equipment", json={"name": "x"}).status_code == 422


def test_not_found(admin):
    assert admin.get("/api/equipment/9999").status_code == 404
    assert admin.patch("/api/equipment/9999/status", json={"status": "Available"}).status_code == 404


def test_employee_can_change_status(employee):
    r = employee.patch("/api/equipment/1/status", json={"status": "Under Maintenance"})
    assert r.status_code == 200 and r.json()["status"] == "Under Maintenance"
    assert employee.patch("/api/equipment/1/status", json={"status": "Nope"}).status_code == 422


def test_employee_cannot_create_update_delete(employee):
    assert employee.post("/api/equipment", json=NEW).status_code == 403
    assert employee.put("/api/equipment/1", json=NEW).status_code == 403
    assert employee.delete("/api/equipment/1").status_code == 403


def test_stats_uses_frontend_field_names(employee):
    s = employee.get("/api/equipment/stats").json()
    assert s["total"] == 2 and s["available"] == 1 and s["in_use"] == 1
    assert s["maintenance"] == 0 and s["out_of_service"] == 0
    assert s["total_equipment"] == 2 and s["under_maintenance"] == 0   # long names kept


def test_stats_by_category_and_location(admin):
    s = admin.get("/api/equipment/stats").json()
    assert s["by_category"] == {"Computer": 1, "Monitor": 1}
    assert s["by_location"] == {"Unknown": 2}

    assert admin.post("/api/equipment", json=NEW).status_code == 201
    assert admin.post("/api/equipment", json={
        "name": "Canon Scanner", "category": "Scanner", "serial_number": "SC001", "location": ""
    }).status_code == 201

    s2 = admin.get("/api/equipment/stats").json()
    assert s2["by_category"] == {"Computer": 1, "Monitor": 1, "Projector": 1, "Scanner": 1}
    assert s2["by_location"] == {"Unknown": 3, "Lab B": 1}


def test_put_status_only_employee_allowed(employee):
    """Frontend quick-status button: PUT {"status": ...}."""
    r = employee.put("/api/equipment/1", json={"status": "Out of Service"})
    assert r.status_code == 200 and r.json()["status"] == "Out of Service"
    assert r.json()["name"] == "Dell OptiPlex"          # other fields untouched


def test_put_other_fields_employee_forbidden(employee):
    assert employee.put("/api/equipment/1", json={"name": "Hacked"}).status_code == 403
    assert employee.put("/api/equipment/1", json={"status": "In Use", "location": "X"}).status_code == 403


def test_put_partial_admin(admin):
    r = admin.put("/api/equipment/1", json={"location": "Lab Z"})
    assert r.status_code == 200 and r.json()["location"] == "Lab Z" and r.json()["name"] == "Dell OptiPlex"
    assert admin.put("/api/equipment/1", json={"name": None}).status_code == 422
    assert admin.put("/api/equipment/1", json={"status": "Nope"}).status_code == 422
