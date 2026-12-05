"""Package a catalog-only 3.0.1 pre4 candidate over immutable pre3."""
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
    args = p.parse_args(); root = Path(__file__).resolve().parents[2]; sys.path.insert(0, str(root / 'scripts'))
    from build_performance_candidate import manifest
    from package_apk_payload import copy_entry, is_old_signature
    expected = '6d9c1cd5d46302efb5dea74dfae9478fe5b174f6cef1209a0f3f1290fee94eed'
    assert sha(args.base) == expected
    audit = json.loads((args.work / 'bundle-audit.json').read_text())
    assert audit['base_apk_sha256'] == expected and audit['bundle_sha256'] == sha(args.work / 'formulas.unity3d')
    assert audit['fusion_recipes'] == 339 and audit['conversion_recipes'] == 20 and audit['all_other_unity_objects_unchanged']
    bt = args.sdk / 'build-tools/35.0.0'; logs = args.work / 'logs'; logs.mkdir(exist_ok=True)
    unsigned = args.work / 'unsigned.apk'; aligned = args.work / 'aligned.apk'; output = args.work / 'PvZ-Fusion-3.0.1-30-prerelease4.apk'
    with zipfile.ZipFile(args.base) as base, zipfile.ZipFile(unsigned, 'w') as out:
        for info in base.infolist():
            if is_old_signature(info.filename): continue
            if info.filename == 'AndroidManifest.xml':
                out.writestr(copy.copy(info), manifest(base.read(info.filename), 'com.LanPiaoPiao.PlantsVsZombies30', 3010004, '3.0.1-30-pre4'))
            elif info.filename == 'assets/bin/Data/data.unity3d':
                with out.open(copy.copy(info), 'w') as dst, (args.work / 'formulas.unity3d').open('rb') as src:
                    import shutil
                    shutil.copyfileobj(src, dst, 1024 * 1024)
            else: copy_entry(base, out, info)
    def run(name, command, env=None):
        with (logs / (name + '.log')).open('w', encoding='utf8') as f:
            result = subprocess.run(list(map(str, command)), stdout=f, stderr=subprocess.STDOUT, env=env, timeout=180)
        assert result.returncode == 0, name
        print(name, 'passed', flush=True)
    run('zipalign', [bt / 'zipalign.exe', '-f', '-P', '16', '4', unsigned, aligned])
    props = {}
    for line in (args.secret / 'signing.properties').read_text(encoding='utf-8-sig').splitlines():
        if '=' in line and not line.startswith('#'):
            key, value = line.split('=', 1); props[key.strip()] = value.strip()
    env = os.environ.copy(); env['PVZF_STORE_PASS'] = props['storepass']; env['PVZF_KEY_PASS'] = props['keypass']
    signer = [args.jdk / 'bin/java.exe', '-XX:ActiveProcessorCount=2', '-Xmx512m', '-jar', bt / 'lib/apksigner.jar']
    run('sign', signer + ['sign', '--ks', args.secret / 'PvZ-Fusion-English-Release.jks', '--ks-key-alias', props['alias'],
        '--ks-pass', 'env:PVZF_STORE_PASS', '--key-pass', 'env:PVZF_KEY_PASS', '--v1-signing-enabled', 'true',
        '--v2-signing-enabled', 'true', '--v3-signing-enabled', 'true', '--v4-signing-enabled', 'false', '--out', output, aligned], env)
    del env, props
    run('signature', signer + ['verify', '--verbose', '--print-certs', output])
    assert '1f2552cc7dbfbbbee21d2ea7e77edf371a377902cdcb78ba4f3104e387cd7bc6' in (logs / 'signature.log').read_text()
    run('alignment', [bt / 'zipalign.exe', '-c', '-P', '16', '4', output])
    run('manifest', [bt / 'aapt2.exe', 'dump', 'badging', output])
    text = (logs / 'manifest.log').read_text()
    for value in ["versionCode='3010004'", "name='com.LanPiaoPiao.PlantsVsZombies30'", "application-label:'PlantsVsZombiesRH'"]: assert value in text
    changed = []
    with zipfile.ZipFile(args.base) as base, zipfile.ZipFile(output) as final:
        assert final.testzip() is None and len(final.namelist()) == len(set(final.namelist()))
        names = {n for n in base.namelist() if not is_old_signature(n)}
        assert names == {n for n in final.namelist() if not is_old_signature(n)}
        for name in sorted(names):
            assert base.getinfo(name).compress_type == final.getinfo(name).compress_type
            if entry_sha(base, name) != entry_sha(final, name): changed.append(name)
        assert set(changed) == {'assets/bin/Data/data.unity3d', 'AndroidManifest.xml'}
    report = dict(apk=output.name, sha256=sha(output), bytes=output.stat().st_size, base_apk_sha256=expected,
                  version_code=3010004, changed_zip_entries=changed, bundle=audit,
                  native_dex_metadata_dictionary_and_audio_resource_unchanged=True,
                  signatures=['v1', 'v2', 'v3'], alignment_16kb=True,
                  on_device_tested=False, publication_status='local candidate, waiting for Portal layout checks')
    (args.work / 'BUILD.json').write_text(json.dumps(report, indent=2), encoding='utf8')
    print('Signed local candidate:', report['sha256'], flush=True)


if __name__ == '__main__': main()
