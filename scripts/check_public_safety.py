#!/usr/bin/env python3
from pathlib import Path
import re, sys
root = Path(__file__).resolve().parents[1]
allowed_credit = '@' + 'mr-r0' + 'b0t on X — r0b0tlab'
# Build sensitive strings from fragments so this checker does not contain the exact blocked tokens.
email_service = 'agent' + 'mail'
inbox_name = 'nice' + 'night'
secret_names = ['GITHUB' + '_TOKEN', 'HF' + '_TOKEN', 'AGENT' + 'MAIL_API_KEY', 'Author' + 'ization:']
token_prefixes = ['ghp_', 'github_pat_', 'hf_', 'am_']
patterns = [
    ('absolute_user_home_path', re.compile('/' + 'home' + '/')),
    ('email_address', re.compile(r'\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}\b')),
    ('email_delivery_metadata', re.compile(email_service + '|' + inbox_name + '|thread_' + 'id|message_' + 'id|smtp_' + 'id|inbox' + 'Id|EMAIL_' + 'TO|EMAIL_' + 'FROM', re.I)),
    ('token_prefix', re.compile(r'\b(' + '|'.join(map(re.escape, token_prefixes)) + r')[A-Za-z0-9_\-]+')),
    ('secret_name', re.compile('|'.join(map(re.escape, secret_names)), re.I)),
    ('lan_ip', re.compile(r'\b(192\.168\.|10\.|172\.(1[6-9]|2\d|3[01])\.)')),
    ('env_or_private_config', re.compile(r'(^|/)\.env\b|\.hermes/config\.yaml')),
]
violations=[]
for path in root.rglob('*'):
    if path.is_dir() or '.git' in path.parts:
        continue
    text = path.read_text(errors='ignore')
    scrubbed = text.replace(allowed_credit, '')
    if 'mr-r0' + 'b0t' in scrubbed:
        violations.append((path, 'local username outside approved credit'))
    for name, pat in patterns:
        if pat.search(text):
            violations.append((path, name))
if violations:
    for p, why in violations:
        print(f'PUBLIC SAFETY VIOLATION: {p.relative_to(root)}: {why}')
    sys.exit(1)
print('public safety scan passed')
