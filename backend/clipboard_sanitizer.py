"""
clipboard_sanitizer.py – Clipboard Security Scanner
Detects API keys, passwords, tokens, and secrets in clipboard content.
Warns user before they accidentally paste sensitive data.
"""
import re

# Patterns for sensitive data
SENSITIVE_PATTERNS = [
    (r'(?i)(password|passwd|pwd)\s*[=:]\s*\S+',           'Password'),
    (r'(?i)(api[_-]?key|apikey)\s*[=:]\s*[A-Za-z0-9_\-]{16,}', 'API Key'),
    (r'(?i)(secret[_-]?key|secret)\s*[=:]\s*[A-Za-z0-9_\-]{16,}', 'Secret Key'),
    (r'(?i)(access[_-]?token|auth[_-]?token)\s*[=:]\s*\S+', 'Auth Token'),
    (r'AKIA[0-9A-Z]{16}',                                  'AWS Access Key'),
    (r'(?i)sk-[A-Za-z0-9]{32,}',                          'OpenAI API Key'),
    (r'ghp_[A-Za-z0-9]{36}',                              'GitHub Token'),
    (r'xox[baprs]-[A-Za-z0-9\-]{10,}',                   'Slack Token'),
    (r'-----BEGIN (RSA |EC |OPENSSH )?PRIVATE KEY-----',  'Private Key'),
    (r'(?i)mongodb(\+srv)?://[^:]+:[^@]+@',               'MongoDB URI with credentials'),
    (r'(?i)postgres(ql)?://[^:]+:[^@]+@',                 'PostgreSQL URI with credentials'),
    (r'(?i)mysql://[^:]+:[^@]+@',                         'MySQL URI with credentials'),
    (r'[0-9]{16}',                                         'Possible Credit Card Number'),
    (r'\b[0-9]{3}-[0-9]{2}-[0-9]{4}\b',                  'Possible SSN'),
]


def scan_clipboard(text: str) -> list:
    """
    Scan text for sensitive patterns.
    Returns list of findings: [{'type': str, 'match': str}]
    """
    if not text or len(text) < 8:
        return []

    findings = []
    for pattern, label in SENSITIVE_PATTERNS:
        matches = re.findall(pattern, text)
        if matches:
            # Redact the actual value for safety
            redacted = str(matches[0])[:6] + '***' if matches else '***'
            findings.append({
                'type':    label,
                'preview': redacted,
            })

    return findings


def check_clipboard_safety(text: str) -> dict:
    """
    Returns safety assessment of clipboard content.
    """
    findings = scan_clipboard(text)
    is_safe  = len(findings) == 0

    return {
        'is_safe':  is_safe,
        'findings': findings,
        'count':    len(findings),
        'message':  (
            'Clipboard looks safe.' if is_safe
            else f'⚠️ Sensitive data detected: {", ".join(f["type"] for f in findings)}'
        ),
    }
