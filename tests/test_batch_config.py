import pytest

from credit_reliability.batch import BatchConfig


def test_configs_seal_stage_scope_and_science():
    main = BatchConfig.read('configs/main-v06.json')
    dev = BatchConfig.read('configs/rehearsal-v06.json')
    assert main.seeds == tuple(range(2101, 2111))
    assert main.representative_seed == main.spec['outputs']['figure4']['seed']
    assert dev.seeds == (1101, 1102)
    assert main.spec == dev.spec
    assert main.partition == 'test' and dev.partition == 'dev_eval'
    for override in ({'seeds': [1101, 1102]}, {'threads': 5}, {'bootstrap_n': 3}):
        with pytest.raises(ValueError):
            BatchConfig.from_dict(dict(main.to_dict(), **override))
    main.spec['shap']['permutations'] = 1
    with pytest.raises(ValueError):
        BatchConfig.from_dict(main.to_dict())
