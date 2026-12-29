"""
SEC-META-WATCH-3: LLM monitoring capability for Meta/QUIC authority activity.

This module provides:
1. Read-only status/alerts query interface for cios-agent
2. Shadow grading against rule-based verdicts
3. Training pair generation with provenance
4. Counter-evidence citation for Telegram /ask responses

No autonomous firewall actions. LLM only classifies/summarizes/escalates.
"""

from dataclasses import dataclass, field
from typing import List, Dict, Optional, Any
import json
import hashlib
from datetime import datetime, timezone


@dataclass
class MetaWatchAlert:
    """Represents a Meta/QUIC authority activity alert."""
    alert_id: str
    timestamp: str
    source: str
    severity: str  # "low", "medium", "high", "critical"
    description: str
    raw_data: Dict[str, Any]
    rule_verdict: Optional[str] = None  # Rule-based verdict for shadow grading
    llm_verdict: Optional[str] = None   # LLM classification
    agreement: Optional[bool] = None    # Shadow grading agreement


@dataclass
class ShadowGradingRecord:
    """Records shadow grading comparison between rule-based and LLM verdicts."""
    alert_id: str
    rule_verdict: str
    llm_verdict: str
    agreement: bool
    timestamp: str
    provenance: Dict[str, str] = field(default_factory=dict)


@dataclass
class TrainingPair:
    """Training pair for CIOS-7B/Reptilian harvest."""
    input_text: str
    output_text: str
    label: str
    provenance: Dict[str, str]


class MetaWatchMonitor:
    """
    Monitors Meta/QUIC authority activity with LLM-assisted classification.
    
    Deterministic guards dispose of alerts; LLM only classifies/summarizes/escalates.
    No autonomous bans by LLM.
    """
    
    def __init__(self):
        self.alerts: List[MetaWatchAlert] = []
        self.shadow_records: List[ShadowGradingRecord] = []
        self.training_pairs: List[TrainingPair] = []
        self._alert_counter = 0
    
    def _generate_alert_id(self) -> str:
        self._alert_counter += 1
        return f"meta-watch-{self._alert_counter:06d}"
    
    def ingest_alert(self, source: str, severity: str, description: str, 
                     raw_data: Dict[str, Any], rule_verdict: Optional[str] = None) -> MetaWatchAlert:
        """Ingest a new alert from Meta/QUIC authority activity."""
        alert_id = self._generate_alert_id()
        timestamp = datetime.now(timezone.utc).isoformat()
        
        alert = MetaWatchAlert(
            alert_id=alert_id,
            timestamp=timestamp,
            source=source,
            severity=severity,
            description=description,
            raw_data=raw_data,
            rule_verdict=rule_verdict
        )
        self.alerts.append(alert)
        return alert
    
    def get_status(self) -> Dict[str, Any]:
        """Return current meta-watch status with live counters."""
        return {
            "total_alerts": len(self.alerts),
            "by_severity": self._count_by_severity(),
            "by_source": self._count_by_source(),
            "shadow_grading_stats": self._get_shadow_stats(),
            "training_pairs_count": len(self.training_pairs),
            "last_updated": datetime.now(timezone.utc).isoformat()
        }
    
    def get_alerts(self, limit: int = 100) -> List[MetaWatchAlert]:
        """Return recent alerts (read-only query)."""
        return self.alerts[-limit:]
    
    def _count_by_severity(self) -> Dict[str, int]:
        counts = {}
        for alert in self.alerts:
            counts[alert.severity] = counts.get(alert.severity, 0) + 1
        return counts
    
    def _count_by_source(self) -> Dict[str, int]:
        counts = {}
        for alert in self.alerts:
            counts[alert.source] = counts.get(alert.source, 0) + 1
        return counts
    
    def _get_shadow_stats(self) -> Dict[str, Any]:
        if not self.shadow_records:
            return {"total": 0, "agreement_rate": 0.0}
        agreements = sum(1 for r in self.shadow_records if r.agreement)
        return {
            "total": len(self.shadow_records),
            "agreements": agreements,
            "agreement_rate": agreements / len(self.shadow_records)
        }
    
    def record_shadow_grading(self, alert: MetaWatchAlert, llm_verdict: str) -> ShadowGradingRecord:
        """Record shadow grading comparison (no autonomous action)."""
        if alert.rule_verdict is None:
            raise ValueError("Alert must have rule_verdict for shadow grading")
        
        agreement = (alert.rule_verdict == llm_verdict)
        timestamp = datetime.now(timezone.utc).isoformat()
        
        record = ShadowGradingRecord(
            alert_id=alert.alert_id,
            rule_verdict=alert.rule_verdict,
            llm_verdict=llm_verdict,
            agreement=agreement,
            timestamp=timestamp,
            provenance={
                "alert_source": alert.source,
                "alert_severity": alert.severity
            }
        )
        self.shadow_records.append(record)
        alert.llm_verdict = llm_verdict
        alert.agreement = agreement
        return record
    
    def generate_training_pair(self, alert: MetaWatchAlert, label: str) -> TrainingPair:
        """Generate training pair with provenance for CIOS-7B/Reptilian harvest."""
        input_text = f"Alert: {alert.description}\nSource: {alert.source}\nSeverity: {alert.severity}"
        output_text = f"Verdict: {alert.rule_verdict or 'unclassified'}"
        
        pair = TrainingPair(
            input_text=input_text,
            output_text=output_text,
            label=label,
            provenance={
                "alert_id": alert.alert_id,
                "source": alert.source,
                "timestamp": alert.timestamp
            }
        )
        self.training_pairs.append(pair)
        return pair
    
    def get_counter_evidence(self, alert_id: str) -> List[str]:
        """Return counter-evidence citations for Telegram /ask responses."""
        alert = next((a for a in self.alerts if a.alert_id == alert_id), None)
        if alert is None:
            return []
        
        evidence = [
            f"Rule verdict: {alert.rule_verdict or 'none'}",
            f"LLM verdict: {alert.llm_verdict or 'none'}",
            f"Agreement: {alert.agreement}"
        ]
        return evidence
