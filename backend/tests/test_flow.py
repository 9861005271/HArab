def auth_headers(token: str) -> dict:
    return {"Authorization": f"Bearer {token}"}


def test_full_structure_flow(client, specialist_token, admin_token):
    # admin creates an entity
    entity_resp = client.post(
        "/entities",
        json={"name": "وزارة التجربة", "code": "MOT"},
        headers=auth_headers(admin_token),
    )
    assert entity_resp.status_code == 200
    entity_id = entity_resp.json()["id"]

    # specialist creates a structure version
    version_resp = client.post(
        "/structure-versions",
        json={"entity_id": entity_id, "version_label": "النسخة الأولى"},
        headers=auth_headers(specialist_token),
    )
    assert version_resp.status_code == 200
    version_id = version_resp.json()["id"]
    assert version_resp.json()["status"] == "draft"

    # add a top-level department (إدارة)
    dept_resp = client.post(
        "/org-units",
        json={
            "entity_id": entity_id,
            "version_id": version_id,
            "name": "إدارة الموارد البشرية",
            "unit_type": "إدارة",
            "job_count": 10,
        },
        headers=auth_headers(specialist_token),
    )
    assert dept_resp.status_code == 200
    dept_id = dept_resp.json()["id"]

    # add a directorate (مديرية) under the department
    dir_resp = client.post(
        "/org-units",
        json={
            "entity_id": entity_id,
            "version_id": version_id,
            "parent_id": dept_id,
            "name": "مديرية التوظيف",
            "unit_type": "مديرية",
            "job_count": 4,
        },
        headers=auth_headers(specialist_token),
    )
    assert dir_resp.status_code == 200
    dir_id = dir_resp.json()["id"]

    # add a second directorate to be merged
    dir2_resp = client.post(
        "/org-units",
        json={
            "entity_id": entity_id,
            "version_id": version_id,
            "parent_id": dept_id,
            "name": "مديرية التدريب",
            "unit_type": "مديرية",
            "job_count": 3,
        },
        headers=auth_headers(specialist_token),
    )
    assert dir2_resp.status_code == 200
    dir2_id = dir2_resp.json()["id"]

    # log a merge action on the first directorate referencing the second
    action_resp = client.post(
        "/unit-actions",
        json={
            "org_unit_id": dir_id,
            "version_id": version_id,
            "action_type": "merge",
            "related_unit_ids": [dir2_id],
            "justification": "دمج المديريتين لتقليل التكرار الوظيفي",
        },
        headers=auth_headers(specialist_token),
    )
    assert action_resp.status_code == 200
    assert action_resp.json()["action_type"] == "merge"
    assert action_resp.json()["related_unit_ids"] == [dir2_id]

    # fetch the full tree for the version
    tree_resp = client.get(
        f"/org-units/tree?version_id={version_id}",
        headers=auth_headers(specialist_token),
    )
    assert tree_resp.status_code == 200
    tree = tree_resp.json()
    assert len(tree) == 1
    root = tree[0]
    assert root["name"] == "إدارة الموارد البشرية"
    assert len(root["children"]) == 2
    child_names = {c["name"] for c in root["children"]}
    assert child_names == {"مديرية التوظيف", "مديرية التدريب"}

    # list actions for the version
    actions_resp = client.get(
        f"/unit-actions?version_id={version_id}",
        headers=auth_headers(specialist_token),
    )
    assert actions_resp.status_code == 200
    assert len(actions_resp.json()) == 1

    # submit the version
    submit_resp = client.patch(
        f"/structure-versions/{version_id}/submit",
        headers=auth_headers(specialist_token),
    )
    assert submit_resp.status_code == 200
    assert submit_resp.json()["status"] == "submitted"


def test_non_admin_cannot_create_entity(client, specialist_token):
    resp = client.post(
        "/entities",
        json={"name": "جهة غير مصرح", "code": "NOPE"},
        headers=auth_headers(specialist_token),
    )
    assert resp.status_code == 403


def test_cannot_delete_unit_with_children(client, admin_token):
    entity_resp = client.post(
        "/entities",
        json={"name": "وزارة أخرى", "code": "MOT2"},
        headers=auth_headers(admin_token),
    )
    entity_id = entity_resp.json()["id"]

    version_resp = client.post(
        "/structure-versions",
        json={"entity_id": entity_id, "version_label": "نسخة"},
        headers=auth_headers(admin_token),
    )
    version_id = version_resp.json()["id"]

    parent_resp = client.post(
        "/org-units",
        json={
            "entity_id": entity_id,
            "version_id": version_id,
            "name": "إدارة كبرى",
            "unit_type": "إدارة",
        },
        headers=auth_headers(admin_token),
    )
    parent_id = parent_resp.json()["id"]

    client.post(
        "/org-units",
        json={
            "entity_id": entity_id,
            "version_id": version_id,
            "parent_id": parent_id,
            "name": "قسم فرعي",
            "unit_type": "قسم",
        },
        headers=auth_headers(admin_token),
    )

    delete_resp = client.delete(f"/org-units/{parent_id}", headers=auth_headers(admin_token))
    assert delete_resp.status_code == 400
