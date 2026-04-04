import re, os

path = r'c:\Users\USER\Desktop\26.1\LiDAR_test\templates\3d.html'
with open(path, 'r', encoding='utf-8') as f:
    content = f.read()

# 1. Add HUD Slider
hud_target = r'<div class="hud-row">\s*<span class="hud-label">노이즈 필터 \(Noise Filter\)</span>.*?</div>'
hud_replace = """<div class="hud-row">
                        <span class="hud-label">노이즈 필터 (Noise Filter)</span>
                        <input type="checkbox" id="check-filter" style="cursor: pointer;" checked>
                    </div>
                    <div class="hud-row">
                        <span class="hud-label" style="font-size: 0.75rem;">인식 감도 (<span id="val-cluster">0.25</span>m)</span>
                        <input type="range" id="slider-cluster" min="0.1" max="1.0" step="0.05" value="0.25" style="width: 70px; cursor: pointer;" oninput="document.getElementById('val-cluster').textContent=this.value">
                    </div>"""
content = re.sub(hud_target, hud_replace, content, flags=re.DOTALL)

# 2. Add scanHistory declaration
if 'let scanHistory = [];' not in content:
    content = content.replace(
        'let dangerBoxPool = [];',
        'let scanHistory = [];\n                const POINT_LIFETIME = 5000;\n                let dangerBoxPool = [];'
    )

# 3. Modify detectObjects to take distance properly
content = re.sub(
    r'function detectObjects\(points\) \{',
    r'function detectObjects(points, distThreshold) {',
    content
)
content = re.sub(
    r'if \(distSq < CLUSTER_DISTANCE \*\* 2\) \{',
    r'if (distSq < distThreshold ** 2) {',
    content
)

# 4. Modify addPointsFromScans definition
content = re.sub(
    r'function addPointsFromScans\(scanArray\) \{.*?let writeIdx = currentPointCount;.*?let currentDangerPoints = \[\];',
    r"""function addPointsFromScans(scanArray, currentDangerPoints) {
                    if (scanArray.length === 0) return;
                    const posAttr = geometry.getAttribute('position');
                    const colAttr = geometry.getAttribute('color');
                    const flipX = document.getElementById('check-flip-x').checked ? -1 : 1;
                    const flipZ = document.getElementById('check-flip-z').checked ? -1 : 1;
                    const flipY = document.getElementById('check-flip-y').checked ? -1 : 1;
                    const swapXY = document.getElementById('check-swap-xy').checked;
                    const useFilter = document.getElementById('check-filter').checked;

                    let totalNewPoints = 0;
                    scanArray.forEach(s => totalNewPoints += s.length);
                    let writeIdx = currentPointCount;
                    if (currentPointCount + totalNewPoints > MAX_POINTS) {
                        const overflow = (currentPointCount + totalNewPoints) - MAX_POINTS;
                        positions.copyWithin(0, overflow * 3);
                        colors.copyWithin(0, overflow * 3);
                        writeIdx = MAX_POINTS - totalNewPoints;
                        currentPointCount = writeIdx;
                    }""",
    content, flags=re.DOTALL
)

# Remove the internal flush logic from addPointsFromScans
internal_flush = r"""currentPointCount = writeIdx;
                    posAttr\.needsUpdate = true;
                    colAttr\.needsUpdate = true;
                    geometry\.setDrawRange\(0, currentPointCount\);
                    if \(dangerEnabled\) updateObjectBoxes\(detectObjects\(currentDangerPoints\)\);"""
content = re.sub(internal_flush, 'currentPointCount = writeIdx;', content)

internal_flush2 = r"""currentPointCount = writeIdx;
                    posAttr\.needsUpdate = true;
                    colAttr\.needsUpdate = true;
                    geometry\.setDrawRange\(0, currentPointCount\);
                    if \(dangerEnabled\) updateObjectBoxes\(detectObjects\(currentDangerPoints, clusterDist\)\);"""
content = re.sub(internal_flush2, 'currentPointCount = writeIdx;', content)


# 5. Modify socket logic
old_socket = r"""socket\.on\('mqtt_batch'.*?if \(scans && scans\.length > 0\) \{.*?addPointsFromScans\(scans\);.*?batchesReceived\+\+;.*?document\.getElementById\('last-batch-pts'\)\.textContent = ptsCount\.toLocaleString\(\);.*?\}"""
new_socket = """socket.on('mqtt_batch', (payload) => {
                    const scans = payload.points_3d;
                    if (scans && scans.length > 0) {
                        scanHistory.push({ time: Date.now(), scans: scans });
                        batchesReceived++;

                        const nowTime = Date.now();
                        scanHistory = scanHistory.filter(h => nowTime - h.time <= POINT_LIFETIME);

                        currentPointCount = 0;
                        let currentDangerPoints = [];
                        scanHistory.forEach(h => {
                            addPointsFromScans(h.scans, currentDangerPoints);
                        });

                        const posAttr = geometry.getAttribute('position');
                        const colAttr = geometry.getAttribute('color');
                        posAttr.needsUpdate = true;
                        colAttr.needsUpdate = true;
                        geometry.setDrawRange(0, currentPointCount);

                        const distVal = document.getElementById('slider-cluster') ? parseFloat(document.getElementById('slider-cluster').value) : 0.25;
                        if (dangerEnabled) updateObjectBoxes(detectObjects(currentDangerPoints, distVal));

                        document.getElementById('total-points').textContent = currentPointCount.toLocaleString();
                        document.getElementById('batch-count').textContent = batchesReceived;
                        
                        let ptsCount = 0;
                        scans.forEach(s => ptsCount += s.length);
                        document.getElementById('last-batch-pts').textContent = ptsCount.toLocaleString();
                    }"""
content = re.sub(old_socket, new_socket, content, flags=re.DOTALL)


with open(path, 'w', encoding='utf-8') as f:
    f.write(content)
print("SUCCESS")
