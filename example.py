"""泽西童学 API 示例。默认预览，指定 --submit 才会创建计费任务。"""

import argparse
import http.client
import json
import os
import re
import time

HOST = "zexitongxue.com"


def request(path, key, body=None):
    # 固定本站域名，不跟随重定向，不自动重试创建请求。
    headers = {"Authorization": f"Bearer {key}"}
    if body is not None:
        headers["Content-Type"] = "application/json"

    conn = http.client.HTTPSConnection(HOST, timeout=30)
    try:
        conn.request("POST" if body is not None else "GET", path, body, headers)
        response = conn.getresponse()
        if not 200 <= response.status < 300:
            raise SystemExit(f"HTTP {response.status}。请先核对任务记录，避免重复提交。")
        result = json.load(response)
    except (OSError, http.client.HTTPException, ValueError):
        raise SystemExit("未能读取响应。请先核对任务记录，避免重复提交。") from None
    finally:
        conn.close()
    if not isinstance(result, dict):
        raise SystemExit("响应格式异常，请先核对任务记录。")
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("kind", choices=["mj", "video"])
    parser.add_argument("--prompt", help="自定义提示词")
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--submit", action="store_true", help="创建一次付费任务并查询")
    mode.add_argument("--task-id", help="只查询已有任务")
    args = parser.parse_args()
    if args.task_id is not None and args.prompt is not None:
        parser.error("查询已有任务时请省略 --prompt")
    if args.prompt is not None and not args.prompt.strip():
        parser.error("提示词不能为空")

    if args.kind == "mj":
        path = "/mj/submit/imagine"
        payload = {
            "botType": "MID_JOURNEY",
            "mode": "mj_imagine",
            "prompt": args.prompt or "晨雾中的山村，一束阳光穿过树林 --ar 16:9",
            "base64Array": [],
        }
    else:
        path = "/v1/videos"
        payload = {
            "model": "seedance-select-mini",
            "prompt": args.prompt or "镜头缓慢推进，清晨的薄雾从山村屋顶散去。",
            "ratio": "16:9",
            "duration": 5,
            "resolution": "480p",
        }

    body = json.dumps(payload, ensure_ascii=False, indent=2)
    if not args.submit and args.task_id is None:
        print(f"离线预览\nPOST https://{HOST}{path}\n{body}")
        return

    key = os.environ.get("ZEXI_API_KEY", "").strip()
    if not key:
        parser.error("请设置环境变量 ZEXI_API_KEY")
    task_id = args.task_id
    if args.submit:
        created = request(path, key, body.encode("utf-8"))
        if args.kind == "mj":
            task_id = created.get("result")
        else:
            task_id = created.get("id") or created.get("task_id")

    if not re.fullmatch(r"[A-Za-z0-9_-]+", str(task_id or "")):
        raise SystemExit("未取得有效任务 ID，请先核对任务记录。")
    print(f"续查命令：python example.py {args.kind} --task-id {task_id}", flush=True)
    if args.kind == "mj":
        query = f"/mj/task/{task_id}/fetch"
        media = f"/mj/image/{task_id}"
    else:
        query = f"/v1/videos/{task_id}"
        media = f"{query}/content"

    for attempt in range(60):
        if attempt:
            time.sleep(5)
        status = str(request(query, key).get("status", "")).lower()
        if status in {"success", "completed", "succeeded"}:
            print(f"使用相同的 Bearer 密钥下载：GET https://{HOST}{media}")
            return
        if status in {"failure", "failed", "error", "canceled", "cancelled", "expired"}:
            raise SystemExit("任务已终止，请在站内查看详情。")
    raise SystemExit("任务尚未完成。稍后可使用上方续查命令。")


if __name__ == "__main__":
    main()
