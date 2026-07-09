---
name: wechat-greeting
description: >
  Send a message to contacts via WeChat. Supports greeting generation
  (≤50 Chinese characters) or sending custom messages.
  Supports both Windows and macOS.
  Use when asked to "send greeting", "微信问候", "给暖宝发消息",
  "给某人发消息", "send message to xxx", "wechat greeting message",
  or "send wechat greeting".
allowed-tools: shell
---

# WeChat Message Sender

## Overview

Send messages to WeChat contacts. Can generate a warm greeting automatically
or send a custom message specified by the user. Supports both Windows and macOS.

## Workflow

1. **Determine message content**
   - If user provides a specific message → use it directly
   - If user asks for a greeting → generate one (≤50 Chinese characters)
     - Rotate themes: encouragement, health reminders, gratitude, positive affirmations
     - Max 1-2 emojis, avoid repetitive openings like "亲爱的"

2. **Detect platform and send**
   - Run the cross-platform script which auto-detects OS:
     ```bash
     # Send to all default contacts
     python scripts/send_greeting.py --message "消息内容"

     # Send to specific contact(s)
     python scripts/send_greeting.py --message "消息内容" --contacts "联系人名字"

     ```
   - On **Windows**: uses `wxauto` library (UI Automation)
   - On **macOS**: uses AppleScript via `osascript` (GUI scripting)

3. **Report result**
   - Show the generated message and delivery status to the user

## Instructions

When this skill is triggered:

1. Determine the message:
   - If user says "给XX发消息: ..." → use user's message, `--contacts "XX"`
   - If user says "给XX发问候" → generate greeting, `--contacts "XX"`
   - If user says "发早安" / "send greeting" → generate greeting, send to all default contacts

2. Generate greeting (only when needed):
   - Length: ≤ 50 Chinese characters (strict, truncate if needed), and ≥ 20 Chinese characters
   - Style: warm, natural, like talking to family
   - Themes (rotate randomly):
     - Encouragement for the day ahead
     - Health and wellness reminders
     - Gratitude and love expression
     - Positive affirmations
     - Weather/season-related warmth
   - Do NOT use excessive emojis (max 1-2)

3. Execute the send script:
   ```bash
   # Send to specific contact
   python scripts/send_greeting.py --message "message content" --contacts "contact name"

   # Send to multiple contacts
   python scripts/send_greeting.py --message "message content" --contacts "contact1" "contact2"

   # Send to all default contacts
   python scripts/send_greeting.py --message "message content"