"""Port the reviewed 4.2 English face with role-specific 3.0.1 metric preservation.

One shared atlas/one dynamic packer; aliases are static and fall back to the
canonical asset. Original CJK and numeric fallback assets stay intact.
"""
import argparse
import copy
import gc
import hashlib
import json
from pathlib import Path
import struct
import sys
import UnityPy


def digest(path):
    with path.open('rb') as f: return hashlib.file_digest(f, 'sha256').hexdigest()


def main():
    p = argparse.ArgumentParser(description=__doc__)
    for name in ['base-bundle', 'donor-bundle', 'dummy-dlls', 'output', 'report']: p.add_argument('--' + name, type=Path, required=True)
    args = p.parse_args(); root = Path(__file__).resolve().parents[2]; sys.path.insert(0, str(root / 'scripts'))
    from polish_android_ui import make_generator, object_map
    generator = make_generator('2022.3.62f1c1', args.dummy_dlls)
    donor = UnityPy.load(str(args.donor_bundle)); donor.typetree_generator = generator; objects = object_map(donor)
    donor_font = copy.deepcopy(objects['resources.assets', 212351].read_typetree(check_read=False))
    assert donor_font['m_Name'] == 'Dynamic' and donor_font['m_FaceInfo']['m_FamilyName'] == 'PvZ2 Regular'
    donor_atlas = copy.deepcopy(objects['resources.assets', donor_font['m_AtlasTextures'][0]['m_PathID']].read_typetree())
    donor_material = objects['resources.assets', donor_font['material']['m_PathID']].read_typetree()
    donor_ttf = bytes(objects['resources.assets', donor_font['m_SourceFontFile']['m_PathID']].read().m_FontData)
    assert donor_atlas['m_StreamData']['size'] == 0 and len(donor_atlas['image data']) == 4096 * 4096
    assert len(donor_font['m_CharacterTable']) == 703
    del donor, objects; gc.collect()
    env = UnityPy.load(str(args.base_bundle)); env.typetree_generator = generator; objects = object_map(env)
    before = {k: hashlib.sha256(o.get_raw_data()).hexdigest() for k, o in objects.items()}; allowed = set(); changed = []; calibration = {}
    def save(obj, tree):
        obj.save_typetree(tree); allowed.add((obj.assets_file.name, obj.path_id))
    # 138205 is an unused stock Latin-role slot. Reuse it for the twelve direct
    # handwriting references, leaving the actual CJK asset untouched as fallback.
    roles = {138208: 138208, 138210: 138210, 138211: 138211,
             138212: 138212, 138213: 138213, 138205: 138216}
    old = {idx: copy.deepcopy(objects['resources.assets', idx].read_typetree(check_read=False)) for idx in set(roles) | {138216}}
    assert old[138208]['m_Name'] == 'Dynamic' and old[138212]['m_Name'] == 'fzjz SDF 1'
    assert old[138216]['m_Name'] == '汉仪夏日体W SDF' and not old[138216]['m_FallbackFontAssetTable']
    atlas_id = old[138208]['m_AtlasTextures'][0]['m_PathID']; assert atlas_id == 2429
    texture = objects['resources.assets', atlas_id]; atlas_name = texture.read().m_Name
    donor_atlas['m_Name'] = atlas_name; save(texture, donor_atlas)
    font = objects['resources.assets', 4931].read(); assert font.m_Name == 'fzcq'
    font.m_FontData = donor_ttf; font.save(); allowed.add(('resources.assets', 4931))
    retired_atlases = set(); default_materials = set()
    for idx, source_role in roles.items():
        original = old[idx]; metric_source = old[source_role]; face = metric_source['m_FaceInfo']; new = copy.deepcopy(donor_font)
        for key in ['m_GameObject', 'm_Enabled', 'm_Script', 'm_Name', 'hashCode', 'material', 'materialHashCode', 'm_SourceFontFileGUID']:
            new[key] = original[key]
        scale = face['m_Scale'] * face['m_CapLine'] / face['m_PointSize'] / (new['m_FaceInfo']['m_CapLine'] / new['m_FaceInfo']['m_PointSize'])
        new['m_FaceInfo']['m_Scale'] = scale
        # Match visible capitals and preserve existing vertical line/baseline and
        # tab spacing. This is not a raw equal-point-size font replacement.
        for key in ['m_LineHeight', 'm_AscentLine', 'm_DescentLine', 'm_Baseline', 'm_TabWidth']:
            new['m_FaceInfo'][key] = face[key] * face['m_Scale'] / face['m_PointSize'] * new['m_FaceInfo']['m_PointSize'] / scale
        new['m_SourceFontFile'] = {'m_FileID': 0, 'm_PathID': 4931}
        new['m_AtlasTextures'] = [{'m_FileID': 0, 'm_PathID': atlas_id}]
        new['atlas'] = {'m_FileID': 0, 'm_PathID': atlas_id}
        new['m_AtlasTextureIndex'] = 0; new['m_IsMultiAtlasTexturesEnabled'] = 0
        new['m_AtlasPopulationMode'] = 1 if idx == 138208 else 0
        fallbacks = [138216, 138218] if idx == 138208 else [138208]
        new['fallbackFontAssets'] = new['m_FallbackFontAssetTable'] = [{'m_FileID': 0, 'm_PathID': x} for x in fallbacks]
        new['tabSize'] = original['tabSize']
        save(objects['resources.assets', idx], new)
        default_materials.add(original['material']['m_PathID'])
        retired_atlases.update(x['m_PathID'] for x in original['m_AtlasTextures'])
        calibration[idx] = dict(source_role=source_role, scale=scale, old_face=face, new_face=new['m_FaceInfo'])
    # Preserve material color/outline/shader roles while updating atlas-specific
    # SDF parameters. Also cover material presets using the retired font atlases.
    material_changes = []
    donor_floats = dict(donor_material['m_SavedProperties']['m_Floats'])
    for key, obj in objects.items():
        if obj.type.name != 'Material' or key[0] != 'resources.assets': continue
        tree = obj.read_typetree(); selected = obj.path_id in default_materials
        for name, value in tree['m_SavedProperties']['m_TexEnvs']:
            if name == '_MainTex' and value['m_Texture']['m_FileID'] == 0 and value['m_Texture']['m_PathID'] in retired_atlases:
                selected = True
        if not selected: continue
        for name, value in tree['m_SavedProperties']['m_TexEnvs']:
            if name == '_MainTex': value['m_Texture'] = {'m_FileID': 0, 'm_PathID': atlas_id}
        floats = tree['m_SavedProperties']['m_Floats']
        for n, (name, value) in enumerate(floats):
            if name in ['_GradientScale', '_TextureWidth', '_TextureHeight']:
                floats[n] = (name, donor_floats[name])
        save(obj, tree); material_changes.append(obj.path_id)
    # Typography fields retain their existing font-size/autosize/wrapping/rect
    # settings. Nonzero extra spacing is calibrated to the old font scale.
    scripts = {k: o.read().m_ClassName for k, o in objects.items() if o.type.name == 'MonoScript'}; ui_changes = []
    for key, obj in objects.items():
        if obj.type.name != 'MonoBehaviour': continue
        raw = obj.get_raw_data()
        if len(raw) < 28: continue
        fid, sid = struct.unpack_from('<iq', raw, 16); asset = key[0] if not fid else Path(obj.assets_file.externals[fid-1].path).name
        if scripts.get((asset, sid)) not in ['TextMeshProUGUI', 'TextMeshPro']: continue
        tree = obj.read_typetree(check_read=False); font_id = tree['m_fontAsset']['m_PathID']
        if tree['m_fontAsset']['m_FileID'] != 0 or font_id not in set(roles) | {138216}: continue
        previous = copy.deepcopy(tree); effective = 138205 if font_id == 138216 else font_id
        factor = calibration[effective]['scale'] / calibration[effective]['old_face']['m_Scale']
        if font_id == 138216:
            tree['m_fontAsset'] = {'m_FileID': 0, 'm_PathID': effective}
            tree['m_fontSharedMaterial'] = old[effective]['material']
        for spacing in ['m_characterSpacing', 'm_wordSpacing', 'm_lineSpacing', 'm_paragraphSpacing']:
            if tree.get(spacing): tree[spacing] /= factor
        if tree != previous:
            assert all(tree[k] == previous[k] for k in ['m_fontSize', 'm_fontSizeBase', 'm_enableAutoSizing', 'm_fontSizeMin', 'm_fontSizeMax', 'm_enableWordWrapping', 'm_overflowMode'])
            save(obj, tree); ui_changes.append(dict(id=obj.path_id, old_font=font_id, new_font=effective))
    args.output.parent.mkdir(parents=True, exist_ok=True); args.output.write_bytes(env.file.save(packer='lz4'))
    del env, objects, obj, texture; gc.collect()
    check = UnityPy.load(str(args.output)); check.typetree_generator = generator; objects = object_map(check)
    assert len(objects) == len(before) == 157110
    for key, obj in objects.items():
        if hashlib.sha256(obj.get_raw_data()).hexdigest() != before[key]:
            assert key in allowed, ('Unreviewed object changed', key); changed.append(key)
    assert hashlib.sha256(objects['resources.assets', 138216].get_raw_data()).hexdigest() == before['resources.assets', 138216]
    for idx in roles:
        tree = objects['resources.assets', idx].read_typetree(check_read=False)
        assert tree['m_AtlasTextures'] == [{'m_FileID': 0, 'm_PathID': atlas_id}]
        assert tree['m_SourceFontFile'] == {'m_FileID': 0, 'm_PathID': 4931}
        assert len(tree['m_CharacterTable']) == 703
        assert tree['m_FaceInfo']['m_FamilyName'] == 'PvZ2 Regular'
        face = tree['m_FaceInfo']; original = calibration[idx]['old_face']
        for metric in ['m_CapLine', 'm_LineHeight', 'm_AscentLine', 'm_DescentLine', 'm_Baseline', 'm_TabWidth']:
            actual = face[metric] * face['m_Scale'] / face['m_PointSize']; expected = original[metric] * original['m_Scale'] / original['m_PointSize']
            assert abs(actual - expected) < 0.00001, (idx, metric)
        for pointer in [tree['material'], tree['m_SourceFontFile'], *tree['m_AtlasTextures'], *tree['m_FallbackFontAssetTable']]:
            assert pointer['m_FileID'] == 0 and ('resources.assets', pointer['m_PathID']) in objects
    report = dict(base_bundle_sha256=digest(args.base_bundle), donor_bundle_sha256=digest(args.donor_bundle),
                  output_bundle_sha256=digest(args.output), objects=157110, changed_objects=changed,
                  font_roles=calibration, material_objects=material_changes, ui_spacing_or_font_reference_changes=ui_changes,
                  primary_family='PvZ2 Regular', canonical_font=138208, shared_atlas=atlas_id,
                  one_dynamic_packer=True, original_cjk_fallback_preserved=True,
                  font_sizes_autosize_bounds_wrapping_and_rectangles_preserved=True,
                  cap_height_baselines_line_height_and_tab_spacing_preserved=True,
                  new_scene_scan_or_runtime_hook=False, on_device_tested=False)
    args.report.write_text(json.dumps(report, ensure_ascii=False, indent=2), encoding='utf8')
    print('Font bundle reopened:', len(changed), 'reviewed objects; 4.2 face with calibrated 3.0.1 metrics.', flush=True)


if __name__ == '__main__': main()
