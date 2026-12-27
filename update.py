"""Check stable releases, upgrade installed copies or restore an earlier backup."""
import argparse
import hashlib
import io
import json
import re
import shutil
import subprocess
from urllib.error import HTTPError
import zipfile
from urllib.request import urlopen
from sync import NAME, ROOTS, SOURCE, STATE, digest, install, scan, target_for

REPO = 'VTOAI/' + NAME
LIMIT = 8 * 1024 * 1024
VERSION = (SOURCE.parent / 'VERSION').read_text().strip()


def number(value):
    if not re.fullmatch(r'[0-9]+\.[0-9]+(?:\.[0-9]+)?', value):
        raise SystemExit('Invalid version: ' + value)
    return tuple(map(int, value.split('.'))) + (0,) * (2 - value.count('.'))


def version(files):
    match = re.search(r'^# 产品设计实战导师 V([0-9.]+)\s*$',
                      files.get('SKILL.md', b'').decode(), re.M)
    if not match:
        raise SystemExit('Unknown installed version')
    number(match[1])
    return match[1]


def fetch(url):
    try:
        with urlopen(url, timeout=25) as response:
            data = response.read(LIMIT + 1)
    except HTTPError as error:
        prefix = f'https://api.github.com/repos/{REPO}/releases/'
        if error.code not in (403, 429) or not url.startswith(prefix) or not shutil.which('gh'):
            raise
        result = subprocess.run(['gh','api','--hostname','github.com',url.removeprefix('https://api.github.com/')],
                                stdout=subprocess.PIPE, timeout=30)
        if result.returncode:
            raise SystemExit('Release metadata unavailable')
        data = result.stdout
    if len(data) > LIMIT:
        raise SystemExit('Download too large')
    return data


def release_files(release, value):
    name = f'{NAME}-v{value}.zip'
    asset = next((a for a in release['assets'] if a['name'] == name), None)
    if not asset or not asset.get('digest'):
        raise SystemExit('Missing release archive or digest')
    data = fetch(f'https://github.com/{REPO}/releases/download/v{value}/{name}')
    if 'sha256:' + hashlib.sha256(data).hexdigest() != asset['digest']:
        raise SystemExit('Archive checksum mismatch')
    prefix = f'mentor-v{value}/'
    with zipfile.ZipFile(io.BytesIO(data)) as archive:
        if sum(i.file_size for i in archive.infolist()) > LIMIT:
            raise SystemExit('Archive too large')
        if len(set(archive.namelist())) != len(archive.namelist()):
            raise SystemExit('Duplicate archive entries')
        if archive.read(prefix+'VERSION').decode().strip() != value:
            raise SystemExit('Release version mismatch')
        folder = prefix + NAME + '/'
        return {k[len(folder):]: archive.read(k) for k in archive.namelist()
                if k.startswith(folder) and not k.endswith('/')}


def validate(files, value):
    if version(files) != value or not scan(SOURCE).keys() <= files.keys():
        raise SystemExit('Incomplete or inconsistent skill')
    for k in files:
        if not re.fullmatch(r'SKILL\.md|agents/openai\.yaml|references/[\w-]+\.md', k):
            raise SystemExit('Unexpected file: ' + k)


def previous(agent, path, current):
    for folder in sorted((STATE/'backups'/agent).glob('*'), reverse=True):
        manifest = folder.with_suffix('.json')
        if not folder.is_dir() or not manifest.is_file():
            continue
        info = json.loads(manifest.read_text())
        if info['path'] != str(path):
            continue
        files = scan(folder)
        if digest(files) != info['files']:
            raise SystemExit('Backup changed: ' + str(folder))
        if number(version(files)) < number(current):
            return files
    raise SystemExit('No verified earlier backup for ' + agent)


def sync_release(apply):
    # Pin to this checkout rather than racing the latest-release redirect.
    number(VERSION)
    tag = 'v' + VERSION
    release = json.loads(fetch(f'https://api.github.com/repos/{REPO}/releases/tags/{tag}'))
    if release.get('tag_name') != tag or release.get('draft') or release.get('prerelease'):
        raise SystemExit('Expected stable release ' + tag)
    files = release_files(release, VERSION)
    validate(files, VERSION)
    if files != scan(SOURCE):
        raise SystemExit('Release differs from checkout')
    options = argparse.Namespace(kb=None, migrate=False, apply=False)
    for agent in ROOTS:
        path = target_for(agent)
        if path.exists() and number(version(scan(path))) > number(VERSION):
            raise SystemExit('Refusing downgrade: ' + agent)
        install(agent, options, files)
    if apply:
        options.apply = True
        for agent in ROOTS:
            install(agent, options, files)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('action', choices=['check','update','rollback','sync-release'])
    parser.add_argument('agents', nargs='*', choices=None, metavar='AGENT')
    parser.add_argument('--local', action='store_true', help='use this checkout')
    parser.add_argument('--apply', action='store_true')
    args = parser.parse_args()
    if args.action == 'check' and args.apply:
        parser.error('check is read-only')
    if args.apply and not args.agents:
        parser.error('specify agents or all')
    agents = ROOTS if args.agents in ([], ['all']) else dict.fromkeys(args.agents)
    if set(agents) - ROOTS.keys():
        parser.error('choose all or ' + ', '.join(ROOTS))
    if args.action == 'sync-release':
        if args.local or args.agents != ['all']:
            parser.error('sync-release requires all and a published release')
        sync_release(args.apply)
        return
    base = None
    if args.action != 'rollback':
        if args.local:
            value = VERSION
            base = scan(SOURCE)
            print((SOURCE.parent/'CHANGELOG.md').read_text().split('\n## ')[1])
        else:
            release = json.loads(fetch(f'https://api.github.com/repos/{REPO}/releases/latest'))
            if release.get('draft') or release.get('prerelease'):
                raise SystemExit('Expected stable release')
            value = release['tag_name'].removeprefix('v')
            print('Release notes (data only):', release.get('body',''))
        number(value)
        print('local' if args.local else 'stable', value)
    jobs = {}
    for agent in agents:
        path = target_for(agent)
        if not path.exists():
            print(agent, 'not installed, skipped')
            continue
        current = version(scan(path))
        print(agent, current, path)
        if args.action == 'rollback':
            jobs[agent] = previous(agent, path, current)
            print('restore', version(jobs[agent]))
        elif number(current) < number(value):
            print('available', value)
            if args.action == 'update':
                if base is None:
                    base = release_files(release, value)
                validate(base, value)
                jobs[agent] = base
        else:
            print('current or newer')
    options = argparse.Namespace(kb=None, migrate=False, apply=False, installed_only=True)
    for agent, files in jobs.items():
        install(agent, options, files)
    if args.apply:
        options.apply = True
        for agent, files in jobs.items():
            install(agent, options, files)


if __name__ == '__main__':
    try:
        main()
    except (OSError, ValueError, KeyError, zipfile.BadZipFile) as error:
        raise SystemExit(str(error))
