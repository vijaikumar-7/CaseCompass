from typing import Dict, Any
import copy
from src.utils import Case
from src.scoring import score_case

def simulate_what_if(original_case: Case, overrides: Dict[str, Any]) -> Case:
    """
    Takes an existing Case, clones it in memory, applies the dict of overrides,
    and runs the scoring algorithm purely to return a mocked What-If result.
    Does NOT affect the database.
    """
    sim_case = copy.deepcopy(original_case)
    
    # Apply overrides (document toggles or text parameter changes)
    if "documents_received" in overrides:
        sim_case.documents_received = overrides["documents_received"]
        
    if "delinquency_amount" in overrides:
        sim_case.delinquency_amount = overrides["delinquency_amount"]
        
    if "hardship_reason" in overrides:
        sim_case.hardship_reason = overrides["hardship_reason"]
        
    if "extraction_confidence_avg" in overrides:
        sim_case.extraction_confidence_avg = overrides["extraction_confidence_avg"]
        
    # Rescore the cloned case instance using the localized engine
    simulated_result = score_case(sim_case)
    
    return simulated_result
