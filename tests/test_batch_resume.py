import pytest

from credit_reliability import batch
from credit_reliability.artifacts import read_json
from test_batch_stages import synthetic


def test_resume_keeps_completed_item_and_counts_attempts(synthetic, tmp_path, monkeypatch):
    inputs, _ = synthetic
    inputs = (batch.BatchConfig.read('configs/rehearsal-v06.json'), *inputs[1:])
    root = tmp_path/'train'
    real_print = print

    def interrupt(message, **kwargs):
        if 'trained and calibrated' in message:
            raise KeyboardInterrupt('between checkpoints')
        return real_print(message, **kwargs)

    with monkeypatch.context() as patch:
        patch.setattr(batch, 'print', interrupt, raising=False)
        with pytest.raises(KeyboardInterrupt):
            batch.train(*inputs, root)
    assert len(list(root.glob('fits/*/complete.json'))) == 1
    first = next(root.glob('fits/*/complete.json'))
    original = first.read_bytes()
    result = batch.train(*inputs, root)
    assert first.read_bytes() == original
    assert (result['base_fits'], result['new_base_fits'], result['reused_base_fits']) == (12, 11, 1)
    assert result['base_fit_attempts'] > result['new_base_fit_attempts']
    records = read_json(root/'fit-records.json')
    assert [key for key, row in records.items() if row['reused']] == [first.parent.name]

    original_provenance = batch.provenance
    monkeypatch.setattr(batch, 'provenance',
                        lambda: dict(original_provenance(), python='mismatched'))
    with pytest.raises(ValueError, match='context mismatch'):
        batch.explain(*inputs, tmp_path/'explain', root)


def test_overlap_and_leftovers_are_rejected(synthetic, tmp_path, monkeypatch):
    inputs, _ = synthetic
    inputs = (batch.BatchConfig.read('configs/rehearsal-v06.json'), *inputs[1:])
    root = tmp_path/'train'
    batch.train(*inputs, root)
    monkeypatch.setattr(batch, 'load_joblib', lambda *_: pytest.fail('unexpected load'))
    with pytest.raises(ValueError, match='overlaps'):
        batch.explain(*inputs, root/'explain', root)
    extra = root/'fits'/'stray'
    extra.symlink_to(tmp_path, target_is_directory=True)
    with pytest.raises(ValueError, match='Symlink'):
        batch.explain(*inputs, tmp_path/'explain', root)
