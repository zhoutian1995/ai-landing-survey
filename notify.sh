#!/bin/bash
# FDE Survey Watchdog — 检查新问卷提交，通过 Hermes 推送飞书卡片
# 由 Hermes cron 调用

PENDING_DIR="/home/admin/survey-pending"
SENT_DIR="/home/admin/survey-notify-sent"
SURVEY_URL="http://127.0.0.1:8765"

mkdir -p "$SENT_DIR"

# 查 pending 列表
pending_json=$(curl -s "$SURVEY_URL/api/pending" 2>/dev/null)
if [ -z "$pending_json" ]; then
    exit 0
fi

# 逐条检查
total=$(echo "$pending_json" | python3 -c "import sys,json; print(json.load(sys.stdin).get('total',0))" 2>/dev/null)

if [ "$total" = "0" ] || [ -z "$total" ]; then
    exit 0
fi

# 获取所有 pending id
echo "$pending_json" | python3 -c "
import sys, json
data = json.load(sys.stdin)
for item in data.get('pending', []):
    fid = item['id']
    print(fid)
" 2>/dev/null | while read fid; do
    # 检查是否已通知过
    if [ -f "$SENT_DIR/$fid" ]; then
        continue
    fi
    
    # 获取详情
    detail=$(curl -s "$SURVEY_URL/api/pending/$fid" 2>/dev/null)
    content=$(echo "$detail" | python3 -c "import sys,json; print(json.load(sys.stdin).get('content',''))" 2>/dev/null)
    
    if [ -z "$content" ]; then
        continue
    fi
    
    # 输出通知内容（Hermes cron 会把这个发到飞书）
    echo "📋 **新问卷提交** ($fid)"
    echo ""
    echo "$content"
    echo ""
    echo "回复 \`确认 $fid\` 保存到知识库，\`拒绝 $fid\` 丢弃"
    echo "---"
    
    # 标记已通知
    touch "$SENT_DIR/$fid"
done
