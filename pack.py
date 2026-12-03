import re, io
base='/home/user/Doubao/chats/38458086825219074/et5/'
s=open(base+'et5_dev.html',encoding='utf-8').read()
three=open(base+'assets/three.module.js',encoding='utf-8').read()
orbit=open(base+'assets/addons/controls/OrbitControls.js',encoding='utf-8').read()
room=open(base+'assets/addons/environments/RoomEnvironment.js',encoding='utf-8').read()
s=re.sub(r'<script type="importmap">.*?</script>\n','',s,flags=re.S)
blocks=('<script type="text/plain" id="src-three">\n'+three+'\n</script>\n'
        '<script type="text/plain" id="src-orbit">\n'+orbit+'\n</script>\n'
        '<script type="text/plain" id="src-room">\n'+room+'\n</script>\n\n')
old="""import * as THREE from 'three';
import { OrbitControls } from 'three/addons/controls/OrbitControls.js';
import { RoomEnvironment } from 'three/addons/environments/RoomEnvironment.js';"""
new="""const __blobURL = (src)=>URL.createObjectURL(new Blob([src], {type:'text/javascript'}));
const __threeURL = __blobURL(document.getElementById('src-three').textContent);
const THREE = await import(__threeURL);
const __rewrite = src => src.replace(/from\\s*['"]three['"]/g, `from '${__threeURL}'`);
const { OrbitControls } = await import(__blobURL(__rewrite(document.getElementById('src-orbit').textContent)));
const { RoomEnvironment } = await import(__blobURL(__rewrite(document.getElementById('src-room').textContent)));"""
assert old in s, 'import block not found'
s=s.replace(old,new)
s=s.replace('<script type="module">', blocks+'<script type="module">',1)
open(base+'et5.html','w',encoding='utf-8').write(s)
print('packed', len(s))
