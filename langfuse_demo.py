
import requests
from langfuse import get_client

langfuse = get_client()


# 1. 從 Prometheus 取得咖啡機水溫
def get_temperature():

    with langfuse.start_as_current_observation(
        as_type="tool",
        name="prometheus-query",
        input={"metric": "coffee_water_temperature"}
    ) as span:

        response = requests.get(
            "http://localhost:9090/api/v1/query",
            params={"query": "coffee_water_temperature"},
            timeout=10
        )

        response.raise_for_status()

        data = response.json()
        results = data["data"]["result"]

        if not results:
            raise RuntimeError("Prometheus 沒有溫度資料")

        temperature = float(results[0]["value"][1])

        span.update(output={"temperature": temperature})

        return temperature


# 2. 使用本機 Ollama Qwen 分析異常
def ask_qwen(temperature):

    prompt = f"""
你是智慧咖啡機設備監控 AI。

設備：A01
目前水溫：{temperature}°C
正常水溫：82～90°C

請用繁體中文回答，控制在150字以內。

異常原因：
列出最可能的3項原因。

風險等級：
低、中或高。

處理建議：
列出最多3項措施。

不要寫開場白，不要冗長解釋。
"""

    with langfuse.start_as_current_observation(
        as_type="generation",
        name="ollama-qwen-analysis",
        model="qwen3.5:4b",
        input={"prompt": prompt}
    ) as generation:

        response = requests.post(
            "http://localhost:11434/api/chat",
            json={
                "model": "qwen3.5:4b",
                "messages": [
                    {"role": "user", "content": prompt}
                ],
                "stream": False,
                "think": False,
                "options": {
                    "num_predict": 256,
                    "temperature": 0.3
                }
            },
            timeout=300
        )

        response.raise_for_status()

        result = response.json()

        answer = result.get("message", {}).get("content", "").strip()

        # 如果沒有回答，顯示診斷資訊
        if not answer:
            print("Qwen 回傳內容為空：")
            print(result)
            raise ValueError("Qwen 沒有產生文字回答")

        generation.update(output={"answer": answer})

        return answer


# 3. AI Agent 主流程
def run_agent():

    with langfuse.start_as_current_observation(
        as_type="agent",
        name="coffee-machine-agent",
        input={
            "machine_id": "A01",
            "task": "檢查咖啡機水溫"
        }
    ) as agent:

        temperature = get_temperature()

        if temperature > 90:
            analysis = ask_qwen(temperature)
            status = "WARNING"
        else:
            analysis = "咖啡機水溫正常。"
            status = "NORMAL"

        result = {
            "machine_id": "A01",
            "temperature": temperature,
            "status": status,
            "analysis": analysis
        }

        agent.update(output=result)

        print("\n===== AI Coffee Monitor =====")
        print("設備：A01")
        print("水溫：", temperature)
        print("狀態：", status)
        print("AI 分析：", analysis)


if __name__ == "__main__":

    try:
        langfuse.auth_check()
        print("Langfuse Cloud authentication successful")

        run_agent()

    except Exception as e:
        print("執行錯誤：", e)

    finally:
        langfuse.flush()
