import os
import httpx


async def bank(method, path, **kwargs):
    async with httpx.AsyncClient(timeout=12) as client:
        token = await client.post(
            "http://keycloak:8080/realms/E-Bank/protocol/openid-connect/token",
            data=dict(grant_type="client_credentials", client_id="bot",
                      client_secret=os.environ["BOT_SECRET"]))
        token.raise_for_status()
        headers = kwargs.pop("headers", {})
        headers["Authorization"] = "Bearer " + token.json()["access_token"]
        result = await client.request(method, "http://credit:8080/internal/" + path,
                                      headers=headers, **kwargs)
        result.raise_for_status()
        return result.json() if result.content else None