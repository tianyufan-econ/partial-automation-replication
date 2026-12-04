"""O*NET-level core and peripheral exposure for every occupation, from fig_core_periph_onet.py's own onet_measures().

    python3 onet_core_periph.py <code dir: code/measurement> <out csv>
"""
import sys
sys.path.insert(0, sys.argv[1])
sys.argv = [sys.argv[0], sys.argv[2]]
import fig_core_periph_onet as f  # noqa: E402
on = f.onet_measures()
on.to_csv(sys.argv[1], index=True)
print(on.shape, list(on.columns)[:12])
