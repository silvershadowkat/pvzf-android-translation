"""Compare actual serialized captions/geometry and font metrics before/after."""
import argparse
import gc
import json
from pathlib import Path
import re
import struct
import sys
import UnityPy


def main():
    p = argparse.ArgumentParser(description=__doc__)
    for name in ['base-bundle', 'modified-bundle', 'dummy-dlls', 'report']: p.add_argument('--' + name, type=Path, required=True)
    args = p.parse_args(); root = Path(__file__).resolve().parents[2]; sys.path.insert(0, str(root / 'scripts'))
    from polish_android_ui import make_generator, object_map
    generator = make_generator('2022.3.62f1c1', args.dummy_dlls)
    ids = [138205, 138206, 138208, 138210, 138211, 138212, 138213, 138216, 138217, 138218]
    env = UnityPy.load(str(args.base_bundle)); env.typetree_generator = generator; objects = object_map(env)
    oldfonts = {idx: objects['resources.assets', idx].read_typetree(check_read=False) for idx in ids}
    scripts = {k: o.read().m_ClassName for k, o in objects.items() if o.type.name == 'MonoScript'}
    settings = ['m_fontSize', 'm_fontSizeBase', 'm_enableAutoSizing', 'm_fontSizeMin', 'm_fontSizeMax',
                'm_enableWordWrapping', 'm_overflowMode', 'm_margin', 'm_text', 'm_isOrthographic']
    rows = []
    for key, obj in objects.items():
        if obj.type.name != 'MonoBehaviour': continue
        raw = obj.get_raw_data()
        if len(raw) < 28: continue
        fid, sid = struct.unpack_from('<iq', raw, 16); asset = key[0] if not fid else Path(obj.assets_file.externals[fid-1].path).name
        if scripts.get((asset, sid)) not in ['TextMeshProUGUI', 'TextMeshPro']: continue
        tree = obj.read_typetree(check_read=False); font = tree['m_fontAsset']['m_PathID']
        if font not in ids: continue
        rows.append((key, font, {k: tree.get(k) for k in settings}))
    del env, objects, obj; gc.collect()
    env = UnityPy.load(str(args.modified_bundle)); env.typetree_generator = generator; objects = object_map(env)
    newfonts = {idx: objects['resources.assets', idx].read_typetree(check_read=False) for idx in ids}
    def metrics(tree):
        glyphs = {g['m_Index']: g for g in tree['m_GlyphTable']}
        return {c['m_Unicode']: (glyphs[c['m_GlyphIndex']]['m_Metrics']['m_HorizontalAdvance'] * glyphs[c['m_GlyphIndex']]['m_Scale'] * c['m_Scale']) for c in tree['m_CharacterTable']}
    samples = []
    for key, old_id, original in rows:
        tree = objects[key].read_typetree(check_read=False); target = 138205 if old_id == 138216 else old_id
        assert tree['m_fontAsset']['m_PathID'] == target
        assert all(tree.get(k) == v for k, v in original.items()), key
        old, new = oldfonts[old_id], newfonts[target]; a, b = metrics(old), metrics(new)
        text = re.sub('<[^>]+>', '', original['m_text'])
        if not text or len(text) > 100 or '\n' in text or not re.fullmatch('[\x20-\x7e]+', text) or not all(ord(c) in a and ord(c) in b for c in text): continue
        width = lambda values, face: sum(values[ord(c)] for c in text) * face['m_Scale'] / face['m_PointSize']
        before, after = width(a, old['m_FaceInfo']), width(b, new['m_FaceInfo'])
        ratio = after / before if before else 1
        assert ratio <= 1.000001, (key, text, ratio)
        samples.append(dict(file=key[0], id=key[1], text=text, width_ratio=ratio))
    assert len(rows) == 2633 and len(samples) == 1757
    graph = {idx: [v['m_PathID'] for v in t.get('m_FallbackFontAssetTable', []) if v['m_PathID']] for idx, t in newfonts.items()}
    def visit(idx, path):
        assert idx not in path, ('Fallback cycle', path, idx)
        for child in graph.get(idx, []): visit(child, path + [idx])
    for idx in graph: visit(idx, [])
    modified = [138205, 138208, 138210, 138211, 138212, 138213]
    assert sum(newfonts[i]['m_AtlasPopulationMode'] == 1 for i in modified) == 1
    for idx in modified:
        tree = newfonts[idx]
        assert tree['m_AtlasTextures'] == [{'m_FileID': 0, 'm_PathID': 2429}]
        material = objects['resources.assets', tree['material']['m_PathID']].read_typetree()
        assert next(v['m_Texture'] for name, v in material['m_SavedProperties']['m_TexEnvs'] if name == '_MainTex') == {'m_FileID': 0, 'm_PathID': 2429}
    report = dict(ui_components_checked=len(rows), single_line_caption_width_checks=len(samples), new_captions_wider=0,
                  font_size_autosize_wrap_bounds_unchanged=True, fallback_graph_acyclic=True, shared_atlas_one_dynamic_writer=True,
                  on_device_tested=False, limitations='Long, rich and runtime-filled displays still need actual TMP rendering and Portal pagination checks.', samples=samples)
    args.report.write_text(json.dumps(report, indent=2), encoding='utf8')
    print('Checked', len(rows), 'text components and', len(samples), 'caption widths; no wider captions.', flush=True)


if __name__ == '__main__': main()
