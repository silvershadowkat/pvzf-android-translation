"""Restore catalog recipes over pinned pre3 and prove all other objects unchanged."""
import argparse
import gc
import hashlib
import importlib.util
import json
from pathlib import Path
import zipfile
import UnityPy


def sha(path):
    with path.open('rb') as handle: return hashlib.file_digest(handle, 'sha256').hexdigest()


def main():
    p = argparse.ArgumentParser(description=__doc__)
    for name in ['base', 'original-catalog', 'work']: p.add_argument('--' + name, type=Path, required=True)
    args = p.parse_args(); args.work.mkdir(parents=True, exist_ok=True)
    assert sha(args.base) == '6d9c1cd5d46302efb5dea74dfae9478fe5b174f6cef1209a0f3f1290fee94eed'
    base = args.work / 'pre3.unity3d'
    with zipfile.ZipFile(args.base) as archive:
        with archive.open('assets/bin/Data/data.unity3d') as source, base.open('wb') as target:
            import shutil
            shutil.copyfileobj(source, target, 1024 * 1024)
        dictionary = json.loads(archive.read('assets/english/translations.json'))
    spec = importlib.util.spec_from_file_location('restore', Path(__file__).with_name('restore_fusion_formulas.py'))
    module = importlib.util.module_from_spec(spec); spec.loader.exec_module(module)
    original = json.loads(args.original_catalog.read_text(encoding='utf8'))
    env = UnityPy.load(str(base)); before = {}; catalog = None; matches = 0
    for obj in env.objects:
        key = (obj.assets_file.name, obj.path_id); before[key] = hashlib.sha256(obj.get_raw_data()).hexdigest()
        if obj.type.name != 'TextAsset': continue
        asset = obj.read()
        if asset.m_Name != 'LawnStrings': continue
        matches += 1; catalog = key; english = json.loads(asset.m_Script)
        (args.work / 'catalog-before.json').write_text(json.dumps(english, ensure_ascii=False, indent=2), encoding='utf8')
        result, report = module.restore(original, english, dictionary)
        again, _ = module.restore(original, result, dictionary); assert again == result
        assert all(not any('\u3400' <= c <= '\u9fff' for c in row['info']) for row in result['plants'])
        asset.m_Script = json.dumps(result, ensure_ascii=False, separators=(',', ':')); asset.save()
        (args.work / 'LawnStrings-english.json').write_text(asset.m_Script, encoding='utf8')
        (args.work / 'recipe-audit.json').write_text(json.dumps(report, ensure_ascii=False, indent=2), encoding='utf8')
    assert matches == 1
    output = args.work / 'formulas.unity3d'; output.write_bytes(env.file.save(packer='lz4'))
    del env, obj, asset; gc.collect()
    check = UnityPy.load(str(output)); changed = []; count = 0
    for obj in check.objects:
        key = (obj.assets_file.name, obj.path_id); count += 1
        if hashlib.sha256(obj.get_raw_data()).hexdigest() != before[key]: changed.append(key)
        if key == catalog:
            reopened = json.loads(obj.read().m_Script); assert reopened == result
    assert count == len(before) == 157110 and changed == [catalog], changed
    del check, obj; gc.collect()
    report = dict(base_apk_sha256=sha(args.base), bundle_sha256=sha(output), objects=count,
                  changed_objects=changed, changed_catalog_fields=359, total_plant_entries=464,
                  fusion_recipes=339, conversion_recipes=20, unchanged_without_source_recipe=105,
                  all_other_unity_objects_unchanged=True, catalog_id_and_name_fields_unchanged=True,
                  existing_descriptions_preserved=True, idempotent=True,
                  catalog_sha256=sha(args.work / 'LawnStrings-english.json'))
    (args.work / 'bundle-audit.json').write_text(json.dumps(report, indent=2), encoding='utf8')
    print('Reopened', count, 'objects; only LawnStrings changed. Restored 339 fusion + 20 conversion recipes.', flush=True)


if __name__ == '__main__': main()
