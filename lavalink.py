import asyncio
import time
import aiohttp

NODES = [
    {
        "name": "Node 1",
        "host": "example.com",
        "port": 443,
        "password": "your_password",
        "secure": True,
    },
]


def ensure_unique_names(nodes: list[dict]) -> list[dict]:
    seen = {}
    unique_nodes = []
    for node in nodes:
        base_name = node["name"]
        if base_name not in seen:
            seen[base_name] = 0
            new_name = base_name
        else:
            seen[base_name] += 1
            new_name = f"{base_name}-{seen[base_name]}"
        unique_nodes.append({**node, "name": new_name})
    return unique_nodes


async def check_single_node(session: aiohttp.ClientSession, node: dict):
    protocol = "https" if node["secure"] else "http"
    url = f"{protocol}://{node['host']}:{node['port']}/version"
    headers = {"Authorization": node["password"]}

    start_time = time.perf_counter()
    try:
        async with session.get(url, headers=headers, timeout=8) as resp:
            latency = round((time.perf_counter() - start_time) * 1000)
            text = (await resp.text()).strip()
            snippet = text[:80].replace("\n", " ")

            if resp.status == 200:
                return {
                    "success": True,
                    "latency": latency,
                    "msg": f"🟢 [線上] {node['name']:<30} | 延遲: {latency:>4}ms | 版本: {snippet}"
                }
            elif resp.status == 401:
                return {
                    "success": False,
                    "latency": 9999,
                    "msg": f"🟡 [密碼錯誤] {node['name']:<26} | HTTP 401 | {snippet}"
                }
            elif resp.status == 403:
                return {
                    "success": False,
                    "latency": 9999,
                    "msg": f"🟠 [403 拒絕] {node['name']:<26} | HTTP 403 | {snippet}"
                }
            else:
                return {
                    "success": False,
                    "latency": 9999,
                    "msg": f"🟡 [異常] {node['name']:<30} | HTTP {resp.status} | {snippet}"
                }

    except asyncio.TimeoutError:
        return {
            "success": False,
            "latency": 9999,
            "msg": f"🔴 [逾時] {node['name']:<30} | 連線超過 8 秒無回應 ({url})"
        }
    except aiohttp.ClientConnectorError as e:
        reason = e.os_error or e.strerror or str(e)
        return {
            "success": False,
            "latency": 9999,
            "msg": f"🔴 [連線失敗] {node['name']:<26} | {type(e).__name__}: {reason} ({url})"
        }
    except Exception as e:
        return {
            "success": False,
            "latency": 9999,
            "msg": f"❌ [錯誤] {node['name']:<30} | {type(e).__name__}: {e} ({url})"
        }


async def main():
    nodes_to_check = ensure_unique_names(NODES)
    print("開始並發檢測節點...\n" + "=" * 95)
    async with aiohttp.ClientSession() as session:
        tasks = [check_single_node(session, node) for node in nodes_to_check]
        results = await asyncio.gather(*tasks)

    results.sort(key=lambda x: x["latency"])

    for res in results:
        print(res["msg"])
    print("=" * 95)


if __name__ == "__main__":
    asyncio.run(main())

