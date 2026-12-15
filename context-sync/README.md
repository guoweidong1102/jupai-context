# Context Sync

需要 Python 3.11 或更高版本。工具只依赖标准库。

## 预览

```bash
python3 sync.py --root .. --preview
```

## 发送 Coze Webhook

```bash
COZE_TRIGGER_URL='https://...' \
COZE_TRIGGER_TOKEN='...' \
python3 sync.py --root .. --send
```

发送前会检查文档状态、同步标记和敏感内容。工具只传送文档 ID、版本、标题、摘要和内容哈希，不传送完整文档。
