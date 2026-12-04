import re, base64, os

base = os.path.dirname(os.path.abspath(__file__)) + os.sep
s = open(base + 'et5_v3_dev.html', encoding='utf-8').read()
libs = [
    ('src-three', 'assets/three.module.js'),
    ('src-bgu', 'assets/addons/utils/BufferGeometryUtils.js'),
    ('src-orbit', 'assets/addons/controls/OrbitControls.js'),
    ('src-room', 'assets/addons/environments/RoomEnvironment.js'),
    ('src-gltf', 'assets/addons/loaders/GLTFLoader.js'),
    ('src-meshopt', 'assets/addons/libs/meshopt_decoder.module.js'),
]
blocks = ''
for k, f in libs:
    txt = open(base + f, encoding='utf-8').read()
    assert '</script' not in txt and '<!--' not in txt, k
    blocks += '<script type="text/plain" id="%s">\n%s\n</script>\n' % (k, txt)

b64 = base64.b64encode(open(base + 'model/cayenne2020.glb', 'rb').read()).decode('ascii')
blocks += '<script>window.__MODEL_B64="%s";</script>\n\n' % b64

# 手册全文索引（gzip+base64）：把 dev 里的外链标签换成内联脚本
idx_path = base + 'assets/pdfindex.js'
if os.path.exists(idx_path) and 'id="src-pdfindex"' in s:
    idx = open(idx_path, encoding='ascii').read().strip()
    assert '</script' not in idx
    s = re.sub(r'<script src="\./assets/pdfindex\.js" id="src-pdfindex"></script>',
               '<script id="pdfindex-inline">\n%s\n</script>' % idx, s, count=1)
    blocks += ''

s = re.sub(r'<script type="importmap">.*?</script>\n', '', s, flags=re.S)
old = """import * as THREE from 'three';
import { OrbitControls } from 'three/addons/controls/OrbitControls.js';
import { GLTFLoader } from 'three/addons/loaders/GLTFLoader.js';
import { RoomEnvironment } from 'three/addons/environments/RoomEnvironment.js';
import { MeshoptDecoder } from 'three/addons/libs/meshopt_decoder.module.js';"""
new = r"""const __blobURL = (src)=>URL.createObjectURL(new Blob([src], {type:'text/javascript'}));
const __threeURL = __blobURL(document.getElementById('src-three').textContent);
const THREE = await import(__threeURL);
const __rw = src => src.replace(/from\s*['"]three['"]/g, `from '${__threeURL}'`);
const __bguURL = __blobURL(__rw(document.getElementById('src-bgu').textContent));
const __orbitSrc = __rw(document.getElementById('src-orbit').textContent);
const { OrbitControls } = await import(__blobURL(__orbitSrc));
const { RoomEnvironment } = await import(__blobURL(__rw(document.getElementById('src-room').textContent)));
const __gltfSrc = __rw(document.getElementById('src-gltf').textContent)
  .replace(/from\s*['"]\.\.\/utils\/BufferGeometryUtils\.js['"]/g, `from '${__bguURL}'`);
const { GLTFLoader } = await import(__blobURL(__gltfSrc));
const { MeshoptDecoder } = await import(__blobURL(document.getElementById('src-meshopt').textContent));
const { mergeGeometries } = await import(__bguURL);"""
assert old in s
s = s.replace(old, new)
s = s.replace("import { mergeGeometries } from 'three/addons/utils/BufferGeometryUtils.js';\n", '')
s = s.replace('<script type="module">', blocks + '<script type="module">', 1)
open(base + 'et5_v3.html', 'w', encoding='utf-8').write(s)
print('packed', len(s), 'bgu-rw:', 'BufferGeometryUtils' in s, 'pdfindex:', 'pdfindex-inline' in s)
