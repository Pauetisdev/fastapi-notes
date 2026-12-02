import requests
from datetime import datetime, timedelta

BASE_URL = "http://127.0.0.1:8000"

def test_api():

    # POST /notes
    future_deadline = (datetime.now() + timedelta(days=3)).isoformat()
    payload = {
        "title": "Revisar proyecto",
        "content": "Limpiar correos de spam antes de entregar",
        "deadline": future_deadline,
    }
    res_post = requests.post(f"{BASE_URL}/notes", json=payload)
    assert res_post.status_code == 201, f"Esperado 201, recibido {res_post.status_code}"

    # GET notes/{id}
    note_id = res_post.json()["id"]
    res_get = requests.get(f"{BASE_URL}/notes/{note_id}")
    assert res_get.status_code == 200, f"Esperado 200, recibido {res_get.status_code}"
    note_data = res_get.json()
    assert note_data["title"] == "Revisar proyecto"
    assert "****" in note_data["content"]
    assert note_data["is_done"] is False

    # PATCH /notes/{id}
    res_put = requests.patch(f"{BASE_URL}/notes/{note_id}", json={"is_done": True})
    assert res_put.status_code == 200, f"Esperado 200, recibido {res_put.status_code}"
    assert res_put.json()["is_done"] is True
    
    # GET /notes/expired
    past_deadline = (datetime.now() - timedelta(days=2)).isoformat()
    payload = {
        "title": "Tarea caducada",
        "content": "Esta tarea venció hace dos días",
        "deadline": past_deadline,
    }
    res_expired_post = requests.post(f"{BASE_URL}/notes", json=payload)
    assert res_expired_post.status_code == 201
    expired_id = res_expired_post.json()["id"]

    res_expired = requests.get(f"{BASE_URL}/notes/expired")
    assert res_expired.status_code == 200, f"Esperado 200, recibido {res_expired.status_code}"
    expired_ids = [item["id"] for item in res_expired.json()]
    assert expired_id in expired_ids

    # DELETE
    res_del = requests.delete(f"{BASE_URL}/notes/{note_id}")
    assert res_del.status_code == 204, f"Esperado 204, recibido {res_del.status_code}"
    requests.delete(f"{BASE_URL}/notes/{expired_id}")

    # Error 404
    res_not_found = requests.get(f"{BASE_URL}/notes/{note_id}")
    assert res_not_found.status_code == 404, f"Esperado 404, recibido {res_not_found.status_code}"

    # Error 422
    invalid_note = {"title": "", "content": "Sin fecha de vencimiento"}
    res_invalid = requests.post(f"{BASE_URL}/notes", json=invalid_note)
    assert res_invalid.status_code == 422, f"Esperado 422, recibido {res_invalid.status_code}"

    print("Todas las pruebas han pasado correctamente")

if __name__ == "__main__":
    test_api()