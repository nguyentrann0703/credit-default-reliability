"""Sealed batch configuration and local stage integrity."""
from contextlib import contextmanager
from dataclasses import asdict, dataclass
import fcntl
from hashlib import file_digest
from pathlib import Path
import resource
import sys
import time

from threadpoolctl import threadpool_info, threadpool_limits

from .artifacts import object_hash, read_json, save_json
from .config import ResearchConfig


@dataclass(frozen=True)
class BatchConfig:
    mode: str
    status: str
    spec: dict
    seeds: tuple[int, ...]
    representative_seed: int
    threads: int
    bootstrap_n: int

    @classmethod
    def read(cls, path):
        data = read_json(path)
        data['spec'] = read_json(Path(path).parent/data.pop('spec_path'))
        return cls.from_dict(data)

    @classmethod
    def from_dict(cls, data):
        cfg = cls(**dict(data, seeds=tuple(data['seeds'])))
        # Validate the exact v0.6 scientific spec using the historical dev gate.
        cfg.selection_config()
        if cfg.spec['protocol_version'] != '0.6':
            raise ValueError('Batch requires the sealed v0.6 scientific specification')
        contracts = {
            'main': ('pending', tuple(cfg.spec['resample_seeds']), cfg.spec['outputs']['figure4']['seed']),
            'development_only': ('development_only', (1101, 1102), 1101),
        }
        if (contracts.get(cfg.mode) != (cfg.status, cfg.seeds, cfg.representative_seed)
                or type(cfg.bootstrap_n) is not int or cfg.bootstrap_n != 1000
                or any(type(seed) is not int for seed in (*cfg.seeds, cfg.representative_seed))):
            raise ValueError('Batch scope, seeds or uncertainty budget mismatch')
        return cfg

    def selection_config(self):
        # The derived selection predates this driver and binds the original
        # CV570/dev config ID, including its original four-thread setting.
        if type(self.threads) is not int or not 1 <= self.threads <= 4:
            raise ValueError('Batch requires 1–4 threads')
        return ResearchConfig.from_dict(dict(mode='dev', spec=self.spec, seeds=(1101, 1102),
                                             threads=4, bootstrap_n=1000, representative_seed=1101))

    @property
    def partition(self):
        return 'test' if self.mode == 'main' else 'dev_eval'

    def to_dict(self):
        return dict(asdict(self), seeds=list(self.seeds))


def digest(path):
    with Path(path).open('rb') as handle:
        return file_digest(handle, 'sha256').hexdigest()


def artifact_paths(root, exclude=()):
    if root.is_symlink():
        raise ValueError('Symlink stage root')
    files = {}
    for path in root.rglob('*'):
        relative = path.relative_to(root)
        if path.is_symlink():
            raise ValueError(f'Symlink in stage payload: {relative}')
        if relative.as_posix() in exclude or any(part.startswith('.') for part in relative.parts):
            continue
        if path.is_file():
            files[relative.as_posix()] = path
        elif not path.is_dir():
            raise ValueError(f'Invalid payload: {relative}')
    return files


def check_artifacts(root, registered, *, exclude=()):
    files = artifact_paths(root, exclude)
    if files.keys() != registered.keys():
        raise ValueError('Unexpected stage artifact set')
    if any(digest(path) != registered[name] for name, path in files.items()):
        raise ValueError('Stage artifact hash mismatch')


def seal(record, key):
    return dict(record, **{key: object_hash(record)})


def verify_seal(record, key):
    if record.get(key) != object_hash({k: v for k, v in record.items() if k != key}):
        raise ValueError(f'Invalid {key}')


def read_complete(root, context):
    root = Path(root)
    if root.is_symlink() or (root/'manifest.json').is_symlink():
        raise ValueError('Symlink stage manifest')
    if not (root/'manifest.json').is_file():
        raise ValueError(f'Complete {context["stage"]} manifest required')
    record = read_json(root/'manifest.json')
    verify_seal(record, 'manifest_sha256')
    if record.get('status') != 'complete' or record.get('context') != context:
        raise ValueError('Stage source/environment/config/upstream context mismatch')
    check_artifacts(root, record['artifacts'], exclude=('manifest.json',))
    return record


