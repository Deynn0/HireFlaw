import os
import re

dirs_to_fix = [
    'app/services',
    'app/repositories',
    'app/embeddings',
    'app/workers',
    'app/security',
    'app/middleware',
    'app/utils',
    'app/models',
]

for d in dirs_to_fix:
    if not os.path.isdir(d):
        continue
    for fname in os.listdir(d):
        if not fname.endswith('.py'):
            continue
        path = os.path.join(d, fname)
        with open(path, encoding='utf-8', errors='replace') as f:
            content = f.read()
        # The heredoc produced: `"`"`"text`"`"`"  — backticks around each quote
        # Replace those with proper triple-quote strings
        fixed = content.replace('`"`"`"', '"""').replace('`"``"``"', '"""')
        # Also handle any remaining lone backtick before/after quotes
        fixed = re.sub(r'`(")', r'\1', fixed)
        fixed = re.sub(r'(`)', '', fixed)
        if fixed != content:
            with open(path, 'w', encoding='utf-8') as f:
                f.write(fixed)
            print(f'Fixed: {path}')
        else:
            print(f'OK:    {path}')
