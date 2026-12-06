import copy
import json
from dataclasses import asdict
from pathlib import Path

import pytest

from pg_podcaster_models import SolanaMetadataEnvelope, SolanaOwnerView

FIXTURE = json.loads((Path(__file__).parent / 'fixtures/solana-metadata.json').read_text())


def test_wire_roundtrip() -> None:
    assert SolanaMetadataEnvelope.from_dict(FIXTURE['envelope']).to_dict() == FIXTURE['envelope']
    assert asdict(SolanaOwnerView.from_dict(FIXTURE['owner'])) == FIXTURE['owner']


@pytest.mark.parametrize('field,value', [('schema_version', 2), ('schema_version', True),
    ('expires_at', 1800000301), ('expires_at', 1800000000), ('validated_at', False),
    ('source', 'rss'), ('podcast_id', '123')])
def test_rejects_invalid_envelope(field: str, value: object) -> None:
    data = {**FIXTURE['envelope'], field: value}
    with pytest.raises(ValueError):
        SolanaMetadataEnvelope.from_dict(data)


@pytest.mark.parametrize('field,value', [('mint', 'wrong'), ('network', 'other'),
    ('payable', False), ('recipients', []), ('revision', True), ('reason', {}),
    ('revision_id', 'bad'), ('updated_at', True)])
def test_rejects_invalid_published_profile(field: str, value: object) -> None:
    data = copy.deepcopy(FIXTURE['envelope'])
    data['profiles'][0][field] = value
    with pytest.raises(ValueError):
        SolanaMetadataEnvelope.from_dict(data)


def test_duplicate_profiles_and_invalid_payee_are_not_salvaged() -> None:
    data = copy.deepcopy(FIXTURE['envelope'])
    data['profiles'] = [data['profiles'][0]] * 2
    with pytest.raises(ValueError):
        SolanaMetadataEnvelope.from_dict(data)
    data = copy.deepcopy(FIXTURE['envelope'])
    data['profiles'][0]['recipients'][0]['split'] = 1.5
    with pytest.raises(ValueError):
        SolanaMetadataEnvelope.from_dict(data)
