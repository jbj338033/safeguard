import httpx

from app.config import settings

DATA_GO_KR = "https://apis.data.go.kr"


def data_go_kr_client() -> httpx.AsyncClient:
    return httpx.AsyncClient(
        base_url=DATA_GO_KR,
        params={"serviceKey": settings.data_go_kr_key},
        timeout=30.0,
    )
