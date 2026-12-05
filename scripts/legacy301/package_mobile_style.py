"""Package the calibrated font bundle and version-badged launcher resources."""
import argparse
import copy
import json
import os
from pathlib import Path
import subprocess
import sys
import zipfile
from package_display_fix import sha, entry_sha


def main():
    p = argparse.ArgumentParser(description=__doc__)
    for name in ['base', 'work', 'sdk', 'jdk', 'secret']: p.add_argument('--' + name, type=Path, required=True)
    p.add_argument('--card-labels', action='store_true', help='Package the Portal-checked label/layout follow-up over the font candidate')
    args = p.parse_args(); root = Path(__file__).resolve().parents[2]; sys.path.insert(0, str(root / 'scripts'))
    from package_apk_payload import is_old_signature, copy_entry
    expected_base = 'd883af140413fda2b922e4835047ef36329c8e3d342a2a9342d32cba9971e5af' if args.card_labels else 'e60a217fcda8476d29d24686b547eeafc7f0ccae30f44aada958c6f6ca044b4d'
    assert sha(args.base) == expected_base
    audit = json.loads((args.work / ('card-layout-audit.json' if args.card_labels else 'font-bundle-audit.json')).read_text()); fit = json.loads((args.work / 'font-fit-audit.json').read_text()); icons = json.loads((args.work / 'icon-audit.json').read_text())
    bundle = args.work / 'mobile-fonts.unity3d'; assert sha(bundle) == audit['output_bundle_sha256']
    assert fit['ui_components_checked'] == 2633 and fit['single_line_caption_width_checks'] == 1757 and fit['new_captions_wider'] == 0
    replacements = {'assets/bin/Data/data.unity3d': bundle}
    if args.card_labels:
        runtime = json.loads((args.work / 'card-runtime-build.json').read_text()); assert not runtime['diagnostics']
        for abi, expected in runtime['native_sha256'].items():
            path = args.work / ('libpvzfenglish-' + abi + '.so'); assert sha(path) == expected
            replacements['lib/' + abi + '/libpvzfenglish.so'] = path
        assert len(replacements) == 3
    else:
        for row in icons['launcher_resources']:
            path = args.work / 'icons' / Path(row['entry']).name; assert sha(path) == row['sha256']; replacements[row['entry']] = path
        assert len(replacements) == 7
    unsigned = args.work / 'style-unsigned.apk'; aligned = args.work / 'style-aligned.apk'; output = args.work / 'PvZ-Fusion-3.0.1-30-prerelease4.apk'
    with zipfile.ZipFile(args.base) as base, zipfile.ZipFile(unsigned, 'w') as out:
        for info in base.infolist():
            if is_old_signature(info.filename): continue
            if info.filename in replacements:
                with out.open(copy.copy(info), 'w') as dst, replacements[info.filename].open('rb') as src:
                    import shutil
                    shutil.copyfileobj(src, dst, 1024 * 1024)
            else: copy_entry(base, out, info)
    bt = args.sdk / 'build-tools/35.0.0'; logs = args.work / 'package-logs'; logs.mkdir(exist_ok=True)
    def run(name, command, env=None):
        with (logs / (name + '.log')).open('w', encoding='utf8') as f:
            r = subprocess.run(list(map(str, command)), stdout=f, stderr=subprocess.STDOUT, env=env, timeout=180)
        assert r.returncode == 0, name
        print(name, 'passed', flush=True)
    run('align', [bt / 'zipalign.exe', '-f', '-P', '16', '4', unsigned, aligned])
    props = {}
    for line in (args.secret / 'signing.properties').read_text(encoding='utf-8-sig').splitlines():
        if '=' in line and not line.startswith('#'):
            k, v = line.split('=', 1); props[k.strip()] = v.strip()
    env = os.environ.copy(); env['PVZF_STORE_PASS'] = props['storepass']; env['PVZF_KEY_PASS'] = props['keypass']
    signer = [args.jdk / 'bin/java.exe', '-XX:ActiveProcessorCount=2', '-Xmx512m', '-jar', bt / 'lib/apksigner.jar']
    run('sign', signer + ['sign', '--ks', args.secret / 'PvZ-Fusion-English-Release.jks', '--ks-key-alias', props['alias'], '--ks-pass', 'env:PVZF_STORE_PASS', '--key-pass', 'env:PVZF_KEY_PASS', '--v1-signing-enabled', 'true', '--v2-signing-enabled', 'true', '--v3-signing-enabled', 'true', '--v4-signing-enabled', 'false', '--out', output, aligned], env)
    del env, props
    run('signature', signer + ['verify', '--verbose', '--print-certs', output]); assert '1f2552cc7dbfbbbee21d2ea7e77edf371a377902cdcb78ba4f3104e387cd7bc6' in (logs / 'signature.log').read_text()
    run('alignment-check', [bt / 'zipalign.exe', '-c', '-P', '16', '4', output]); run('manifest', [bt / 'aapt2.exe', 'dump', 'badging', output])
    text = (logs / 'manifest.log').read_text()
    for value in ["versionCode='3010004'", "name='com.LanPiaoPiao.PlantsVsZombies30'", "application-label:'PlantsVsZombiesRH'"]: assert value in text
    changes = []
    with zipfile.ZipFile(args.base) as base, zipfile.ZipFile(output) as final:
        assert final.testzip() is None and len(final.namelist()) == len(set(final.namelist()))
        names = {n for n in base.namelist() if not is_old_signature(n)}; assert names == {n for n in final.namelist() if not is_old_signature(n)}
        for name in names:
            assert base.getinfo(name).compress_type == final.getinfo(name).compress_type
            if entry_sha(base, name) != entry_sha(final, name): changes.append(name)
        assert set(changes) == set(replacements)
    report = dict(apk=output.name, sha256=sha(output), bytes=output.stat().st_size, base_apk_sha256=sha(args.base),
                  changed_zip_entries=sorted(changes), game_native_dex_metadata_dictionary_music_manifest_unchanged=True,
                  almanac_label_runtime_updated=args.card_labels,
                  fusion_formula_catalog_preserved=True, calibrated_font_family='PvZ2 Regular',
                  on_device_tested=False, signatures=['v1', 'v2', 'v3'], alignment_16kb=True,
                  publication_status='local pre4 candidate, requires Portal layout and launcher checks')
    (args.work / 'BUILD.json').write_text(json.dumps(report, indent=2), encoding='utf8'); print(json.dumps(report, indent=2), flush=True)


if __name__ == '__main__': main()
