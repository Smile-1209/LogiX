import os

path = r'c:\Users\USER\Desktop\26.1\LiDAR_test\templates\3d.html'
if not os.path.exists(path):
    print(f'File not found: {path}')
    exit(1)

with open(path, 'r', encoding='utf-8') as f:
    content = f.read()

# 1. Update HUD to include Object Count
if '<span id="last-batch-pts">0</span>' in content:
    content = content.replace(
        '<span class="hud-value" id="last-batch-pts">0</span>\n            </div>',
        '<span class="hud-value" id="last-batch-pts">0</span>\n            </div>\n            <div class="hud-row">\n                <span class="hud-label">인식 물체 (Danger)</span>\n                <span class="hud-value red" id="danger-obj-count">0</span>\n            </div>'
    )

# 2. Add Cluster Logic Variables (after dangerP1Local)
if 'let dangerP1Local = null;' in content:
    content = content.replace(
        'let dangerP1Local = null;',
        'let dangerP1Local = null;\n\n        // Object Detection Variables\n        let dangerBoxPool = [];\n        let activeBoxes = [];\n        const CLUSTER_DISTANCE = 0.5; // (meters) distance threshold\n        const MIN_CLUSTER_POINTS = 5;'
    )

# 3. Add detectObjects and updateObjectBoxes functions before clearPoints
detect_funcs = """
        function detectObjects(points) {
            if (points.length < MIN_CLUSTER_POINTS) return [];
            
            const clusters = [];
            const visited = new Uint8Array(points.length);
            
            for (let i = 0; i < points.length; i++) {
                if (visited[i]) continue;
                
                const cluster = [];
                const queue = [i];
                visited[i] = 1;
                
                while (queue.length > 0) {
                    const idx = queue.shift();
                    const p1 = points[idx];
                    cluster.push(p1);
                    
                    for (let j = 0; j < points.length; j++) {
                        if (visited[j]) continue;
                        const p2 = points[j];
                        const distSq = (p1.x - p2.x)**2 + (p1.y - p2.y)**2 + (p1.z - p2.z)**2;
                        if (distSq < CLUSTER_DISTANCE**2) {
                            visited[j] = 1;
                            queue.push(j);
                        }
                    }
                }
                if (cluster.length >= MIN_CLUSTER_POINTS) clusters.push(cluster);
            }
            return clusters;
        }

        function updateObjectBoxes(clusters) {
            // Remove old boxes
            activeBoxes.forEach(box => { box.visible = false; dangerBoxPool.push(box); });
            activeBoxes = [];
            
            clusters.forEach((cluster, idx) => {
                let box;
                if (dangerBoxPool.length > 0) box = dangerBoxPool.pop();
                else {
                    box = new THREE.Mesh(
                        new THREE.BoxGeometry(1, 1, 1),
                        new THREE.MeshBasicMaterial({ color: 0xff4444, wireframe: true, transparent: true, opacity: 0.8 })
                    );
                    scene.add(box);
                }
                
                const b3 = new THREE.Box3();
                cluster.forEach(p => b3.expandByPoint(p));
                const size = new THREE.Vector3(); b3.getSize(size);
                const center = new THREE.Vector3(); b3.getCenter(center);
                
                box.position.copy(center);
                box.scale.set(size.x || 0.1, size.y || 0.1, size.z || 0.1);
                box.visible = true;
                activeBoxes.push(box);
            });
            document.getElementById('danger-obj-count').textContent = clusters.length;
            
            const alarmHUD = document.getElementById('danger-obj-count');
            if (clusters.length > 0) {
                alarmHUD.classList.add('pulse-alert');
            } else {
                alarmHUD.classList.remove('pulse-alert');
            }
        }
"""
if 'function clearPoints() {' in content:
    content = content.replace('function clearPoints() {', detect_funcs + '\n        function clearPoints() {')

# 4. Refactor addPointsFromScans to collect danger points
if 'let writeIdx = currentPointCount;' in content:
    content = content.replace(
        'let writeIdx = currentPointCount;',
        'let writeIdx = currentPointCount;\n            let currentDangerPoints = [];'
    )

if 'if (isDanger) {' in content:
    content = content.replace(
        'if (isDanger) {',
        'if (isDanger) {\n                        currentDangerPoints.push(new THREE.Vector3(finalX, finalY, finalZ));'
    )

if 'geometry.setDrawRange(0, currentPointCount);' in content:
    content = content.replace(
        'geometry.setDrawRange(0, currentPointCount);',
        'geometry.setDrawRange(0, currentPointCount);\n            if (dangerEnabled) updateObjectBoxes(detectObjects(currentDangerPoints));'
    )

with open(path, 'w', encoding='utf-8') as f:
    f.write(content)
print('SUCCESS')
