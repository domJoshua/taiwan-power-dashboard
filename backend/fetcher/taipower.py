import httpx
from tenacity import retry, stop_after_attempt, wait_fixed

LOADPARA_URL = "https://www.taipower.com.tw/d006/loadGraph/loadGraph/data/loadpara.json"
GENARY_URL = "https://www.taipower.com.tw/d006/loadGraph/loadGraph/data/genary.json"

HEADERS = {
    "User-Agent": "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36"
}


@retry(stop=stop_after_attempt(3), wait=wait_fixed(5))
def fetch_loadpara() -> dict:
    """打台電系統總覽 API，回傳原始 JSON"""
    response = httpx.get(LOADPARA_URL, headers=HEADERS, timeout=10)
    response.raise_for_status()
    return response.json()


@retry(stop=stop_after_attempt(3), wait=wait_fixed(5))
def fetch_genary() -> dict:
    response = httpx.get(GENARY_URL, headers=HEADERS, timeout=10)
    response.raise_for_status()
    import json

    return json.loads(response.content.decode("utf-8"))
