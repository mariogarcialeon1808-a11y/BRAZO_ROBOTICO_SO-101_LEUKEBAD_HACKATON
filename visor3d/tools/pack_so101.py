# Uso: python tools/pack_so101.py ../src/so101er/mujoco_modelo .
import sys, json, base64, xml.etree.ElementTree as ET
import numpy as np, trimesh, fast_simplification
src, out = sys.argv[1], sys.argv[2]
root = ET.parse(src + '/so101_new_calib.xml').getroot()
mats = {m.get('name'): [float(x) for x in m.get('rgba').split()] for m in root.iter('material')}
def fl(s, d): return [float(x) for x in (s or d).split()]
def body(b):
    o = {'name': b.get('name'), 'pos': fl(b.get('pos'), '0 0 0'), 'quat': fl(b.get('quat'), '1 0 0 0'), 'geoms': [], 'children': []}
    j = b.find('joint')
    if j is not None: o['joint'] = {'name': j.get('name'), 'axis': fl(j.get('axis'), '0 0 1'), 'range': fl(j.get('range'), '0 0')}
    for g in b.findall('geom'):
        if g.get('class') != 'visual': continue
        o['geoms'].append({'mesh': g.get('mesh'), 'pos': fl(g.get('pos'), '0 0 0'), 'quat': fl(g.get('quat'), '1 0 0 0'), 'dark': mats[g.get('material')][0] < 0.5})
    for c in b.findall('body'): o['children'].append(body(c))
    return o
tree = body(root.find('worldbody').find('body'))
names = set()
def walk(b):
    for g in b['geoms']: names.add(g['mesh'])
    for c in b['children']: walk(c)
walk(tree)
blob = bytearray(); manifest = {}
for n in sorted(names):
    m = trimesh.load(f'{src}/assets/{n}.stl', force='mesh'); m.merge_vertices()
    tgt = 1800 if 'sts3215' in n else 3600
    red = max(0.0, 1 - tgt / len(m.faces))
    v, f = fast_simplification.simplify(m.vertices.astype(np.float32), m.faces.astype(np.int32), target_reduction=red)
    off = len(blob)
    blob += np.asarray(v, np.float32).tobytes()
    ioff = len(blob)
    blob += np.asarray(f, np.uint16).tobytes()
    while len(blob) % 4: blob += b'\0'
    manifest[n] = {'v': [off, len(v)], 'f': [ioff, len(f)]}
    print(n, len(m.faces), '->', len(f))
json.dump({'tree': tree, 'meshes': manifest, 'bin': base64.b64encode(bytes(blob)).decode()}, open(out + '/so101-model.json', 'w'), separators=(',', ':'))
print('bin', len(blob))
