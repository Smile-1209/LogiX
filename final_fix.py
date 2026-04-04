import os, re

path = r'c:\Users\USER\Desktop\26.1\LiDAR_test\templates\3d.html'
if not os.path.exists(path):
    print(f'File not found: {path}')
    exit(1)

with open(path, 'r', encoding='utf-8') as f:
    content = f.read()

# 1. Add Alert CSS (with red text and text-shadow)
if '.pulse-alert' not in content:
    alert_css = """
        .red { color: #f87171 !important; }
        .pulse-alert { 
            color: #f87171 !important; 
            text-shadow: 0 0 15px #f87171; 
            animation: alert-blink 0.5s infinite alternate; 
            font-weight: 800;
        }
        @keyframes alert-blink { from { opacity: 0.5; } to { opacity: 1; } }
"""
    if '.status-text {' in content:
        content = content.replace('.status-text {', alert_css + '\n        .status-text {')

# 2. Add HUD row for Object Count (if it wasn't added)
if 'danger-obj-count' not in content:
    content = re.sub(
        r'(<span class="hud-value" id="last-batch-pts">0</span>\s+</div>)',
        r'\1\n            <div class="hud-row">\n                <span class="hud-label">인식 물체 (Danger)</span>\n                <span class="hud-value red" id="danger-obj-count">0</span>\n            </div>',
        content
    )

with open(path, 'w', encoding='utf-8') as f:
    f.write(content)
print('SUCCESS_FINAL')
