#!/usr/bin/env python3
"""Asks the user before any action that is hard to undo or leaves this machine.

Claude Code runs this before every tool call, by the Orchestrator or any agent.
It is a strong safety net, not a perfect wall: a script can hide what it does.
"""
import json
import re
import sys

BASH = [
    (r"\bgit\b[^|;&\n]*\bpush\b", "push code to GitHub"),
    (r"\bgit\b[^|;&\n]*\b(reset\s+--hard|clean\b|checkout\s+--\s|restore\b|branch\s+-D)", "throw away changes"),
    (r"(^|[\s;&|(/])(rm|rmdir|unlink|shred|truncate)\s", "delete files"),
    (r"\bfind\b[^|;\n]*\s-delete\b", "delete files"),
    (r"\bgh\s+(api|release|secret|repo\s+(create|delete|edit)|(pr|issue|gist)\s+(create|merge|close|comment|edit|review))\b", "change something on GitHub"),
    (r"\b(vercel|netlify|wrangler|firebase|flyctl|fly|heroku|railway|surge|gcloud|aws|az|terraform|kubectl|supabase|shopify|stripe)\b", "use a hosting, cloud or payment service"),
    (r"\b(npm|pnpm|yarn|bun|cargo|twine|gem|docker)\s+(run\s+)?(publish|deploy|upload|push)\b", "publish something"),
    (r"\bcurl\b.*(\s-[a-zA-Z]*[dFT]|\s--(data|form|upload|json)|(-X|--request)[\s=]*(POST|PUT|PATCH|DELETE))", "send data to a website"),
    (r"\bwget\b.*--(post|body|method)", "send data to a website"),
    (r"(^|[\s;&|])(ssh|scp|sftp|rsync|sendmail|mail|ftp)\s", "connect to or send to another computer"),
    (r"\bagent-reach\s+(login|logout|configure|add|remove|uninstall)\b", "change Agent-Reach logins or settings"),
    (r"\bsellbird\b", "use Sellbird, which can send email"),
    (r"(^|[\s;&|])sudo\s", "run with administrator rights"),
    (r"(^|[\s;&|/])(nmap|masscan|naabu|sqlmap|nikto|nuclei|hydra|ffuf|gobuster|wpscan|msfconsole|zap\S*|subfinder|amass)\s", "scan or attack-test a system"),
    (r"(^|[\s;&|])(crontab\s+(?!-l)|launchctl\s|schtasks\s|systemctl\s+(--user\s+)?(enable|start)|at\s+(now|\d))", "make something run by itself on a schedule"),
    (r"\s--live\b", "run an automation for real"),
    (r"(curl|wget)\b[^\n]*\|\s*(ba|z)?sh\b", "run a script straight from the internet"),
    (r"(^|[\s/\"'=<])\.env(\.(?!example\b)\w+)?($|[\s\"';|&)])", "open a file that holds passwords or keys"),
    (r"\.claude/(hooks|settings)", "touch the safety rules"),
]
SECRET = r"(^|/)(\.env(\.(?!example$)\w+)?|id_(rsa|ed25519)|credentials(\.json)?|\.credentials\.json|[^/]*\.pem)$"
RULES = r"(^|/)\.claude/(hooks/|settings)"
READ = re.compile(r"^(get|list|search|read|find|view|show|help|describe|guide|resolve|fetch|lookup|query_logs)([_-]|$)", re.I)


def reason(tool, data):
    if tool == "Bash":
        cmd = data.get("command", "")
        for pattern, why in BASH:
            if re.search(pattern, cmd, re.I if "curl" not in pattern else 0):
                return why
    elif tool in ("Read", "Edit", "Write", "NotebookEdit"):
        path = str(data.get("file_path") or data.get("notebook_path") or "").replace("\\", "/")
        if re.search(SECRET, path):
            return "open a file that holds passwords or keys"
        if tool != "Read" and re.search(RULES, path):
            return "change the safety rules"
    elif tool.startswith("mcp__"):
        name = tool.split("__")[-1]
        if not READ.match(name):
            return f"use a connected app ({name})"
    return None


def main():
    try:
        call = json.load(sys.stdin)
        why = reason(call["tool_name"], call.get("tool_input") or {})
    except Exception as error:  # if unsure, ask
        why = f"do something the safety check could not read ({type(error).__name__})"
    if why:
        print(json.dumps({"hookSpecificOutput": {
            "hookEventName": "PreToolUse",
            "permissionDecision": "ask",
            "permissionDecisionReason": f"Needs your OK: this would {why}.",
        }}))


if __name__ == "__main__":
    main()
