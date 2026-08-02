# -*- coding: utf-8 -*-
"""Add multi-label classification columns to programs.csv.

Labels separated by '|'; programmes spanning classes carry every applicable
label and are counted once per label in cross-tabulations (author decision,
Aug 2026). propulsion: combustion / fuel_cell / hybrid / na (non-propulsion
projects). fuel_state: LH2 / GH2 / na. scale_class: subMW (<1 MW),
MW (1-3 MW), multiMW (>3 MW or airliner-class); combustion engines classed by
shaft-power equivalent.
"""
import pandas as pd
from pathlib import Path

BASE = Path(__file__).resolve().parent.parent
df = pd.read_csv(BASE / "data" / "programs.csv")

C = {  # program -> (propulsion, fuel_state, scale_class)
    "Tu-155": ("combustion", "LH2", "multiMW"),
    "Cryoplane": ("combustion", "LH2", "multiMW"),
    "Fuel Cell Demonstrator": ("fuel_cell", "GH2", "subMW"),
    "Phantom Eye": ("combustion", "LH2", "subMW"),
    "HY4": ("fuel_cell", "GH2|LH2", "subMW"),
    "ZEROe": ("combustion|fuel_cell", "LH2", "multiMW"),
    "Universal Hydrogen": ("fuel_cell", "GH2|LH2", "MW"),
    "ZA600": ("fuel_cell", "GH2", "subMW"),
    "ZA2000": ("fuel_cell", "LH2", "multiMW"),
    "Project Fresson": ("fuel_cell", "GH2", "subMW"),
    "APUS i-2": ("combustion", "GH2", "subMW"),
    "D328 H2 demonstrator": ("fuel_cell", "LH2", "MW"),
    "Fokker Next Gen": ("combustion", "LH2", "multiMW"),
    "BYA-1": ("fuel_cell", "GH2", "MW"),
    "Stralis B1900D": ("fuel_cell", "LH2", "MW"),
    "Sirius Jet": ("fuel_cell", "LH2", "MW"),
    "RR-easyJet H2": ("combustion", "GH2|LH2", "multiMW"),
    "HySIITE": ("combustion", "LH2", "multiMW"),
    "RISE H2 element": ("combustion", "LH2", "multiMW"),
    "FlyZero": ("combustion|fuel_cell", "LH2", "multiMW"),
    "Clean Aviation HPA": ("combustion|fuel_cell", "LH2|GH2", "multiMW"),
    "HYDEA": ("combustion", "LH2|GH2", "MW"),
    "CAVENDISH": ("combustion", "LH2|GH2", "multiMW"),
    "TROPHY": ("combustion", "LH2", "MW"),
    "fLHYing Tank": ("na", "LH2", "na"),
    "FASTER-H2": ("na", "LH2", "na"),
    "H2ELIOS": ("na", "LH2", "na"),
    "NEWBORN": ("fuel_cell", "LH2", "MW"),
    "HyPoTraDe": ("hybrid", "GH2", "subMW"),
    "FAME": ("fuel_cell", "LH2", "MW"),
    "HEROPS": ("fuel_cell", "LH2", "MW"),
    "HERA H2 use-case": ("fuel_cell", "LH2", "MW"),
    "ENABLEH2": ("combustion", "LH2", "na"),
    "FLHYSAFE": ("fuel_cell", "GH2", "subMW"),
    "Hydrogen Capability Network": ("na", "LH2", "na"),
    "RX1E-FC manned demo": ("fuel_cell", "GH2", "subMW"),
    "Lingque-H": ("fuel_cell", "GH2", "subMW"),
    "RX4HE": ("combustion", "GH2", "subMW"),
    "AEP100 H2 turboprop": ("combustion", "GH2", "MW"),
    "China H2 aviation roadmap": ("combustion|fuel_cell", "na", "na"),
    "Kawasaki H2 core tech": ("combustion", "LH2", "na"),
    "METI next-gen aircraft": ("combustion|fuel_cell", "LH2", "multiMW"),
    "JAXA H2 research": ("combustion", "LH2", "na"),
    "KAI 19-seat FC commuter R&D": ("fuel_cell", "na", "MW"),
    "H2GEAR": ("fuel_cell", "LH2", "MW"),
    "H2FlyGHT": ("fuel_cell", "LH2", "MW"),
    "Embraer Energia": ("fuel_cell|combustion", "na", "MW"),
    "MTU Flying Fuel Cell": ("fuel_cell", "LH2", "MW"),
    "Airbus UpNext Cryoprop": ("na", "LH2", "MW"),
    "Conscious Aerospace HAPSS": ("fuel_cell", "LH2", "MW"),
    "NASA CHEETA": ("fuel_cell", "LH2", "multiMW"),
    "ZeroAvia HyperTruck/Q400": ("fuel_cell", "LH2", "MW"),
    "Tu-156": ("combustion", "LH2", "multiMW"),
}

missing = set(df.program) - set(C)
assert not missing, f"unclassified: {missing}"
df["propulsion"] = df.program.map(lambda p: C[p][0])
df["fuel_state"] = df.program.map(lambda p: C[p][1])
df["scale_class"] = df.program.map(lambda p: C[p][2])
df.to_csv(BASE / "data" / "programs.csv", index=False)
print(f"classified {len(df)} rows")
print(df.propulsion.value_counts().to_dict())
print(df.fuel_state.value_counts().to_dict())
print(df.scale_class.value_counts().to_dict())
