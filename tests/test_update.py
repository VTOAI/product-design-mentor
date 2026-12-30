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
import zipfile
from unittest.mock import patch

import sync
import update

ROOT = sync.SOURCE.parent
V08_GUIDES = ('operation-recovery','execution-progress')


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

    def simulate_old_install(self, agents, version='0.2'):
        missing = V08_GUIDES
        if version == '0.2':
            missing += ('maintenance','retrospective','product-analysis','delivery-acceptance',
                        'workspace-design','search-navigation')
        for agent in agents:
            target = self.home/('.agents' if agent=='shared' else '.'+agent)/'skills'/sync.NAME
            core = target/'SKILL.md'
            core.write_text(core.read_text().replace('V'+update.VERSION,'V'+version))
            for name in missing:
                (target/'references'/(name+'.md')).unlink(missing_ok=True)
            stamp = self.state/(agent+'.json')
            stamp.write_text(json.dumps(dict(path=str(target),files=sync.digest(sync.scan(target)))))

    def cli(self, *args, script='update.py', fail=False):
        proc = subprocess.run([sys.executable,script,*args],env=self.env,cwd=ROOT,
                              text=True,capture_output=True)
        self.assertEqual(proc.returncode != 0,fail,proc.stdout+proc.stderr)
        return proc.stdout+proc.stderr

    def test_seven_hosts_and_shared(self):
        extra = ('cursor','openclaw','hermes','dsh','zcode','shared')
        self.cli(*extra,script='sync.py')
        self.assertFalse((self.home/'.dsh').exists())
        self.cli(*extra,'--apply',script='sync.py')
        self.assertEqual(self.cli(*extra,script='sync.py').count('current'),6)
        self.simulate_old_install(extra,version='0.7')
        targets = [self.home/('.agents' if a=='shared' else '.'+a)/'skills'/sync.NAME for a in sync.ROOTS]
        before = [sync.scan(p) for p in targets]
        self.cli('update','all','--local','--apply')
        for path in targets:
            self.assertEqual(update.version(sync.scan(path)),update.VERSION)
            for guide in V08_GUIDES:
                ref = 'references/'+guide+'.md'
                self.assertEqual((path/ref).read_bytes(),(sync.SOURCE/ref).read_bytes())
        self.cli('rollback','all','--apply')
        self.assertEqual(before,[sync.scan(p) for p in targets])

    def test_shared_and_custom_home(self):
        self.env.update(DSH_HOME=str(self.home/'custom'),DSH_AGENTS_HOME=str(self.home/'shared'))
        shared = self.home/'shared/skills'/sync.NAME
        shared.mkdir(parents=True)
        (shared/'SKILL.md').write_text('private')
        self.cli('dsh','--apply',script='sync.py')
        self.assertIn('Conflict',self.cli('shared','--apply',script='sync.py',fail=True))
        self.assertEqual(sync.scan(shared),{'SKILL.md': b'private'})
        self.assertIn(str(self.home/'custom'),self.cli('check','dsh','--local'))
        self.env['DSH_HOME'] = self.env['DSH_AGENTS_HOME']
        self.assertIn('Duplicate target',self.cli('dsh','--apply',script='sync.py',fail=True))

    def test_shared_adoption_and_privacy(self):
        self.env['DSH_AGENTS_HOME'] = str(self.home/'custom')
        target = self.home/'custom/skills'/sync.NAME
        shutil.copytree(sync.SOURCE,target)
        self.cli('all','--apply',script='sync.py')
        self.assertEqual(sync.scan(target),sync.scan(sync.SOURCE))
        self.assertTrue((self.state/'shared.json').is_file())
        self.assertFalse((target/'references/local-root.txt').exists())
        self.assertIn('No verified',self.cli('rollback','shared','--apply',fail=True))

    def test_release_sync(self):
        roots = {a:self.home/('.agents' if a=='shared' else '.'+a) for a in sync.ROOTS}
        release = dict(tag_name='v'+update.VERSION, draft=False, prerelease=False)
        with patch.dict(sync.ROOTS,roots), patch.object(sync,'STATE',self.state), \
             patch.object(update,'fetch',return_value=json.dumps(release)), \
             patch.object(update,'release_files',return_value=sync.scan(sync.SOURCE)), \
             patch('builtins.print'):
            shared = sync.target_for('shared')
            update.sync_release(False)
            self.assertFalse(shared.exists())
            update.sync_release(True)
            self.assertEqual(sync.scan(shared),sync.scan(sync.SOURCE))
            self.assertEqual(update.version(sync.scan(self.codex)),update.VERSION)
            self.assertTrue(self.hint.exists())
            (shared/'extra').touch()
            with self.assertRaisesRegex(SystemExit,'Release differs|Conflict'):
                update.sync_release(True)

    def test_shared_conflict_stops_batch(self):
        target = self.home/'.agents/skills'/sync.NAME
        target.mkdir(parents=True)
        (target/'SKILL.md').write_text('local changes')
        self.assertIn('Conflict',self.cli('all','--apply',script='sync.py',fail=True))
        self.assertEqual(update.version(sync.scan(self.codex)),'0.2')
        self.assertFalse((self.home/'.cursor').exists())

    def test_rate_limit_fallback(self):
        url = f'https://api.github.com/repos/{update.REPO}/releases/latest'
        with patch.object(update,'urlopen',side_effect=update.HTTPError(url,403,'limit',{},None)), \
             patch.object(update.shutil,'which',return_value='gh'), \
             patch.object(update.subprocess,'run',return_value=subprocess.CompletedProcess([],0,b'{}')) as run:
            self.assertEqual(update.fetch(url),b'{}')
            self.assertEqual(run.call_args.args[0],['gh','api','--hostname','github.com','repos/'+update.REPO+'/releases/latest'])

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
        with zipfile.ZipFile(self.home/name) as archive:
            for filename in ('portable.md','tests/cases.md'):
                self.assertEqual(archive.read(f'mentor-v{update.VERSION}/'+filename),(ROOT/filename).read_bytes())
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

    def test_on_demand_guides(self):
        core = (sync.SOURCE/'SKILL.md').read_text()
        portable = (ROOT/'portable.md').read_text()
        for guide in V08_GUIDES:
            filename = guide+'.md'
            self.assertIn(f'](references/{filename})',core)
            self.assertIn(f'（附录 {filename}）',portable)
            self.assertEqual(portable.count(f'## 附录 {filename}\n'),1)
            content = (sync.SOURCE/'references'/filename).read_text().strip()
            self.assertTrue(content)
            self.assertIn(f'## 附录 {filename}\n\n{content}',portable)

    def test_cases(self):
        cases = (ROOT/'tests/cases.md').read_text()
        self.assertEqual(re.findall(r'^\| (E\d+) \|(?: [^|\n]+ \|){3}$',cases,re.M),
                         [f'E{i:03}' for i in range(1,23)])
