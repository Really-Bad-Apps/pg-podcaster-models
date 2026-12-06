"""Version-one recipient metadata. These objects never authorize a payment.

Consumers must also check current identity, asset gates, RSS precedence,
revocation high-water marks and the original lease deadline at submission.
"""

import re
from dataclasses import asdict, dataclass, field
from typing import Any, Literal
from uuid import UUID

SolanaAsset = Literal['USDC', 'SOL']
SolanaType = Literal['solana-USDC', 'solana-SOL']
USDC_MINT = 'EPjFWdd5AufqSSqeM2qN1xzybapC8G4wEGGkZwyTDt1v'
TOKEN_PROGRAM = 'TokenkegQfeZyiNwAJbNbGKPFXCWuBvf9Ss623VQ5DA'


def integer(value: object) -> int:
    if type(value) is not int or not 0 <= value <= 9_007_199_254_740_991:
        raise ValueError('Expected a nonnegative safe integer')
    return value


@dataclass(frozen=True)
class SolanaRecipient:
    type: SolanaType
    address: str
    split: int
    fee: bool = False
    name: str = ''

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> 'SolanaRecipient':
        result = cls(**data)
        if (result.type not in ('solana-USDC', 'solana-SOL')
                or not isinstance(result.address, str)
                or re.fullmatch(r'[1-9A-HJ-NP-Za-km-z]{32,44}', result.address) is None
                or not 1 <= integer(result.split) <= 2_147_483_647
                or type(result.fee) is not bool or not isinstance(result.name, str)
                or len(result.name) > 80 or any(ord(char) < 32 for char in result.name)):
            raise ValueError('Invalid recipient')
        return result


@dataclass(frozen=True)
class SolanaProfile:
    type: SolanaType
    asset: SolanaAsset
    mint: str | None
    decimals: int
    token_program: str | None
    revision: int = 0
    revision_id: str | None = None
    state: Literal['absent', 'active', 'suspended', 'revoked'] = 'absent'
    payable: bool = False
    reason: str | None = None
    updated_at: int | None = None
    recipients: list[SolanaRecipient] = field(default_factory=list)
    network: str = 'solana'
    cluster: str = 'mainnet-beta'

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> 'SolanaProfile':
        result = cls(**{**data, 'recipients': [SolanaRecipient.from_dict(item) for item in data['recipients']]})
        usdc = result.type == 'solana-USDC'
        integer(result.revision)
        if result.updated_at is not None:
            integer(result.updated_at)
        if result.revision_id is not None:
            UUID(result.revision_id)
        if (result.type not in ('solana-USDC', 'solana-SOL') or result.network != 'solana'
                or result.cluster != 'mainnet-beta' or result.asset != ('USDC' if usdc else 'SOL')
                or result.mint != (USDC_MINT if usdc else None)
                or result.decimals != (6 if usdc else 9)
                or result.token_program != (TOKEN_PROGRAM if usdc else None)
                or (result.reason is not None and not isinstance(result.reason, str))
                or result.state not in ('absent', 'active', 'suspended', 'revoked')
                or type(result.payable) is not bool or result.payable != (result.state == 'active')):
            raise ValueError('Invalid profile')
        if not result.payable and result.recipients:
            raise ValueError('Non-payable profile contains recipients')
        if result.payable:
            items = result.recipients
            if (not 1 <= len(items) <= 32 or result.revision < 1 or result.revision_id is None
                    or any(item.type != result.type for item in items)
                    or len({item.address for item in items}) != len(items)
                    or not any(not item.fee for item in items)
                    or sum(item.split for item in items if item.fee) >= 100
                    or sum(item.split for item in items if not item.fee) > 2_147_483_647):
                raise ValueError('Invalid published recipients')
        return result


@dataclass(frozen=True)
class SolanaMetadataEnvelope:
    podcast_id: str
    feed_url: str
    validated_at: int
    expires_at: int
    profiles: list[SolanaProfile]
    schema_version: int = 1
    source: str = 'guru_shim'

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> 'SolanaMetadataEnvelope':
        result = cls(**{**data, 'profiles': [SolanaProfile.from_dict(item) for item in data['profiles']]})
        if (type(result.schema_version) is not int or result.schema_version != 1 or result.source != 'guru_shim'
                or re.fullmatch(r'[0-9a-f]{32}', result.podcast_id) is None
                or not isinstance(result.feed_url, str)
                or not 0 < integer(result.expires_at) - integer(result.validated_at) <= 300
                or {item.type for item in result.profiles} != {'solana-USDC', 'solana-SOL'}
                or len(result.profiles) != 2):
            raise ValueError('Invalid metadata envelope')
        return result


@dataclass(frozen=True)
class SolanaOwnerView:
    podcast_id: str
    feed_url: str
    type: SolanaType
    management_revision: int
    draft_revision_id: str | None
    draft: list[SolanaRecipient]
    published: list[SolanaRecipient]
    enabled: bool
    effective: SolanaProfile
    activation_available: bool
    max_recipients: int
    guru_fee_percent: int | None
    rss_status: str = 'unknown'

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> 'SolanaOwnerView':
        result = cls(**{**data,
            'draft': [SolanaRecipient.from_dict(item) for item in data['draft']],
            'published': [SolanaRecipient.from_dict(item) for item in data['published']],
            'effective': SolanaProfile.from_dict(data['effective'])})
        integer(result.management_revision)
        if (result.type != result.effective.type or type(result.enabled) is not bool
                or type(result.activation_available) is not bool
                or not 1 <= integer(result.max_recipients) <= 32
                or re.fullmatch(r'[0-9a-f]{32}', result.podcast_id) is None
                or not isinstance(result.feed_url, str) or result.rss_status != 'unknown'
                or len(result.draft) > 32 or len(result.published) > 32
                or any(item.type != result.type for item in result.draft + result.published)):
            raise ValueError('Invalid owner view')
        if result.draft_revision_id is not None:
            UUID(result.draft_revision_id)
        if result.guru_fee_percent is not None and integer(result.guru_fee_percent) >= 100:
            raise ValueError('Invalid platform fee')
        return result


@dataclass(frozen=True)
class SaveSolanaDraft:
    expected_revision: int
    recipients: list[SolanaRecipient]


@dataclass(frozen=True)
class ActivateSolanaProfile:
    expected_revision: int
    draft_revision_id: str


@dataclass(frozen=True)
class RevokeSolanaProfile:
    expected_revision: int


@dataclass(frozen=True)
class SolanaProfileRequest:
    podcast_id: str
    profile: SolanaType = 'solana-USDC'


@dataclass(frozen=True)
class PaymentMetadataError:
    status: str
    field: str | None = None
    retry_after: int | None = None
