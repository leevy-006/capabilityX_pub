"""
Cross-platform WeChat greeting sender.
Supports Windows (via wxauto) and macOS (via AppleScript).
"""

import argparse
import platform
import subprocess
import sys
import time
import os

# =============================================
CONTACTS = [
    {"name": "沐宝", "type": "contact"},
    {"name": "暖宝", "type": "contact"},
    {"name": "沐暖家", "type": "group"},
    {"name": "文件传输助手", "type": "contact"},
]
# =============================================

# DeepSeek API 配置
# DEEPSEEK_API_KEY = os.getenv("DEEPSEEK_API_KEY", "sk-4441d231c5b64cd1a1a073cacadab57d")
AI_API_KEY = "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"
AI_BASE_URL = "https://integrate.api.nvidia.com/v1"
# AI_MODEL = "deepseek-ai/deepseek-v4-pro"
AI_MODEL = "qwen/qwen3.5-122b-a10b"

def generate_greeting_deepseek() -> str:
    if not AI_API_KEY:
        print("❌ Error : AI_API_KEY not set.")
        sys.exit(1)

    try:
        from openai import OpenAI
    except ImportError:
        print("❌ openai not installed. Please run: pip install openai")
        sys.exit(1)

    client = OpenAI(api_key=AI_API_KEY, base_url=AI_BASE_URL)

    prompt = """
    You are now my family member. Please send me a Chinesegreeting.

    Requirements:
    1. Keep the tone warm and natural, like an everyday chat.
    2. Limit the length to under 50 words.
    3. Include 1-2 emojis.
    4. Do not preach or lecture; simply express care or encouragement.
    5. Output the message directly without quotation marks or any explanations.

    Today's theme can be: a weather reminder, words of encouragement, or simply missing each other.
    """

    try:
        response = client.chat.completions.create(
            model=AI_MODEL,
            messages=[{"role": "user", "content": prompt}],
            max_tokens=100,
            temperature=1.0,
        )
        greeting = response.choices[0].message.content.strip()

        if greeting.startswith(("「", '"', '"', "'")):
            greeting = greeting[1:]
        if greeting.endswith(("」", '"', '"', "'")):
            greeting = greeting[:-1]

        return greeting

    except Exception as e:
        print(f"❌ Call AI API failed: {e}")
        sys.exit(1)

def send_windows(message: str, contacts: list[str]) -> None:
    """Send message via wxauto on Windows."""
    try:
        from wxauto import WeChat
    except ImportError:
        print("❌ wxauto not installed. Please run: pip install wxauto")
        sys.exit(1)

    try:
        wx = WeChat()
    except Exception as e:
        print(f"❌ Failed to connect to WeChat. Please make sure WeChat is logged in on your PC: {e}")
        sys.exit(1)

    success, failed = [], []
    for contact in contacts:
        try:
            wx.SendMsg(message, contact)
            success.append(contact)
            print(f"✅ send to [{contact}]: {message}")
        except Exception as e:
            failed.append((contact, str(e)))
            print(f"❌ send to [{contact}] 失败: {e}")

    _print_summary(success, failed)


def send_macos(message: str, contacts: list[dict]) -> None:
    """Send message via AppleScript on macOS."""
    # Check if WeChat is running
    check_cmd = '''
    tell application "System Events"
        set wechatRunning to (name of processes) contains "WeChat"
    end tell
    wechatRunning
    '''
    result = subprocess.run(
        ["osascript", "-e", check_cmd],
        capture_output=True, text=True
    )
    if "true" not in result.stdout.lower():
        print("❌ WeChat not running. Please start WeChat and log in.")
        sys.exit(1)

    success, failed = [], []
    for contact in contacts:
        name = contact["name"]
        ctype = contact["type"]
        try:
            _send_single_macos(message, name, ctype)
            success.append(name)
            print(f"✅ send to [{name}]({ctype}): {message}")
        except Exception as e:
            failed.append((name, str(e)))
            print(f"❌ send to [{name}]({ctype}) failed: {e}")

    _print_summary(success, failed)


# def _send_single_macos(message: str, contact: str) -> None:
#     """Send a single message to a contact on macOS via AppleScript."""
#     # Step 1: Activate WeChat and use Cmd+F to search for contact
#     script = f'''
#     tell application "WeChat"
#         activate
#     end tell

