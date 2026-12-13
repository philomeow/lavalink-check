# Node Checker
以 Python asyncio 與 aiohttp 撰寫的非同步節點檢測工具，會同時向 NODES 清單中各節點的 /version 端點發送請求，並依延遲時間由低到高排序顯示結果。
安裝套件
**pip install aiohttp**
# 節點設定
在主程式檔案中編輯 NODES 列表，每一筆節點需包含以下欄位：
 * name：節點顯示名稱（若重複會自動加上 -1、-2 等編號）
 * host：主機位址或網域
 * port：連接埠（例如 443 或 2333）
 * password：驗證密碼（放入 Authorization 標頭）
 * secure：True 使用 https，False 使用 http
設定範例：
NODES = [
{
"name": "Node 1",
"host": "example.com",
"port": 443,
"password": "your_password",
"secure": True,
},
]
# 執行方式
**python lavalink.py**
# 檢測狀態說明
 * 🟢 [線上]：HTTP 200，顯示延遲（ms）與 /version 回應內容前 80 字元
 * 🟡 [密碼錯誤]：HTTP 401
 * 🟠 [403 拒絕]：HTTP 403
 * 🟡 [異常]：其他非 200 / 401 / 403 的 HTTP 狀態碼
 * 🔴 [逾時]：連線超過 8 秒無回應
 * 🔴 [連線失敗]：無法建立連線
 * ❌ [錯誤]：其他未預期的例外狀況
