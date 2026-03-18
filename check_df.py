from src.storage import get_all_cases
import pandas as pd
cases = get_all_cases()
if not cases:
    print("NO CASES.")
else:
    c = cases[0]
    df = pd.DataFrame([c.__dict__ for c in cases])
    print(df.columns)
    print("SLA STATUS IN C:", 'sla_status' in c.__dict__)
