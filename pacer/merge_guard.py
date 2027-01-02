# Tier-1 two-reviewer hard gate in merge path
# Paper/testnet only. No secrets.

from __future__ import annotations
from dataclasses import dataclass
from enum import Enum
from typing import Set, List, Optional
import time


class PathTier(Enum):
    TIER1 = "tier1"
    NON_TIER1 = "non_tier1"


class PathCategory(Enum):
    QUEUE = "queue"
    WORKER = "worker"
    GUARDS = "guards"
    TRADING = "trading"
    SECURITY = "security"
    OTHER = "other"


TIER1_CATEGORIES: Set[PathCategory] = {
    PathCategory.QUEUE,
    PathCategory.WORKER,
    PathCategory.GUARDS,
    PathCategory.TRADING,
    PathCategory.SECURITY,
}


@dataclass(frozen=True)
class ReviewRecord:
    reviewer_id: str
    author_id: str
    timestamp: float
    path_category: PathCategory


@dataclass(frozen=True)
class AuditLogEntry:
    merge_id: str
    path_category: PathCategory
    tier: PathTier
    reviewers: List[str]
    author: str
    approved: bool
    timestamp: float
    reason: str


_audit_log: List[AuditLogEntry] = []


def classify_path(file_path: str) -> PathCategory:
    """Classify a file path into its category."""
    path_lower = file_path.lower()
    if "queue" in path_lower:
        return PathCategory.QUEUE
    if "worker" in path_lower:
        return PathCategory.WORKER
    if "guard" in path_lower:
        return PathCategory.GUARDS
    if "trading" in path_lower:
        return PathCategory.TRADING
    if "security" in path_lower or "sec" in path_lower:
        return PathCategory.SECURITY
    return PathCategory.OTHER


def get_tier(category: PathCategory) -> PathTier:
    """Determine tier for a category."""
    return PathTier.TIER1 if category in TIER1_CATEGORIES else PathTier.NON_TIER1


def validate_reviewers(
    merge_id: str,
    file_path: str,
    reviewers: List[str],
    author: str,
) -> bool:
    """
    Validate that a merge has required reviewers.
    Tier1: requires 2 distinct reviewers, >=1 non-author.
    Non-Tier1: no requirement (always passes).
    Records result in audit log.
    """
    category = classify_path(file_path)
    tier = get_tier(category)
    timestamp = time.time()

    if tier == PathTier.NON_TIER1:
        entry = AuditLogEntry(
            merge_id=merge_id,
            path_category=category,
            tier=tier,
            reviewers=reviewers,
            author=author,
            approved=True,
            timestamp=timestamp,
            reason="non-tier1 path, no reviewer requirement",
        )
        _audit_log.append(entry)
        return True

    distinct_reviewers = set(reviewers)
    non_author_reviewers = {r for r in distinct_reviewers if r != author}

    approved = len(distinct_reviewers) >= 2 and len(non_author_reviewers) >= 1

    reason = (
        "tier1: 2 distinct reviewers with >=1 non-author"
        if approved
        else f"tier1: insufficient reviewers (distinct={len(distinct_reviewers)}, non-author={len(non_author_reviewers)})"
    )

    entry = AuditLogEntry(
        merge_id=merge_id,
        path_category=category,
        tier=tier,
        reviewers=list(distinct_reviewers),
        author=author,
        approved=approved,
        timestamp=timestamp,
        reason=reason,
    )
    _audit_log.append(entry)

    return approved


def get_audit_log() -> List[AuditLogEntry]:
    """Return copy of audit log."""
    return list(_audit_log)


def clear_audit_log() -> None:
    """Clear audit log (for testing)."""
    _audit_log.clear()
