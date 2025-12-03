"""
Script to replace datetime.utcnow() with Vietnam timezone equivalent
Run: python fix_timezone.py
"""
import os
import re

def replace_utcnow_in_file(filepath):
    """Replace datetime.utcnow() with vietnam_now() in a file"""
    with open(filepath, 'r', encoding='utf-8') as f:
        content = f.read()

    original_content = content

    # Check if file already imports vietnam_now
    has_import = 'from app.utils.datetime_utils import' in content

    # Replace datetime.utcnow() with vietnam_now()
    content = re.sub(r'datetime\.utcnow\(\)', 'vietnam_now()', content)

    # Add import if needed and changes were made
    if content != original_content and not has_import:
        # Find where datetime is imported
        if 'from datetime import' in content:
            # Add vietnam_now to existing datetime import section
            content = re.sub(
                r'(from datetime import [^\n]+)',
                r'\1\nfrom app.utils.datetime_utils import vietnam_now',
                content,
                count=1
            )
        elif 'import datetime' in content:
            # Add new import line
            content = re.sub(
                r'(import datetime[^\n]*)',
                r'\1\nfrom app.utils.datetime_utils import vietnam_now',
                content,
                count=1
            )

    # Write back if changed
    if content != original_content:
        with open(filepath, 'w', encoding='utf-8') as f:
            f.write(content)
        return True
    return False

def main():
    """Replace utcnow in all Python files"""
    app_dir = 'app'
    files_changed = []

    for root, dirs, files in os.walk(app_dir):
        for file in files:
            if file.endswith('.py'):
                filepath = os.path.join(root, file)
                if replace_utcnow_in_file(filepath):
                    files_changed.append(filepath)
                    print(f'✅ Updated: {filepath}')

    print(f'\n📊 Summary:')
    print(f'Total files changed: {len(files_changed)}')
    print(f'\n✨ Timezone changed to Vietnam (UTC+7)!')

if __name__ == '__main__':
    main()
