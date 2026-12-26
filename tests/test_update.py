import hashlib
import json
import os
from pathlib import Path
import re
import shutil
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch

import sync
import update

ROOT = sync.SOURCE.parent


class Maintenance(unittest.TestCase):
    def setUp(self):
        directory = tempfile.TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        self.home = Path(directory.name)
        self.env = dict(HOME=str(self.home), PATH=os.environ['PATH'])
        self.state = self.home/'.local/state'/sync.NAME
        self.codex = self.home/'.codex/skills'/sync.NAME
        self.hint = self.codex/'references/local-root.txt'
        kb = self.home/'kb/00-Roadmap'
        kb.mkdir(parents=True)
        (kb/'PROGRESS.md').touch()
        self.cli('codex','claude','--apply','--kb',str(kb.parent),script='sync.py')
        self.simulate_old_install(('codex','claude'))

    def simulate_old_install(self, agents):
        for agent in agents:
            target = self.home/('.'+agent)/'skills'/sync.NAME
            core = target/'SKILL.md'
            core.write_text(core.read_text().replace('V'+update.VERSION,'V0.2'))
            for name in ('maintenance','retrospective','product-analysis','delivery-acceptance'):
                (target/'references'/(name+'.md')).unlink()
            stamp = self.state/(agent+'.json')
            stamp.write_text(json.dumps(dict(path=str(target),files=sync.digest(sync.scan(target)))))

    def cli(self, *args, script='update.py', fail=False):
        proc = subprocess.run([sys.executable,script,*args],env=self.env,cwd=ROOT,
                              text=True,capture_output=True)
        self.assertEqual(proc.returncode != 0,fail,proc.stdout+proc.stderr)
        return proc.stdout+proc.stderr

    def test_seven_hosts(self):
        extra = ('cursor','openclaw','hermes','dsh','zcode')
        self.cli(*extra,script='sync.py')
        self.assertFalse((self.home/'.dsh').exists())
        self.cli(*extra,'--apply',script='sync.py')
        self.assertEqual(self.cli(*extra,script='sync.py').count('current'),5)
        self.simulate_old_install(extra)
        targets = [self.home/('.'+a)/'skills'/sync.NAME for a in sync.ROOTS]
        before = [sync.scan(p) for p in targets]
        self.cli('update','all','--local','--apply')
        for path in targets:
            self.assertEqual(update.version(sync.scan(path)),update.VERSION)
        self.cli('rollback','all','--apply')
        self.assertEqual(before,[sync.scan(p) for p in targets])

    def test_shared_and_custom_home(self):
        self.env.update(DSH_HOME=str(self.home/'custom'),DSH_AGENTS_HOME=str(self.home/'shared'))
        shared = self.home/'shared/skills'/sync.NAME
        shared.mkdir(parents=True)
        (shared/'SKILL.md').write_text('private')
        self.assertIn('Shared skill',self.cli('dsh','--apply',script='sync.py'))
        self.assertEqual(sync.scan(shared),{'SKILL.md': b'private'})
        self.assertIn(str(self.home/'custom'),self.cli('check','dsh','--local'))
        self.env['DSH_HOME'] = self.env['DSH_AGENTS_HOME']
        self.assertIn('Unsafe target',self.cli('dsh','--apply',script='sync.py',fail=True))

    def test_duplicate_target(self):
        self.env['DSH_HOME'] = str(self.home/'.zcode')
        self.assertIn('Duplicate target',self.cli('zcode','dsh','--apply',script='sync.py',fail=True))
        self.assertFalse((self.home/'.zcode').exists())

    def test_cycle(self):
        before = sync.scan(self.codex)
        self.cli('update','all','--local')
        self.assertEqual(before, sync.scan(self.codex))
        self.cli('update','all','--local','--apply')
        self.assertEqual(update.version(sync.scan(self.codex)),update.VERSION)
        self.assertEqual(before['references/local-root.txt'],self.hint.read_bytes())
        self.assertFalse((self.home/'.cursor').exists())
        self.assertFalse((self.home/'.claude/skills'/sync.NAME/'agents').exists())
        self.assertNotIn('backup',self.cli('update','all','--local','--apply'))
        self.cli('rollback','all','--apply')
        self.assertEqual(before,sync.scan(self.codex))
        self.cli('rollback','all','--apply',fail=True)

    def test_conflict_preflight(self):
        (self.home/'.claude/skills'/sync.NAME/'extra').touch()
        self.assertIn('Conflict',self.cli('update','all','--local','--apply',fail=True))
        self.assertEqual(update.version(sync.scan(self.codex)),'0.2')

    def test_bad_backup(self):
        self.cli('update','codex','--local','--apply')
        next((self.state/'backups/codex').glob('*/SKILL.md')).write_text('changed')
        self.assertIn('Backup changed',self.cli('rollback','codex','--apply',fail=True))

    def test_remote_archive(self):
        name = f'{sync.NAME}-v{update.VERSION}.zip'
        # Build from current sources without overwriting a stable archive of the same version.
        staging = self.home/'build'
        shutil.copytree(ROOT, staging, ignore=shutil.ignore_patterns('.git', '__pycache__'))
        subprocess.run([sys.executable, 'pack.py'], cwd=staging, check=True, capture_output=True)
        data = (self.home/name).read_bytes()
        self.assertEqual((staging/'portable.md').read_bytes(), (ROOT/'portable.md').read_bytes())
        asset = dict(name=name,digest='sha256:'+hashlib.sha256(data).hexdigest())
        with patch.object(update,'fetch',return_value=data):
            files = update.release_files(dict(assets=[asset]),update.VERSION)
            update.validate(files,update.VERSION)
            self.assertEqual(files,sync.scan(sync.SOURCE))
            asset['digest'] = 'invalid'
            with self.assertRaisesRegex(SystemExit,'checksum'):
                update.release_files(dict(assets=[asset]),update.VERSION)
            files['references/../../invalid.md'] = b''
            with self.assertRaisesRegex(SystemExit,'Unexpected'):
                update.validate(files,update.VERSION)

    def test_cases(self):
        cases = (ROOT/'tests/cases.md').read_text()
        self.assertEqual(re.findall(r'^\| (E\d+) \| .+ \| .+ \| .+ \|$',cases,re.M),
                         [f'E{i:03}' for i in range(1,17)])
