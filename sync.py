"""Install a shared skill into explicitly selected agent homes. Python 3.9+."""
from pathlib import Path
import argparse, hashlib, json, os, shutil, tempfile
from datetime import datetime

NAME = 'product-design-mentor'
LEGACY=json.loads(Path(__file__).with_name('legacy.json').read_text())
SOURCE = Path(__file__).resolve().parent / NAME
HOME = Path.home()
ROOTS = {'codex': Path(os.environ.get('CODEX_HOME') or HOME/'.codex'),
         'claude': Path(os.environ.get('CLAUDE_CONFIG_DIR') or HOME/'.claude'),
         'cursor': HOME/'.cursor',
         'openclaw': Path(os.environ.get('OPENCLAW_STATE_DIR') or HOME/'.openclaw'),
         'hermes': Path(os.environ.get('HERMES_HOME') or HOME/'.hermes'),
         'dsh': Path(os.environ.get('DSH_HOME') or HOME/'.dsh'),
         'zcode': HOME/'.zcode'}
ROOTS['shared'] = Path(os.environ.get('DSH_AGENTS_HOME') or HOME/'.agents')
STATE = HOME/'.local/state'/NAME

def target_for(agent):
    target = ROOTS[agent].expanduser()/'skills'/NAME
    resolved = target.resolve()
    if target.is_symlink() or resolved == SOURCE.resolve():
        raise SystemExit(f'Unsafe target: {target}')
    for other, root in ROOTS.items():
        if other != agent and resolved == (root.expanduser()/'skills'/NAME).resolve():
            raise SystemExit(f'Duplicate target for {agent} and {other}: {target}')
    return target


def scan(folder):
    if folder.is_symlink() or not folder.is_dir():
        raise SystemExit(f'Invalid directory: {folder}')
    result = {}
    for f in sorted(folder.rglob('*')):
        if f.is_symlink():
            raise SystemExit(f'Refusing symlink: {f}')
        if f.is_file():
            result[f.relative_to(folder).as_posix()] = f.read_bytes()
    return result

def digest(data):
    return {k:hashlib.sha256(v).hexdigest() for k,v in data.items()}

def install(agent, args, base):
    target = target_for(agent)
    stamp = STATE/(agent+'.json')
    desired = {k:v for k,v in base.items() if (agent in ('codex','shared') or not k.startswith('agents/')) and k!='references/local-root.txt'}
    old = scan(target) if target.exists() else {}
    if getattr(args,'installed_only',False) and not old:
        raise SystemExit(f'Installation missing: {target}')
    hint = 'references/local-root.txt'
    if agent=='codex':
        desired.pop(hint,None)
        if args.kb:
            root = args.kb.expanduser().resolve()
            if not (root/'00-Roadmap/PROGRESS.md').is_file():
                raise SystemExit('Invalid Product Design OS root')
            desired[hint]=(str(root)+'\n').encode()
        elif hint in old:
            desired[hint]=old[hint]
    prev = json.loads(stamp.read_text()) if stamp.exists() else {}
    if target.exists() and old!=desired and (prev.get('files')!=digest(old) or prev.get('path')!=str(target)):
        if not (agent=='codex' and args.migrate and not prev and digest(old)==LEGACY):
            raise SystemExit(f'Conflict: {target} (not overwritten)')
    print(agent, 'current' if old==desired else 'update' if old else 'new', target)
    if not args.apply: return
    STATE.mkdir(mode=0o700,parents=True,exist_ok=True)
    if old!=desired:
        target.parent.mkdir(parents=True,exist_ok=True)
        with tempfile.TemporaryDirectory(dir=target.parent) as tmp:
            stage=Path(tmp)/NAME
            for k,v in desired.items():
                f=stage/k
                f.parent.mkdir(parents=True,exist_ok=True)
                f.write_bytes(v)
            backup=None
            if target.exists():
                if scan(target)!=old: raise SystemExit('Target changed during sync')
                backup=STATE/'backups'/agent/datetime.now().strftime('%Y%m%d-%H%M%S-%f')
                backup.parent.mkdir(parents=True,exist_ok=True)
                backup.with_suffix('.json').write_text(json.dumps(dict(path=str(target),files=digest(old))))
                shutil.move(str(target),str(backup))
            try:
                stage.rename(target)
            except Exception:
                if backup and not target.exists(): shutil.move(str(backup),str(target))
                raise
            if backup: print('backup',backup)
    if scan(target)!=desired: raise SystemExit('Verification failed')
    pending=stamp.with_suffix('.tmp')
    pending.write_text(json.dumps(dict(path=str(target),files=digest(desired)),indent=2)+'\n')
    pending.replace(stamp)

if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('agents',nargs='+',choices=[*ROOTS,'all'])
    parser.add_argument('--apply',action='store_true',help='write files (default: preview)')
    parser.add_argument('--kb',type=Path,help='local Codex-only knowledge root')
    parser.add_argument('--migrate',action='store_true',help='accept exact original Codex v0.1')
    args=parser.parse_args()
    base=scan(SOURCE)
    if not {'SKILL.md','agents/openai.yaml','references/handoff.md','references/continuity.md'}<=base.keys() or any(not (k=='SKILL.md' or k=='agents/openai.yaml' or k.startswith('references/') and k.endswith('.md')) for k in base):
        raise SystemExit('Incomplete or unexpected source files')
    if 'all' in args.agents and args.agents != ['all']:
        parser.error('use all alone')
    agents = list(ROOTS) if args.agents == ['all'] else list(dict.fromkeys(args.agents))
    if args.apply:
        preview=argparse.Namespace(**vars(args))
        preview.apply=False
        for agent in agents: install(agent,preview,base)
    for agent in agents: install(agent,args,base)
