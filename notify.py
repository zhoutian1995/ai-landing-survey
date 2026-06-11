#!/usr/bin/env python3
"""
FDE Survey Notifier — 检查新问卷提交并输出通知
由 Hermes cron 每分钟调用，有新提交时输出内容推送到飞书
"""
import json, os, glob, urllib.request

PENDING_DIR = "/home/admin/survey-pending"
SENT_DIR = "/home/admin/survey-notify-sent"
API = "http://127.0.0.1:8765"

os.makedirs(SENT_DIR, exist_ok=True)

# 获取 pending 列表
try:
    resp = urllib.request.urlopen(f"{API}/api/pending", timeout=5)
    data = json.loads(resp.read())
except Exception:
    exit(0)

pending = data.get("pending", [])
if not pending:
    exit(0)

questions = {
    "q1": "工作状态", "q2": "行业/主要业务", "q3": "产品/项目",
    "q4": "最占时间的事", "q5": "最想解决的问题", "q6": "AI工具使用情况",
    "q7": "AI主要用途", "q8": "AI最大卡点", "q9": "业务数据位置",
    "q10": "流程文档化", "q11": "付费意愿", "q12": "微信号",
}

output_lines = []

for item in pending:
    fid = item["id"]
    sent_flag = os.path.join(SENT_DIR, fid)
    if os.path.exists(sent_flag):
        continue

    # 获取详情
    try:
        resp2 = urllib.request.urlopen(f"{API}/api/pending/{fid}", timeout=5)
        detail = json.loads(resp2.read())
        content = detail.get("content", "")
    except Exception:
        continue

    if not content:
        continue

    # 解析 JSON 拿原始数据做摘要
    json_path = os.path.join(PENDING_DIR, f"{fid}.json")
    try:
        with open(json_path, encoding="utf-8") as f:
            raw = json.load(f)
    except Exception:
        raw = {}

    q1 = raw.get("q1", "")
    q2 = raw.get("q2", "")
    q3 = raw.get("q3", "")
    q12 = raw.get("q12", "未留")
    time_str = item.get("time", "")[:19].replace("T", " ")

    output_lines.append(f"📋 新问卷提交 ({time_str})")
    output_lines.append(f"工作：{q1} | 行业：{q2}")
    output_lines.append(f"项目：{q3}")
    output_lines.append(f"微信：{q12}")
    output_lines.append("")
    output_lines.append(content)
    output_lines.append("")
    output_lines.append(f"确认保存回复：确认 {fid}")
    output_lines.append(f"直接丢弃回复：拒绝 {fid}")
    output_lines.append("---")

    # 标记已通知
    open(sent_flag, "w").close()

if output_lines:
    print("\n".join(output_lines))
