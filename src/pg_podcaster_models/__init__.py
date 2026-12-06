"""
Shared data models for the Podcast Guru podcaster portal (podcaster.podcastguru.io).
"""

from .dashboard import DashboardSummary
from .podcast import PodcastInfo, PodcastLookup
from .payment_metadata import (
    ActivateSolanaProfile, PaymentMetadataError, RevokeSolanaProfile, SaveSolanaDraft,
    SolanaAsset, SolanaMetadataEnvelope, SolanaOwnerView, SolanaProfile,
    SolanaProfileRequest, SolanaRecipient, SolanaType,
)

__version__ = "0.0.5"

__all__ = ["DashboardSummary", "PodcastInfo", "PodcastLookup", "ActivateSolanaProfile",
           "PaymentMetadataError", "RevokeSolanaProfile", "SaveSolanaDraft", "SolanaAsset",
           "SolanaMetadataEnvelope", "SolanaOwnerView", "SolanaProfile", "SolanaProfileRequest",
           "SolanaRecipient", "SolanaType"]
