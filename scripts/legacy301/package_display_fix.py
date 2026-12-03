"""Package a dictionary-only 3.0.1 candidate over immutable Blooms-music pre2."""
import argparse
import copy
import hashlib
import json
import os
from pathlib import Path
import subprocess
import sys
import zipfile


def sha(path):
    with Path(path).open('rb') as handle:
        return hashlib.file_digest(handle, 'sha256').hexdigest()


def entry_sha(archive, name):
    with archive.open(name) as handle:
        return hashlib.file_digest(handle, 'sha256').hexdigest()


def main():
    p = argparse.ArgumentParser(description=__doc__)
    for name in ['base', 'dictionary', 'census', 'composition-audit', 'work', 'sdk', 'jdk', 'secret']:
        p.add_argument('--' + name, type=Path, required=True)
    args = p.parse_args(); args.work.mkdir(parents=True, exist_ok=True)
    root = Path(__file__).resolve().parents[2]; sys.path.insert(0, str(root / 'scripts'))
    from build_performance_candidate import manifest
    from package_apk_payload import is_old_signature, copy_entry
    assert sha(args.base) == '134a3b6adf028901eb4e6581dcf06f6abd7817bf5516010378ffdd6ebc27949c'
    for path in [args.census, args.composition_audit]:
        audit = json.loads(path.read_text(encoding='utf8'))
        assert audit['dictionary_sha256'] == sha(args.dictionary), 'Stale dictionary audit'
    census = json.loads(args.census.read_text(encoding='utf8'))
    composition = json.loads(args.composition_audit.read_text(encoding='utf8'))
    assert census['occurrences'] >= 6866 and census['remaining_ui_fields'] == 0
    assert census['regression_fixtures'] >= 66
    assert composition['fixtures'] >= 203 and not composition['failures']
    assert composition['source_metadata_boundary_fragments'] >= 41
    bt = args.sdk / 'build-tools/35.0.0'; logs = args.work / 'logs'; logs.mkdir(exist_ok=True)
    with zipfile.ZipFile(args.base) as base:
        memory = {'assets/english/translations.json': args.dictionary.read_bytes(),
                  'AndroidManifest.xml': manifest(base.read('AndroidManifest.xml'), 'com.LanPiaoPiao.PlantsVsZombies30',
                                                  3010003, '3.0.1-30-pre3')}
        data = json.loads(memory['assets/english/translations.json'])
        assert all(not any('\u3400' <= c <= '\u9fff' for c in v) for v in data['exact'].values())
        with zipfile.ZipFile(args.work / 'unsigned.apk', 'w', allowZip64=False) as out:
            for info in base.infolist():
                if is_old_signature(info.filename): continue
                if info.filename in memory: out.writestr(copy.copy(info), memory[info.filename])
                else: copy_entry(base, out, info)

    def run(name, command, env=None):
        with (logs / (name + '.log')).open('w', encoding='utf8') as handle:
            result = subprocess.run(list(map(str, command)), stdout=handle, stderr=subprocess.STDOUT, env=env, timeout=180)
        assert result.returncode == 0, name
        print(name, 'passed', flush=True)

    aligned = args.work / 'aligned.apk'; output = args.work / 'PvZ-Fusion-3.0.1-30-prerelease3.apk'
    run('zipalign', [bt / 'zipalign.exe', '-f', '-P', '16', '4', args.work / 'unsigned.apk', aligned])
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
    for value in ["versionCode='3010003'", "name='com.LanPiaoPiao.PlantsVsZombies30'", "application-label:'PlantsVsZombiesRH'"]:
        assert value in text
    changed = []
    with zipfile.ZipFile(args.base) as base, zipfile.ZipFile(output) as final:
        assert final.testzip() is None
        names = [i for i in base.namelist() if not is_old_signature(i)]
        assert set(names) == {i for i in final.namelist() if not is_old_signature(i)}
        assert len(final.namelist()) == len(set(final.namelist()))
        for name in names:
            assert base.getinfo(name).compress_type == final.getinfo(name).compress_type
            if entry_sha(base, name) != entry_sha(final, name): changed.append(name)
        assert set(changed) == set(memory)
    report = dict(apk=output.name, sha256=sha(output), bytes=output.stat().st_size,
                  base_sha256=sha(args.base), dictionary_sha256=sha(args.dictionary),
                  changed_zip_entries=changed, native_dex_metadata_assets_audio_unchanged=True,
                  runtime_hooks_added=0, package='com.LanPiaoPiao.PlantsVsZombies30', version_code=3010003,
                  signature_schemes=['v1', 'v2', 'v3'], zip_and_16kb_alignment_pass=True)
    (args.work / 'BUILD.json').write_text(json.dumps(report, indent=2), encoding='utf8')
    print(json.dumps(report, indent=2))


if __name__ == '__main__': main()
