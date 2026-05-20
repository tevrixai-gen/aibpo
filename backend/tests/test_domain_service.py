import pytest


@pytest.mark.asyncio
async def test_create_domain(client):
    payload = {
        "domain_name": "loan",
        "display_name": "Loan",
        "description": "Loan support"
    }

    response = await client.post("/api/v1/domains", json=payload)

    assert response.status_code == 200
    assert response.json()["success"] is True