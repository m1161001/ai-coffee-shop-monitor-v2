# AI Coffee Monitor V2.0
### AIoT Coffee Machine Monitoring & AI Agent Observability

本專案以智慧咖啡機為應用情境，整合設備監控、生成式 AI 與 Agent 可觀測性，實作一套 AI Coffee Monitor。

系統透過 FastAPI 模擬咖啡機設備數據，Prometheus 負責收集監控指標，Grafana 提供視覺化儀表板，並使用本機 Ollama 搭配 Qwen 3.5 4B 進行異常分析，最後透過 Langfuse Cloud 追蹤 AI Agent 的執行過程。

## 1. 專案目標

- 監控咖啡機水溫、庫存及設備連線狀態。
- 透過 Prometheus 收集設備監控指標。
- 使用 Grafana 呈現設備狀態。
- 透過本機 LLM 分析設備異常。
- 使用 Langfuse 追蹤 AI Agent、工具呼叫及模型輸出。
- 建立可持續擴充的 AIoT 監控架構。

## 2. 系統架構

```text
             Coffee Machine Simulator
                       |
                    FastAPI
                       |
                 /status /metrics
                       |
                   Prometheus
                       |
                    Grafana
                 (Visualization)


              AI Agent Workflow
                       |
                 Prometheus API
                       |
                 Temperature Data
                       |
                 Anomaly Detection
                       |
                 Ollama Qwen 3.5
                       |
                 AI Fault Analysis
                       |
                  Langfuse Cloud
                (Agent Observability)
```

## 3. 使用技術

| 技術 | 用途 |
|---|---|
| Python 3.11 | 主要開發語言 |
| FastAPI | 設備模擬及 API |
| Prometheus | 監控指標收集 |
| Grafana | 數據視覺化 |
| Docker Compose | 監控服務部署 |
| Ollama | 本機 LLM 執行環境 |
| Qwen 3.5 4B | AI 異常分析 |
| Langfuse | AI Agent 追蹤與可觀測性 |

## 4. 專案目錄

```text
coffee-ai-monitor/
│
├── main.py
│
├── langfuse_demo.py
│
├── docker-compose.yml
│
├── prometheus/
│   └── prometheus.yml
│
├── .gitignore
│
└── README.md
```

## 5. 系統監控指標

目前模擬的咖啡機設備編號為 A01。

| 指標 | 說明 |
|---|---|
| coffee_water_temperature | 咖啡機水溫 |
| coffee_stock_percent | 咖啡庫存比例 |
| coffee_machine_online | 設備連線狀態 |

模擬設備初始狀態：

- 水溫：85°C
- 庫存：70%
- 設備狀態：Online

當水溫超過正常範圍時，AI Agent 會啟動異常分析流程。

## 6. API 端點

| API | 功能 |
|---|---|
| GET / | 系統首頁 |
| GET /status | 查詢設備狀態 |
| GET /simulate | 模擬設備運作 |
| GET /simulate/fault | 模擬設備異常 |
| GET /reset | 重設設備狀態 |
| GET /metrics | 提供 Prometheus 監控指標 |

## 7. 環境需求

- Windows 10 / 11
- Python 3.11
- Docker Desktop
- Ollama
- Git
- Langfuse Cloud 帳號

## 8. 安裝與執行

### Step 1：安裝 Python 套件

```powershell
pip install fastapi uvicorn prometheus-client requests langfuse
```

### Step 2：啟動 Ollama 模型

```powershell
ollama pull qwen3.5:4b
ollama run qwen3.5:4b
```

確認 Ollama API 可正常使用：

```text
http://localhost:11434
```

### Step 3：啟動 FastAPI

在專案根目錄執行：

```powershell
python -m uvicorn main:app --host 0.0.0.0 --port 8000 --reload
```

設備 API：

```text
http://localhost:8000/status
```

Prometheus Metrics：

```text
http://localhost:8000/metrics
```

### Step 4：啟動 Prometheus 與 Grafana

```powershell
docker compose up -d
```

服務網址：

| 服務 | URL |
|---|---|
| Prometheus | http://localhost:9090 |
| Grafana | http://localhost:3000 |

Grafana Prometheus Data Source：

```text
http://prometheus:9090
```

### Step 5：設定 Langfuse

請在 PowerShell 設定 Langfuse 環境變數：

```powershell
$env:LANGFUSE_PUBLIC_KEY="你的 Public Key"
$env:LANGFUSE_SECRET_KEY="你的 Secret Key"
$env:LANGFUSE_BASE_URL="你的 Langfuse Cloud API 網址"
```

請依 Langfuse 專案所在區域設定 Base URL。

注意：請勿將真實 API Key 寫入程式碼或提交至 GitHub。

### Step 6：執行 AI Agent

```powershell
python langfuse_demo.py
```

系統將執行以下流程：

1. 讀取 Prometheus 設備監控數據。
2. 判斷咖啡機是否發生異常。
3. 異常時呼叫 Ollama Qwen 3.5 4B。
4. 產生繁體中文異常分析與處理建議。
5. 將 Agent 執行紀錄傳送至 Langfuse Cloud。

## 9. AI Agent 異常分析範例

測試設備異常：

```powershell
Invoke-RestMethod http://localhost:8000/simulate/fault
```

模擬異常數據：

```json
{
  "machine_id": "A01",
  "temperature": 105,
  "stock": 5,
  "online": true
}
```

AI 分析結果範例：

```text
設備：A01
水溫：105.0
狀態：WARNING

AI 分析：
異常原因：
1. 加熱元件損壞
2. 冷卻系統失效
3. 溫度感測器誤報

風險等級：中

處理建議：
1. 檢查加熱組件
2. 測試感測器校準
3. 檢查冷卻水路
```

以上為模擬測試案例，AI 提供的是可能原因，不能取代實際設備檢測。

## 10. Langfuse Agent Observability

本專案使用 Langfuse 追蹤 AI Agent 執行過程。

預期 Trace 結構：

```text
coffee-machine-agent
    |
    ├── prometheus-query
    |
    └── ollama-qwen-analysis
```

可觀察的資訊包括：

- Agent 執行紀錄
- Prometheus 工具呼叫
- LLM 模型名稱
- Prompt 與模型輸出
- 執行時間與 Token 使用資訊（依 SDK 與模型回報資料而定）

Langfuse Cloud：

https://cloud.langfuse.com

## 11. V2.0 開發重點

相較於第一版 Prometheus + Grafana 監控架構，V2.0 新增：

- 本機 LLM 推論能力。
- Qwen 設備異常分析。
- AI Agent 執行流程。
- Langfuse AI Observability。
- AI 分析結果追蹤。

## 12. 後續擴充方向

- 串接 Raspberry Pi 與實際咖啡機感測器。
- 整合 MQTT 設備資料。
- 增加設備異常通知。
- 建立歷史異常分析。
- 擴充多台咖啡機監控。
- 評估 AI Agent 效能及成本。

## License

此專案目前為私人 GitHub Repository，尚未指定開源授權。

---

**Project:** AI Coffee Monitor V2.0  
**Focus:** AIoT Monitoring / Local LLM / AI Agent Observability  
**Repository:** Private
