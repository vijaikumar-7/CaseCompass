import json
import os

RULES_FILE = "data/rules.json"

DEFAULT_RULES = {
    "required_documents": [
        "Hardship Letter",
        "Pay Stub / Income Proof",
        "Mortgage Statement",
        "Government ID"
    ],
    "completeness_penalties": {
        "Hardship Letter": -30,
        "Pay Stub / Income Proof": -25,
        "Mortgage Statement": -20,
        "Government ID": -15
    },
    "priority_weights": {
        "base_score": 20,
        "severe_hardship_boost": 20,
        "high_delinquency_boost": 20,
        "missing_multiple_docs_boost": 20,
        "low_confidence_boost": 10,
        "complete_packet_reduction": -10
    },
    "thresholds": {
        "high_delinquency_amount": 5000,
        "low_confidence_threshold": 0.70
    },
    "severe_hardship_keywords": [
        "job loss", 
        "medical", 
        "disaster", 
        "divorce"
    ],
    "sla_days": {
        "healthy_max": 2,
        "watch_max": 5
    }
}

def load_rules() -> dict:
    """Loads rules from JSON, falls back to defaults if not found or invalid."""
    if not os.path.exists(RULES_FILE):
        save_rules(DEFAULT_RULES)
        return DEFAULT_RULES
        
    try:
        with open(RULES_FILE, "r") as f:
            rules = json.load(f)
            # Basic validation to ensure all root keys exist
            for key in DEFAULT_RULES.keys():
                if key not in rules:
                    rules[key] = DEFAULT_RULES[key]
            return rules
    except (json.JSONDecodeError, IOError):
        save_rules(DEFAULT_RULES)
        return DEFAULT_RULES

def save_rules(rules: dict):
    """Saves the provided rules dictionary to the JSON file."""
    os.makedirs(os.path.dirname(RULES_FILE), exist_ok=True)
    with open(RULES_FILE, "w") as f:
        json.dump(rules, f, indent=4)
        
def reset_to_defaults():
    """Overwrites the current rules file with default settings."""
    save_rules(DEFAULT_RULES)
