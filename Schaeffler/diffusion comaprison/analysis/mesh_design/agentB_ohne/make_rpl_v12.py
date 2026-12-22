"""[OPUS] ICEM replay script for mesh-v10 (design_v12): make_rpl_v11's generator with design_v12's column laws.
usage: python make_rpl_v12.py OUTDIR"""
import os, sys
import design_v12                              # patches design_v11.make_FK before the generator uses it
import make_rpl_v11 as M
M.TPL = M.TPL.replace("OHNE_B11", "OHNE_B12").replace("_ohneb11", "_ohneb12").replace("OHNEB11", "OHNEB12").replace("mesh-v9 = v8 H-grid + the Simulation 2 gap box", "mesh-v10 = mesh-v9 with 8 um film cells in the feed lane")
M.main("V_v12.npy", sys.argv[1])
p = os.path.join(sys.argv[1], "build_OHNE_B11.rpl"); os.replace(p, p.replace("B11", "B12"))
