"""The statistics behind Table A6 on the baseline measure (tab_val_onet.py's functions).

    OUTCSV=<out csv> python3 run_val_onet.py
"""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))  # tab_val_onet.py and style.py, in this folder
sys.argv = ["tab_val_onet.py"]
import tab_val_onet as v
import os, pandas as pd
ROWS = []
t = v.task_frame()
for label, col, binary in [("Importance", "importance", False), ("Frequency", "frequency", False),
                           ("Relevance (share performing)", "relevance", False), ("O*NET core label", "core_label", True),
                           ("Non-AI automation", "has_any_automation", True), ("AI", "has_ai", True)]:
    r = v.association(t, col, binary)
    ROWS.append(dict(measure=label, pooled=r['pooled'], within=r['within'], positive=r['positive']))
    print(f"{label:32s} pooled {r['pooled']:+.3f}  within {r['within']:+.3f}  share positive {r['positive']:.3f}  occupations {r['occupations']}  tasks {r['tasks']}")
a = v.label_auc(t)
print(f"core-label AUC: pooled {a['pooled']:.3f}, within {a['within']:.3f}")
pd.DataFrame(ROWS).to_csv(os.environ['OUTCSV'], index=False)
