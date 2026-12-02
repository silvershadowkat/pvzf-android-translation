"""Build a guarded pre5 update over its matching immutable public pre4 APK.

Retain original game code, original DEX, audio and recognition assets. Rebuild the display bridge DEX. Never publish or install.
"""
import argparse
import hashlib
import json
import os
import shutil
import subprocess
import zipfile
from pathlib import Path

from build_performance_candidate import loaded_sections, manifest
from package_apk_payload import copy_entry, is_old_signature
from protected_metadata import verify_metadata

ROOT = Path(__file__).resolve().parents[1]
BASES = {
    'EN': ('08f61fcbe21ddae7496f362914affaa32ba6d459582b324f502ab895732f1e79', 4200109),
    'ENAI': ('560d0509ae0493f6abeb8aa20253d60d6b2157b8867c63d389415cc735a4658c', 4200110),
}
CERT = '1f2552cc7dbfbbbee21d2ea7e77edf371a377902cdcb78ba4f3104e387cd7bc6'
META = 'assets/bin/Data/Managed/Metadata/global-metadata.dat'


def sha(path):
    with Path(path).open('rb') as stream:
        return hashlib.file_digest(stream, 'sha256').hexdigest()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--edition', choices=BASES, required=True)
    for name in ('base', 'stage', 'work', 'output', 'sdk', 'jdk', 'dobby', 'secret'):
        parser.add_argument('--' + name, type=Path, required=True)
    parser.add_argument('--ort-jar', type=Path)
    parser.add_argument('--ort-aar', type=Path)
    parser.add_argument('--sevenzip', type=Path, help='Optional faster ZIP update; all entry bytes are verified afterward')
    args = parser.parse_args()
    for name in ('base', 'stage', 'work', 'output', 'sdk', 'jdk', 'dobby', 'secret', 'sevenzip', 'ort-jar', 'ort-aar'):
        value = getattr(args, name.replace('-', '_'))
        if value is not None:
            setattr(args, name.replace('-', '_'), value.resolve())
    args.work.mkdir(parents=True, exist_ok=True)
    args.output.parent.mkdir(parents=True, exist_ok=True)
    expected_base, version = BASES[args.edition]
    assert sha(args.base) == expected_base, 'Unreviewed source APK'
    stage = json.loads((args.stage / 'stage-report.json').read_text('utf8'))
    assert stage['source_apk_sha256'] == expected_base
    assert sha(args.stage / 'translations.json') == stage['dictionary_sha256']
    assert sha(args.stage / 'metadata.dat') == stage['metadata_sha256']
    package = 'com.LanPiaoPiao.PlantsVsZombies' + args.edition
    name = '4.2-English-pre5' + ('-ENAI' if args.edition == 'ENAI' else '')
    bt = args.sdk / 'build-tools/35.0.0'
    ndk = args.sdk / 'ndk/25.2.9519653'
    cmake = args.sdk / 'cmake/3.22.1/bin/cmake.exe'

    def run(label, command, timeout=180, env=None, cwd=None):
        with (args.work / (label + '.log')).open('w', encoding='utf8') as log:
            result = subprocess.run(list(map(str, command)), stdout=log, stderr=subprocess.STDOUT,
                                    timeout=timeout, env=env, cwd=cwd)
        if result.returncode:
            raise RuntimeError(label + ' failed; inspect its build log')
        print(label + ' passed', flush=True)

    replacements = {
        'assets/english/translations.json': args.stage / 'translations.json',
    }
    with zipfile.ZipFile(args.base) as base:
        protection = verify_metadata(base.read(META), (args.stage / 'metadata.dat').read_bytes())
        if sha(args.stage / 'metadata.dat') != hashlib.sha256(base.read(META)).hexdigest():
            replacements[META] = args.stage / 'metadata.dat'
        managed = json.loads(base.read('assets/english/manifest.json'))
    managed['revision'] = name
    managed['metadata_sha256'] = sha(args.stage / 'metadata.dat')
    managed['files']['translations.json'] = sha(replacements['assets/english/translations.json'])
    managed_path = args.work / 'manifest.json'
    managed_path.write_text(json.dumps(managed, ensure_ascii=False, separators=(',', ':')), 'utf8')
    replacements['assets/english/manifest.json'] = managed_path

    java = ROOT / 'runtime/java/com/silvershadow/pvzf'
    sources = [java / (n + '.java') for n in ('EnglishActivity', 'EnglishApplication',
        'ProcessStartGate', 'ManagedFiles', 'BoundedTextCache', 'RegexPrefix', 'PlantbrushTranslations')]
    android = args.sdk / 'platforms/android-35/android.jar'
    cp = [android]
    ai = args.edition == 'ENAI'
    if ai:
        assert args.ort_aar and args.ort_jar
        assert sha(args.ort_aar) == '67397e4a970e75617f765d2015ceaf911917e1d822276cfb5792744e8085cbce'
        with zipfile.ZipFile(args.ort_aar) as aar:
            assert hashlib.sha256(aar.read('classes.jar')).hexdigest() == sha(args.ort_jar)
        wrapper = (java / 'EnglishActivity.java').read_text('utf8')
        needle = '            loadTranslations();'
        assert wrapper.count(needle) == 1
        wrapper = wrapper.replace(needle, needle + '\n            PlantbrushBridge.init(context);')
        needle = '    private static native void startRuntime(boolean blooms);'
        assert wrapper.count(needle) == 1
        wrapper = wrapper.replace(needle, needle + '\n    public static int requestPlantbrush(){return PlantbrushBridge.request();}\n    public static int plantbrushStatus(){return PlantbrushBridge.status();}\n    public static void leavePlantbrush(){PlantbrushBridge.leave();}')
        wrapper_path = args.work / 'EnglishActivity.java'
        wrapper_path.write_text(wrapper, 'utf8')
        sources[0] = wrapper_path
        sources += [java / 'PlantbrushBridge.java', *sorted((ROOT / 'runtime/plantbrush/java').rglob('*.java'))]
        cp.append(args.ort_jar)
    fingerprint = hashlib.sha256(b''.join(p.read_bytes() for p in sources)).hexdigest()
    classes = args.work / ('classes-' + fingerprint[:16])
    dex = args.work / ('dex-' + fingerprint[:16])
    classes.mkdir(exist_ok=True); dex.mkdir(exist_ok=True)
    run('javac', [args.jdk / 'bin/javac.exe', '-encoding', 'UTF-8', '-source', '8', '-target', '8',
        '-cp', os.pathsep.join(map(str, cp)), '-d', classes, *sources], 90)
    run('d8', [args.jdk / 'bin/java.exe', '-XX:ActiveProcessorCount=2', '-Xmx512m', '-cp', bt / 'lib/d8.jar',
        'com.android.tools.r8.D8', '--release', '--min-api', '26', '--lib', android, '--output', dex,
        *sorted(classes.rglob('*.class')), *([args.ort_jar] if ai else [])], 120)
    assert not (dex / 'classes2.dex').exists()
    replacements['classes2.dex'] = dex / 'classes.dex'
    native = {}
    for abi in ('arm64-v8a', 'armeabi-v7a'):
        build = args.work / ('native-' + abi)
        run('configure-' + abi, [cmake, '-S', ROOT / 'runtime', '-B', build, '-G', 'Ninja',
            '-DCMAKE_MAKE_PROGRAM=' + str(args.sdk / 'cmake/3.22.1/bin/ninja.exe'),
            '-DCMAKE_TOOLCHAIN_FILE=' + str(ndk / 'build/cmake/android.toolchain.cmake'),
            '-DANDROID_ABI=' + abi, '-DANDROID_PLATFORM=android-22', '-DCMAKE_BUILD_TYPE=Release',
            '-DANDROID_STL=c++_static', '-DDOBBY_SOURCE=' + str(args.dobby), '-DPVZF_GAME_42=ON',
            '-DPVZF_LOCAL_PLANTBRUSH=' + ('ON' if args.edition == 'ENAI' else 'OFF'),
            '-DPVZF_MUSIC_DIAGNOSTICS=OFF',
            '-DCMAKE_CXX_FLAGS=-Wunused-function -Wunused-variable -Wuninitialized -Wreturn-type -Wnull-dereference'])
        run('compile-' + abi, [cmake, '--build', build, '--target', 'pvzfenglish', '--parallel', '2'], 240)
        library = build / 'libpvzfenglish.so'
        stripped = build / 'stripped.so'
        run('strip-' + abi, [ndk / 'toolchains/llvm/prebuilt/windows-x86_64/bin/llvm-strip.exe',
                            '--strip-unneeded', '-o', stripped, library])
        assert loaded_sections(library) == loaded_sections(stripped)
        assert b'UI_DIAG' not in stripped.read_bytes() and b'PrivateCheats' not in stripped.read_bytes()
        replacements['lib/' + abi + '/libpvzfenglish.so'] = stripped
        native[abi] = sha(stripped)

    manifest_path = args.work / 'AndroidManifest.xml'
    with zipfile.ZipFile(args.base) as base:
        manifest_path.write_bytes(manifest(base.read('AndroidManifest.xml'), package, version, name))
    replacements['AndroidManifest.xml'] = manifest_path
    unsigned = args.work / 'unsigned.apk'
    if args.sevenzip:
        shutil.copyfile(args.base, unsigned)
        with zipfile.ZipFile(args.base) as base:
            signatures = [n for n in base.namelist() if is_old_signature(n)]
            run('remove-signatures', [args.sevenzip, 'd', '-tzip', '-y', unsigned, *signatures])
            payload = args.work / 'zip-payload'
            for key, source in replacements.items():
                destination = payload / key
                destination.parent.mkdir(parents=True, exist_ok=True)
                shutil.copyfile(source, destination)
            for compression in (zipfile.ZIP_STORED, zipfile.ZIP_DEFLATED):
                names = [n for n in replacements if base.getinfo(n).compress_type == compression]
                run('update-' + str(compression), [args.sevenzip, 'u', '-tzip', '-y',
                    '-mx=' + ('0' if compression == zipfile.ZIP_STORED else '3'), unsigned, *names], cwd=payload)
    else:
        with zipfile.ZipFile(args.base) as base, zipfile.ZipFile(unsigned, 'w', compresslevel=3) as target:
            for info in base.infolist():
                if is_old_signature(info.filename):
                    continue
                if info.filename in replacements:
                    target.write(replacements[info.filename], info.filename, compress_type=info.compress_type)
                else:
                    copy_entry(base, target, info)
    aligned = args.work / 'aligned.apk'
    run('align', [bt / 'zipalign.exe', '-f', '-P', '16', '4', unsigned, aligned])
    properties = {}
    for line in (args.secret / 'signing.properties').read_text('utf-8-sig').splitlines():
        if '=' in line and not line.startswith('#'):
            key, value = line.split('=', 1)
            properties[key.strip()] = value.strip()
    environment = os.environ.copy()
    environment['PVZF_STORE_PASS'] = properties['storepass']
    environment['PVZF_KEY_PASS'] = properties['keypass']
    signer = [args.jdk / 'bin/java.exe', '-XX:ActiveProcessorCount=2', '-Xmx512m', '-jar', bt / 'lib/apksigner.jar']
    run('sign', signer + ['sign', '--ks', args.secret / 'PvZ-Fusion-English-Release.jks',
        '--ks-key-alias', properties['alias'], '--ks-pass', 'env:PVZF_STORE_PASS', '--key-pass', 'env:PVZF_KEY_PASS',
        '--v1-signing-enabled', 'true', '--v2-signing-enabled', 'true', '--v3-signing-enabled', 'true',
        '--v4-signing-enabled', 'false', '--out', args.output, aligned], env=environment)
    del properties, environment
    run('signature', signer + ['verify', '--verbose', '--print-certs', args.output])
    assert CERT in (args.work / 'signature.log').read_text('utf8')
    run('alignment', [bt / 'zipalign.exe', '-c', '-P', '16', '4', args.output])
    run('badging', [bt / 'aapt2.exe', 'dump', 'badging', args.output])
    changed = []
    with zipfile.ZipFile(args.base) as base, zipfile.ZipFile(args.output) as final:
        names = {n for n in base.namelist() if not is_old_signature(n)}
        assert names == {n for n in final.namelist() if not is_old_signature(n)}
        assert len(final.namelist()) == len(set(final.namelist()))
        for key in names:
            assert base.getinfo(key).compress_type == final.getinfo(key).compress_type
            with base.open(key) as stream:
                before = hashlib.file_digest(stream, 'sha256').digest()
            with final.open(key) as stream:
                after = hashlib.file_digest(stream, 'sha256').digest()
            if before != after:
                changed.append(key)
    assert set(changed) == set(replacements)
    report = dict(file=args.output.name, sha256=sha(args.output), bytes=args.output.stat().st_size,
        base_sha256=expected_base, package=package, version_code=version, version_name=name,
        changed_entries=sorted(changed), all_other_entries_identical=True, compression_preserved=True,
        native_sha256=native, protected_metadata=protection, certificate_sha256=CERT,
        runtime_source_sha256=sha(ROOT / 'runtime/english.cpp'), java_source_fingerprint=fingerprint,
        dictionary_sha256=stage['dictionary_sha256'], blooms_commit=stage['blooms_commit'])
    (args.work / 'build.json').write_text(json.dumps(report, indent=2) + '\n', 'utf8')
    print(json.dumps({k: report[k] for k in ('file', 'sha256', 'bytes', 'version_code')}), flush=True)


if __name__ == '__main__':
    main()