@contextmanager
def open_stage(root, context, provenance, threads, upstream=()):
    root = Path(root)
    for other in map(lambda value: Path(value).resolve(), upstream):
        here = root.resolve()
        if here == other or here in other.parents or other in here.parents:
            raise ValueError('Stage output overlaps an upstream package')
    if root.is_symlink() or (root/'.stage.lock').is_symlink():
        raise ValueError('Symlink stage output')
    root.mkdir(parents=True, exist_ok=True)
    with (root/'.stage.lock').open('a') as lock:
        try:
            fcntl.flock(lock.fileno(), fcntl.LOCK_EX | fcntl.LOCK_NB)
        except BlockingIOError as exc:
            raise ValueError('Stage output is already in use') from exc
        with threadpool_limits(limits=threads):
            stage = Stage(root, context, provenance)
            yield stage


class Stage:
    def __init__(self, root, context, provenance):
        self.root = root
        resolved = root.resolve()
        self.run_id = f'{resolved.parent.name}/{resolved.name}'
        self.context = context
        self.previous = None
        self.started = time.perf_counter()
        context_path = root/'context.json'
        existing = artifact_paths(root)
        if context_path.exists():
            original = read_json(context_path)
            if original['context'] != context:
                raise ValueError('Stage resume context mismatch')
            self.provenance = original['provenance']
        else:
            if existing or any(not p.name.startswith('.') for p in root.iterdir()):
                raise ValueError('Stage output contains artifacts without a context')
            self.provenance = provenance
            save_json(context_path, dict(context=context, provenance=provenance))
        if (root/'manifest.json').exists():
            self.previous = read_complete(root, context)

    def finish(self, **summary):
        registered = {name: digest(path) for name, path in sorted(artifact_paths(self.root).items())}
        rss = resource.getrusage(resource.RUSAGE_SELF).ru_maxrss
        final = seal(dict(status='complete', run_id=self.run_id, context=self.context,
                          provenance=self.provenance, artifacts=registered,
                          elapsed_seconds=time.perf_counter()-self.started,
                          max_rss_bytes=rss if sys.platform == 'darwin' else rss*1024,
                          threadpools=threadpool_info(), new_cv_fits=0, **summary),
                     'manifest_sha256')
        save_json(self.root/'manifest.json', final)
        return final


def checkpoint_records(root, identities, payload):
    """Check every checkpoint before starting any new item."""
    visible = {p.name for p in root.iterdir() if not p.name.startswith('.')}
    if visible - {'context.json', 'fits'}:
        raise ValueError('Incomplete stage has unexpected output; diagnose and use a new run ID')
    parent = root/'fits'
    records = {}
    if not parent.exists():
        return records
    if not parent.is_dir():
        raise ValueError('Expected checkpoint directory')
    for folder in parent.iterdir():
        if folder.name.startswith('.'):
            continue
        if folder.name not in identities or not folder.is_dir():
            raise ValueError('Unexpected checkpoint name')
        records[folder.name] = read_checkpoint(folder, identities[folder.name], payload)
    return records


def read_checkpoint(folder, identity, payload):
    completion = folder/'complete.json'
    if not completion.is_file():
        raise ValueError('Incomplete checkpoint; preserve logs and use a new run ID after diagnosis')
    record = read_json(completion)
    verify_seal(record, 'record_sha256')
    if record['identity'] != identity or record.get('status') != 'complete':
        raise ValueError('Checkpoint identity mismatch')
    if set(record['artifacts']) != set(payload):
        raise ValueError('Checkpoint payload mismatch')
    check_artifacts(folder, record['artifacts'], exclude=('complete.json',))
    return record


def finish_checkpoint(folder, identity, **record):
    sealed = seal(dict(status='complete', identity=identity, **record,
                       artifacts={name: digest(path) for name, path in artifact_paths(folder).items()}),
                  'record_sha256')
    save_json(folder/'complete.json', sealed)
    return sealed
