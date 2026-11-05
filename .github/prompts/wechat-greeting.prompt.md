---
mode: agent
description: Send a warm greeting to family contacts via WeChat
---

Use the greeting skill in this workspace to generate a warm greeting (≤50 Chinese characters) and send it to the configured family contacts by running the WeChat sender script.

When the user asks for a greeting, create a warm and natural message, then run:

<!-- ```bash
cd .github/skills/wechat-greeting
python3 scripts/send_greeting.py --message "<generated greeting>"
``` -->
```bash
cd .github/skills/wechat-greeting
python3 scripts/send_greeting.py
```
