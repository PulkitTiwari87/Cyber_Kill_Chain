from pydantic import BaseModel
from typing import Optional, Dict, Any, List

class WazuhAlert(BaseModel):
    id: str
    timestamp: str
    rule_id: int
    rule_level: int
    rule_description: str
    agent_id: str
    agent_name: str
    src_ip: Optional[str] = None
    event_type: str = "other"  # auth, network, syscheck
    raw_log: str
    
class AnalyzedEvent(BaseModel):
    alert: WazuhAlert
    kill_chain_stage: str
    probability_score: float
    ioc_matched: bool
    recommended_action: str
    
class KillChainMetrics(BaseModel):
    current_stage: str
    stage_probabilities: Dict[str, float]
    total_events: int
    severity_distribution: Dict[str, int]
    recent_events: List[AnalyzedEvent]
