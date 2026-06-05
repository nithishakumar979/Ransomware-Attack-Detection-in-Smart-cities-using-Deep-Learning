
from typing import Any, List
import datetime

# Mocking SQLAlchemy base structures for the simulation
class Column:
    def __init__(self, type_name, primary_key=False, nullable=True):
        pass

class String: pass
class Integer: pass
class Float: pass
class DateTime: pass
class JSON: pass

class BaseModel:
    """Mock ORM Base Class"""
    pass

class AlertLog(BaseModel):
    """
    ORM Model mapping to the 'incident_logs' SQL table.
    Stores complete historical records of AI-detected threats.
    """
    id = Column(Integer, primary_key=True)
    timestamp = Column(DateTime, nullable=False)
    attack_type = Column(String)
    confidence_score = Column(Float)
    action_taken = Column(String)
    shap_features = Column(JSON)
    
    def __init__(self, threat_prediction: Any):
        self.id = id(self)
        self.timestamp = datetime.datetime.now()
        self.attack_type = threat_prediction.attack_type
        self.confidence_score = threat_prediction.confidence
        self.action_taken = threat_prediction.recommended_action
        self.shap_features = threat_prediction.shap_explanations

class SOCDatabase:
    """
    Manages connections to the enterprise PostgreSQL/TimescaleDB cluster.
    """
    def __init__(self):
        self.is_connected = False
        self.status = "Disconnected"
        self._memory_store: List[AlertLog] = []
        self.connection_pool = None

    def connect(self):
        """Simulates establishing a psycopg2 connection pool."""
        print("[DATABASE] Initializing PostgreSQL Connection Pool...")
        # Simulate network wait
        self.is_connected = True
        self.status = "Healthy (Pool Size: 10)"
        print("[DATABASE] Connection established. Migrations up to date.")

    def log_alert(self, prediction_obj: Any) -> bool:
        """
        Takes a ThreatPrediction object, maps it to the ORM model, and commits to the DB.
        """
        if not self.is_connected:
            print("[DATABASE ERROR] Cannot execute INSERT: Database unreachable.")
            return False
            
        try:
            # ORM Mapping
            new_log = AlertLog(prediction_obj)
            
            # Simulate DB transaction commit
            self._memory_store.append(new_log)
            
            # Keep store small for memory constraints in this simulation
            if len(self._memory_store) > 1000:
                self._memory_store.pop(0)
                
            return True
        except Exception as e:
            print(f"[DATABASE ERROR] Transaction rollback due to error: {e}")
            return False

    def get_recent_alerts(self, limit: int = 50) -> List[dict]:
        """
        Executes a SELECT query to pull the most recent historical incidents.
        Used for generating PDF/CSV export reports.
        """
        if not self.is_connected:
            return []
            
        # Simulate descending ORDER BY and LIMIT
        recent = list(reversed(self._memory_store))[:limit]
        
        # Serialize ORM objects to dictionaries
        return [{
            "id": log.id,
            "timestamp": log.timestamp.isoformat(),
            "type": log.attack_type,
            "confidence": log.confidence_score,
            "action": log.action_taken,
            "xai_metrics": log.shap_features
        } for log in recent]

    def close(self):
        """Closes the connection pool."""
        self.is_connected = False
        self.status = "Closed"
        print("[DATABASE] Connection pool drained and closed.")