#     delay 1

#     tell application "System Events"
#         tell process "WeChat"
#             -- Use Cmd+F to open search
#             keystroke "f" using command down
#             delay 0.8

#             -- Type contact name to search
#             set the clipboard to "{contact}"
#             keystroke "v" using command down
#             delay 1.5

#             -- Press Enter to select first search result
#             key code 36
#             delay 1

#             -- Type message via clipboard (supports Chinese)
#             set the clipboard to "{message}"
#             keystroke "v" using command down
#             delay 0.5

#             -- Press Enter to send
#             key code 36
#             delay 0.5

#             -- Press Escape to close search
#             key code 53
#         end tell
#     end tell
#     '''
#     result = subprocess.run(
#         ["osascript", "-e", script],
#         capture_output=True, text=True
#     )
#     if result.returncode != 0:
#         raise RuntimeError(result.stderr.strip())

def _send_single_macos(message: str, contact_name: str, contact_type: str) -> None:
    """Send a single message to a contact on macOS via AppleScript."""
    import tempfile

    jump_to_last = ""
    if contact_type == "group":
        jump_to_last = '''
                -- Up 跳到搜索结果最后一行
                key code 126
                delay 0.3
                key code 36
                delay 0.3
    '''

    script_content = f'''
    on run argv
    set contactName to item 1 of argv
    set messageText to item 2 of argv

    tell application "WeChat"
        activate
    end tell

    delay 1

    tell application "System Events"
        tell process "WeChat"
            keystroke "f" using command down
            delay 0.8

            set the clipboard to contactName
            keystroke "v" using command down
            delay 1.5
{jump_to_last}
            key code 36
            delay 1

            keystroke tab using shift down
            delay 0.3
            keystroke tab
            delay 0.3

            set the clipboard to messageText
            keystroke "v" using command down
            delay 0.5

            key code 36
            delay 0.5

            key code 53
        end tell
    end tell
end run
'''

    with tempfile.NamedTemporaryFile(mode='w', suffix='.scpt', delete=False) as f:
        f.write(script_content)
        script_path = f.name

    try:
        result = subprocess.run(
            ["osascript", script_path, contact_name, message],
            capture_output=True, text=True
        )
        if result.returncode != 0:
            raise RuntimeError(result.stderr.strip())
    finally:
        os.unlink(script_path)


def _print_summary(success: list[str], failed: list[tuple[str, str]]) -> None:
    """Print send result summary."""
    print(f"\n📊 send result: success {len(success)} 人, failed {len(failed)} 人")
    if failed:
        print("failed contacts:")
        for name, err in failed:
            print(f"  - {name}: {err}")
        sys.exit(1)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="send WeChat greetings (cross-platform)")
    parser.add_argument("--message", "-m", required=False, help="要发送的问候语")
    parser.add_argument(
        "--contacts", "-c", nargs="+", help="指定联系人（覆盖默认列表）"
    )
    parser.add_argument(
        "--dry-run", action="store_true", help="仅预览，不实际发送"
    )
    args = parser.parse_args()

    if args.contacts:
        target_contacts = []
        for name in args.contacts:
            matched = next((c for c in CONTACTS if c["name"] == name), None)
            if matched:
                target_contacts.append(matched)
            else:
                target_contacts.append({"name": name, "type": "contact"})
    else:
        target_contacts = CONTACTS

    contact_names = [c["name"] for c in target_contacts]

    if args.dry_run:
        print("🔍 Dry Run mode")
        print(f"📝 Message content: {args.message}")
        print(f"👥 Target contacts: {', '.join(contact_names)}")
        print(f"💻 Current platform: {platform.system()}")
        sys.exit(0)

    current_os = platform.system()
    print(f"💻 Detected platform: {current_os}")
    print(f"📝 Message to send: {args.message}")
    print(f"👥 Target contacts: {', '.join(contact_names)}")
    print("-" * 40)

    if args.message:
        message = args.message
    else:
        message = generate_greeting_deepseek()

    if current_os == "Windows":
        send_windows(message, contact_names)
    elif current_os == "Darwin":
        send_macos(message, target_contacts)
    else:
        print(f"❌ Unsupported platform: {current_os}, only Windows and macOS are supported")
        sys.exit(1)