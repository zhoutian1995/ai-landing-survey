"""
FDE Survey Backend — 轻量 FastAPI 服务
客户提交 → 暂存 pending → 飞书通知主人 → 确认后保存到知识库
"""
import json
import os
from datetime import datetime
from pathlib import Path
from fastapi import FastAPI, Request
from fastapi.responses import HTMLResponse, JSONResponse
from fastapi.middleware.cors import CORSMiddleware
import urllib.request

# 目录
PENDING_DIR = Path("/home/admin/survey-pending")
KNOWLEDGE_DIR = Path("/home/admin/survey-data")

# 飞书通知配置
FEISHU_WEBHOOK = ""  # 不用 webhook，用 Hermes cron 轮询

app = FastAPI(title="FDE Survey API")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["POST", "GET"],
    allow_headers=["*"],
)


def make_md(file_id: str, data: dict, dt: datetime) -> str:
    questions = {
        "q1": "工作状态", "q2": "行业/主要业务", "q3": "产品/项目",
        "q4": "最占时间的事", "q5": "最想先解决的问题", "q6": "AI工具使用情况",
        "q7": "AI工具主要用途", "q8": "AI工具最大卡点", "q9": "业务数据存放位置",
        "q10": "业务流程文档化程度", "q11": "付费意愿", "q12": "微信号",
    }
    lines = [
        f"# FDE 问卷 — {dt.strftime('%Y-%m-%d %H:%M')}", "",
        f"> 提交时间：{dt.strftime('%Y-%m-%d %H:%M:%S')}", "",
        "| 题目 | 回答 |", "|------|------|",
    ]
    for key, label in questions.items():
        val = data.get(key, "未填写")
        if isinstance(val, list):
            val = "、".join(val) if val else "未填写"
        if not val:
            val = "未填写"
        lines.append(f"| {label} | {val} |")
    lines.extend(["", "---", ""])
    return "\n".join(lines)


@app.post("/api/submit")
async def submit_survey(request: Request):
    data = await request.json()
    submit_time = data.get("submitTime", datetime.now().isoformat())
    dt = datetime.fromisoformat(submit_time.replace("Z", "+00:00"))
    file_id = f"{dt.strftime('%Y%m%d')}_{dt.strftime('%H%M%S')}"

    # 暂存到 pending（等主人确认）
    PENDING_DIR.mkdir(parents=True, exist_ok=True)
    json_path = PENDING_DIR / f"{file_id}.json"
    json_path.write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8")

    # 同时生成 md 方便预览
    md_content = make_md(file_id, data, dt)
    md_path = PENDING_DIR / f"{file_id}.md"
    md_path.write_text(md_content, encoding="utf-8")

    return JSONResponse({"ok": True, "message": "提交成功！", "file": f"{file_id}.md"})


@app.get("/api/pending")
async def list_pending():
    """列出所有待确认的提交"""
    PENDING_DIR.mkdir(parents=True, exist_ok=True)
    files = sorted(PENDING_DIR.glob("*.json"), reverse=True)
    results = []
    for f in files:
        try:
            data = json.loads(f.read_text(encoding="utf-8"))
            results.append({
                "id": f.stem,
                "time": data.get("submitTime", ""),
                "q1": data.get("q1", ""),
                "q2": data.get("q2", ""),
                "q3": data.get("q3", ""),
                "q12": data.get("q12", ""),
            })
        except Exception:
            pass
    return JSONResponse({"total": len(files), "pending": results})


@app.get("/api/pending/{file_id}")
async def get_pending(file_id: str):
    """获取某条待确认提交的详情"""
    md_path = PENDING_DIR / f"{file_id}.md"
    if not md_path.exists():
        return JSONResponse({"ok": False, "message": "不存在"}, status_code=404)
    return JSONResponse({"ok": True, "content": md_path.read_text(encoding="utf-8")})


@app.post("/api/confirm/{file_id}")
async def confirm_submission(file_id: str):
    """确认 → 从 pending 移到知识库"""
    src_json = PENDING_DIR / f"{file_id}.json"
    src_md = PENDING_DIR / f"{file_id}.md"

    if not src_json.exists():
        return JSONResponse({"ok": False, "message": "不存在"}, status_code=404)

    KNOWLEDGE_DIR.mkdir(parents=True, exist_ok=True)

    # 移动到知识库
    dest_json = KNOWLEDGE_DIR / f"{file_id}.json"
    dest_md = KNOWLEDGE_DIR / f"{file_id}.md"
    src_json.rename(dest_json)
    if src_md.exists():
        src_md.rename(dest_md)

    return JSONResponse({"ok": True, "message": f"已保存到知识库: {file_id}.md"})


@app.post("/api/reject/{file_id}")
async def reject_submission(file_id: str):
    """拒绝 → 直接删除"""
    for ext in [".json", ".md"]:
        p = PENDING_DIR / f"{file_id}{ext}"
        if p.exists():
            p.unlink()
    return JSONResponse({"ok": True, "message": f"已拒绝并删除: {file_id}"})


@app.get("/api/submissions")
async def list_submissions():
    """列出已确认的提交"""
    KNOWLEDGE_DIR.mkdir(parents=True, exist_ok=True)
    files = sorted(KNOWLEDGE_DIR.glob("*.json"), reverse=True)
    results = []
    for f in files[:50]:
        try:
            data = json.loads(f.read_text(encoding="utf-8"))
            results.append({
                "id": f.stem,
                "time": data.get("submitTime", ""),
                "q1": data.get("q1", ""),
                "q2": data.get("q2", ""),
                "q12": data.get("q12", ""),
            })
        except Exception:
            pass
    return JSONResponse({"total": len(files), "submissions": results})


@app.get("/", response_class=HTMLResponse)
async def index():
    index_path = Path(__file__).parent / "index.html"
    return HTMLResponse(index_path.read_text(encoding="utf-8"))


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8765)
