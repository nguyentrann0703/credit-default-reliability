import pytest

from credit_reliability import batch
from test_batch_stages import synthetic


def test_cli_requires_explicit_config_and_partition():
    cli = batch.parser()
    with pytest.raises(SystemExit):
        cli.parse_args(['train'])
    with pytest.raises(SystemExit):
        cli.parse_args(['evaluate', '--config', 'c', '--data', 'd', '--selection', 's',
                        '--output', 'o', '--models', 'm'])


def test_cli_pending_main_refuses_before_fit(synthetic, tmp_path, monkeypatch, capsys):
    inputs, _ = synthetic
    _, frame, selection, source = inputs
    spec = tmp_path/'main.json'
    from credit_reliability.artifacts import save_json
    save_json(spec, selection)
    monkeypatch.setattr(batch, 'load', lambda _: frame)
    monkeypatch.setattr(batch, 'digest', lambda path: source)
    monkeypatch.setattr(batch, 'fit_resolved', lambda *a: pytest.fail('unexpected main fit'))
    with pytest.raises(SystemExit):
        batch.main(['train', '--config', 'configs/main-v06.json', '--data', 'unused.xls',
                    '--selection', str(spec), '--output', str(tmp_path/'train')])
    assert 'authorization' in capsys.readouterr().err
    assert not (tmp_path/'train').exists()
