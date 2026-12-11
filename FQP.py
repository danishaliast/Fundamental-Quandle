import ast
from pathlib import Path
from datetime import datetime
from time import perf_counter


# ==========================================
# FILE PATHS
# ==========================================

SCRIPT_DIR = Path(__file__).resolve().parent

INPUT_FILE = SCRIPT_DIR / "PD_3-16.txt"
OUTPUT_FILE = SCRIPT_DIR / "FQP_3-16.txt"
SUMMARY_FILE = SCRIPT_DIR / "FQP_3-16_Summary.txt"

if not INPUT_FILE.is_file():
    raise FileNotFoundError(f"Input file not found: {INPUT_FILE}")


# ==========================================
# FUNDAMENTAL QUANDLE FROM PD
# ==========================================

def fundamental_quandle_from_pd(pd):

    if not pd:
        return [], []

    labels = sorted({x for crossing in pd for x in crossing})
    n = len(pd)

    if len(labels) != 2 * n:
        raise ValueError("Invalid number of PD labels")

    if labels != list(range(labels[0], labels[-1] + 1)):
        raise ValueError("PD labels must be consecutive")

    succ = dict(zip(labels, labels[1:] + labels[:1]))

    under_in = {a for a, b, c, d in pd}
    under_out = {c for a, b, c, d in pd}

    arc_of = {}
    visited = set()
    arcs = []

    for start in sorted(under_out):

        if start in visited:
            continue

        path = []
        cur = start

        while cur not in visited:

            path.append(cur)
            visited.add(cur)

            if cur in under_in:
                break

            cur = succ[cur]

        idx = len(arcs)
        arcs.append(path)

        for label in path:
            arc_of[label] = idx

    generators = [f"x{i+1}" for i in range(len(arcs))]
    relations = []

    for a, b, c, d in pd:

        xin = generators[arc_of[a]]
        xout = generators[arc_of[c]]
        xover = generators[arc_of[b]]

        if succ[d] == b:
            relations.append(f"{xout} = {xin} ▷ {xover}")
        else:
            relations.append(f"{xout} = {xin} ◁ {xover}")

    relations.sort(
        key=lambda r: int(r.split("=")[0].strip()[1:])
    )

    return generators, relations


# ==========================================
# OUTPUT FORMATTING
# ==========================================

WIDTH_KNOT = 16
WIDTH_GEN = 14

HEADER = (
    f"{'Knots':<{WIDTH_KNOT}}"
    f"{'Generators':<{WIDTH_GEN}}"
    f"Relations\n"
)


# ==========================================
# START COMPUTATION
# ==========================================

start_datetime = datetime.now().astimezone()
start_time = perf_counter()

total = 0
successful = 0
failed = 0


# ==========================================
# PROCESS KNOTS
# ==========================================

with open(INPUT_FILE, "r", encoding="utf-8") as infile, \
     open(OUTPUT_FILE, "w", encoding="utf-8") as outfile:

    outfile.write(HEADER)

    for line_number, line in enumerate(infile, start=1):

        if not line.strip():
            continue

        total += 1

        try:

            index, name, pd = ast.literal_eval(line.strip())

            generators, relations = fundamental_quandle_from_pd(pd)

            outfile.write(
                f"{name:<{WIDTH_KNOT}}"
                f"{len(generators):<{WIDTH_GEN}}"
                f"{', '.join(relations)}\n"
            )

            successful += 1

        except Exception as e:

            outfile.write(
                f"ERROR (line {line_number}): {e}\n"
            )

            failed += 1

        if total % 1000 == 0:

            outfile.flush()

            print(
                f"Processed: {total:,} | "
                f"Successful: {successful:,} | "
                f"Failed: {failed:,}"
            )


# ==========================================
# COMPUTATION TIME
# ==========================================

end_time = perf_counter()

elapsed = end_time - start_time

hours = int(elapsed // 3600)
minutes = int((elapsed % 3600) // 60)
seconds = elapsed % 60

elapsed_formatted = (
    f"{hours:02d}:{minutes:02d}:{seconds:06.3f}"
)


# ==========================================
# WRITE SEPARATE SUMMARY FILE
# ==========================================

summary = f"""
FUNDAMENTAL QUANDLE COMPUTATION SUMMARY
==================================================

Total computation time
Total seconds:          {elapsed:.3f}
Total minutes:          {elapsed / 60:.3f}

Total knots processed:  {total:,}
Successful:             {successful:,}
Failed:                 {failed:,}

==================================================
"""

with open(SUMMARY_FILE, "w", encoding="utf-8") as summary_file:
    summary_file.write(summary)


# ==========================================
# FINAL CONSOLE SUMMARY
# ==========================================

print(f"\nResults: {OUTPUT_FILE}")
print(f"Summary: {SUMMARY_FILE}")