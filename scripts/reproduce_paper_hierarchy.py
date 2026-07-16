"""Reproduce a paper super-variant figure (e.g. (0, 2, 3, 9)) the way the paper
did: via the cost-based hierarchy generator, NOT a manual left fold.

This mirrors case_study.py MODE 4:
    NESTED_STRUCTURES = False
    generate_super_variant_hierarchy(intra_variant_summarizations, base=2)

The generator clusters the initial super variants by pairwise merge cost and
builds a balanced binary hierarchy. We then search every level of the resulting
hierarchy for the node whose id matches the target, render it, and report its
choice structure (to compare against the paper).

Run from the project root (headless):
    MPLBACKEND=Agg PYTHONPATH=. .venv/bin/python scripts/reproduce_paper_hierarchy.py [a b c ...]

    target indices   the id to look for (default: 0 2 3 9)
Environment:
    NESTED=1   set IEVG.NESTED_STRUCTURES = True (case_study MODE 3); default False
"""
import os
import sys

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

from ocpa.objects.log.importer.ocel import factory as ocel_import_factory
from src.model import super_variant_definition as SVD
from src.model import input_extraction_definition as IED
from src.generation import intra_variant_generation as IAVG
from src.generation import inter_variant_generation as IEVG
from src.summarization import summarization_selection as SS
from src.summarization import inter_lane_alignment as ILA
from src.visualization import super_variant_visualization as SVV


def manual_alignment(super_variant, positions, interactions):
    for i in range(len(super_variant.lanes)):
        super_variant.lanes[i] = manual_alignment_l(super_variant.lanes[i], positions[i])
    for k in range(len(super_variant.interaction_points)):
        super_variant.interaction_points[k].index_in_lanes = interactions[k][0]
        for t in range(len(super_variant.interaction_points[k].exact_positions)):
            super_variant.interaction_points[k].exact_positions[t].set_base_index(
                interactions[k][t]
            )
    return super_variant


def manual_alignment_l(lane, positions):
    for j in range(len(lane.elements)):
        el = lane.elements[j]
        if isinstance(el, (SVD.CommonConstruct, SVD.InteractionConstruct)):
            el.index = positions[j]
            el.position.set_base_index(positions[j])
        elif isinstance(el, (SVD.OptionalConstruct, SVD.ChoiceConstruct)):
            el.index_start = positions[j][0]
            el.position_start.set_base_index(positions[j][0])
            el.index_end = positions[j][1]
            el.position_end.set_base_index(positions[j][1])
            for h in range(len(el.choices)):
                el.choices[h] = manual_alignment_l(el.choices[h], positions[j][2][h])
    return lane

TARGET = tuple(sorted(int(a) for a in sys.argv[1:])) or (0, 2, 3, 9)
IEVG.NESTED_STRUCTURES = os.environ.get("NESTED", "0") == "1"
ILA.ALIGN = False
OUTDIR = os.path.join("visualizations", "SingleSuperVariants")
os.makedirs(OUTDIR, exist_ok=True)

print(f"Target id: {TARGET}   NESTED_STRUCTURES={IEVG.NESTED_STRUCTURES}")

ocel = ocel_import_factory.apply(file_path="./data/p2p.jsonocel")

# --- Intra-variant summarization + selection (case_study.py lines 95-106) ---
all_sum, per_variant_dict, per_encoding_dict = (
    IAVG.complete_intra_variant_summarization_from_process(ocel)
)
intra = SS.intra_variant_summarization_selection(
    all_sum, per_variant_dict, per_encoding_dict
)
for i in range(10):
    intra[i].frequency = ocel.variant_frequencies[i]
intra = intra[:10]
print("Initial super-variant ids:", [sv.id for sv in intra])

# --- Cost-based hierarchy generation (balanced binary tree, base=2) ---
hierarchies, finals = IEVG.generate_super_variant_hierarchy(intra, base=2)

# --- Collect every node across all levels of the hierarchy ---
# hierarchies is a list (one dict per class); each dict maps level -> (entries, cost)
# each entry is a 3-tuple (super_variant, left_child, right_child)
nodes = {}  # id -> super_variant
for class_dict in hierarchies:
    for level, (entries, _cost) in class_dict.items():
        for entry in entries:
            sv = entry[0]
            nodes[sv.id] = sv

print("\nAll node ids produced by the hierarchy:")
for nid in sorted(nodes, key=lambda t: (len(t), t)):
    print("   ", nid)


def print_choices(sv):
    for lane in sv.lanes:
        for el in lane.elements:
            if isinstance(el, SVD.GeneralChoiceStructure):
                opts = [
                    [getattr(e, "activity", type(e).__name__) for e in o.elements]
                    for o in el.choices
                ]
                print(f"    lane '{lane.object_type}' (card={lane.cardinality}): "
                      f"{len(el.choices)} options -> {opts}")


def render(sv):
    fig, ax = plt.subplots(figsize=(20, 10))
    # ACTIVITY_FREQUENCY shows the per-activity percentage on each chevron/choice
    # branch (e.g. the "50.0%" on Approve/Delegate in the paper figure).
    ax, width, height = SVV.arrange_super_variant(
        sv, ax, 0, 0, "*", SVV.Mode.ACTIVITY_FREQUENCY, 9, 9, 13
    )
    ax.set_aspect("equal")
    ax.set_xlim(-30, width + 2)
    ax.set_ylim(-2, height + 2)
    plt.axis("off")
    path = os.path.join(OUTDIR, f"SuperVariant_{sv.id}.svg")
    fig.savefig(path, bbox_inches="tight")
    plt.close(fig)
    return path


if TARGET in nodes:
    sv = nodes[TARGET]

    # After getting sv = nodes[TARGET], print the structure:
    for i, lane in enumerate(sv.lanes):
        elements_desc = []
        for j, el in enumerate(lane.elements):
            if hasattr(el, 'activity'):
                elements_desc.append(f"[{j}] '{el.activity}'")
            else:
                elements_desc.append(f"[{j}] Choice({len(el.choices)} branches)")
        print(f"Lane {i} ({lane.object_type}): {', '.join(elements_desc)}")

    for k, ip in enumerate(sv.interaction_points):
        lanes_info = ip.interaction_lanes
        pos_info = [p.get_base_index() for p in ip.exact_positions]
        print(f"IP[{k}] '{ip.activity_name}' lanes={lanes_info} "
              f"exact_positions={pos_info} index_in_lanes={ip.index_in_lanes}")

    print(f"\nFOUND target {TARGET}. Choice structure:")
    print_choices(sv)

    if TARGET == (0, 2, 3, 9):
        # Manual alignment positions matching the paper figure layout.
        # Lane order: 0=goods_receipt, 1=invoice_receipt, 2=material,
        #             3=payment, 4=purchase_order, 5=purchase_req, 6=quotation
        positions = [
            [5, 6, 7, 8],               # goods receipt: 4 commons
            [6, 7, 8],                   # invoice receipt: 3 commons
            [0, [1, 1, [[1], [1]]]],        # material: 1 common + 1 choice(Delegate/Approve)
            [8],                           # payment: 1 common
            [3, 4, 5, 8],                 # purchase_order: 4 commons
            [0, [1, 1, [[1], [1]]], 2],     # purchase_req: 1 common + 1 choice + 1 common
            [2, 3, 4],                      # quotation: 3 commons
        ]
        interactions = [
            [0, 0],                # Create Purchase Requisition (purchase_req, material)
            [6, 6],              # Create Invoice Receipt (invoice_receipt, goods_receipt)
            [2, 2],                # Create Request for Quotation (quotation, purchase_req)
            [3, 3],                # Create Purchase Order (quotation, purchase_order)
            [1, 1],                # Delegate Purchase Req Approval (purchase_req, material)
            [1, 1],                # Approve Purchase Req (purchase_req, material)
            [7, 7],              # Perform Two-Way Match (invoice_receipt, goods_receipt)
            [5, 5],               # Create Goods Receipt (purchase_order@10, goods_receipt@8)
            [4, 4],                # Approve Purchase Order (quotation, purchase_order)
            [8, 8, 8, 8],      # Execute Payment (purchase_order, payment, invoice, goods)
        ]

    elif TARGET == (0, 2):
        # Manual alignment positions matching the paper figure layout.
        # Lane order: 0=goods_receipt, 1=invoice_receipt, 2=material,
        #             3=payment, 4=purchase_order, 5=purchase_req, 6=quotation
        positions = [
            [5, 6, 7, 8],               # goods receipt: 4 commons
            [6, 7, 8],                   # invoice receipt: 3 commons
            [0, 1],        # material: 1 common + 1 choice(Delegate/Approve)
            [8],                           # payment: 1 common
            [3, 4, 5, 8],                 # purchase_order: 4 commons
            [0, 1, 2],     # purchase_req: 1 common + 1 choice + 1 common
            [2, 3, 4],                      # quotation: 3 commons
        ]
        interactions = [
            [0, 0],                # Create Purchase Requisition (purchase_req, material)
            [6, 6],              # Create Invoice Receipt (invoice_receipt, goods_receipt)
            [2, 2],                # Create Request for Quotation (quotation, purchase_req)
            [3, 3],                # Create Purchase Order (quotation, purchase_order)
            [1, 1],                # Approve Purchase Req (purchase_req, material)
            [7, 7],              # Perform Two-Way Match (invoice_receipt, goods_receipt)
            [5, 5],               # Create Goods Receipt (purchase_order@10, goods_receipt@8)
            [4, 4],                # Approve Purchase Order (quotation, purchase_order)
            [8, 8, 8, 8],      # Execute Payment (purchase_order, payment, invoice, goods)
        ]

    elif TARGET == (3, 9):
        # Manual alignment positions matching the paper figure layout.
        # Lane order: 0=goods_receipt, 1=invoice_receipt, 2=material,
        #             3=payment, 4=purchase_order, 5=purchase_req, 6=quotation
        positions = [
            [5, 6, 7, 8],               # goods receipt: 4 commons
            [6, 7, 8],                   # invoice receipt: 3 commons
            [0, 1],        # material: 1 common + 1 choice(Delegate/Approve)
            [8],                           # payment: 1 common
            [3, 4, 5, 8],                 # purchase_order: 4 commons
            [0, 1, 2],     # purchase_req: 1 common + 1 choice + 1 common
            [2, 3, 4],                      # quotation: 3 commons
        ]
        interactions = [
            [0, 0],                # Create Purchase Requisition (purchase_req, material)
            [6, 6],              # Create Invoice Receipt (invoice_receipt, goods_receipt)
            [2, 2],                # Create Request for Quotation (quotation, purchase_req)
            [3, 3],                # Create Purchase Order (quotation, purchase_order)
            [1, 1],                # Approve Purchase Req (purchase_req, material)
            [7, 7],              # Perform Two-Way Match (invoice_receipt, goods_receipt)
            [5, 5],               # Create Goods Receipt (purchase_order@10, goods_receipt@8)
            [4, 4],                # Approve Purchase Order (quotation, purchase_order)
            [8, 8, 8, 8],      # Execute Payment (purchase_order, payment, invoice, goods)
        ]

    elif TARGET == (0,):
        positions = [
            [5, 6, 7, 8],               # goods receipt: 4 commons
            [6, 7, 8],                   # invoice receipt: 3 commons
            [0, 1],        # material: 1 common + 1 choice(Delegate/Approve)
            [8],                           # payment: 1 common
            [3, 4, 5, 8],                 # purchase_order: 4 commons
            [0, 1, 2],     # purchase_req: 1 common + 1 choice + 1 common
            [2, 3, 4],                      # quotation: 3 commons
        ]
        interactions = [
            [0, 0],                # Create Purchase Requisition (purchase_req, material)
            [3, 3],                # Create Purchase Order (quotation, purchase_order)
            [5, 5],               # Create Goods Receipt (purchase_order@10, goods_receipt@8)
            [1, 1],                # Approve Purchase Req (purchase_req, material)
            [2, 2],                # Create Request for Quotation (quotation, purchase_req)
            [4, 4],                # Approve Purchase Order (quotation, purchase_order)
            [6, 6],              # Create Invoice Receipt (invoice_receipt, goods_receipt)
            [7, 7],              # Perform Two-Way Match (invoice_receipt, goods_receipt)
            [8, 8, 8, 8],      # Execute Payment (purchase_order, payment, invoice, goods)
        ]

    elif TARGET == (2,):
        positions = [
            [5, 6, 7, 8],               # goods receipt: 4 commons
            [6, 7, 8],                   # invoice receipt: 3 commons
            [0, 1],        # material: 1 common + 1 choice(Delegate/Approve)
            [8],                           # payment: 1 common
            [3, 4, 5, 8],                 # purchase_order: 4 commons
            [0, 1, 2],     # purchase_req: 1 common + 1 choice + 1 common
            [2, 3, 4],                      # quotation: 3 commons
        ]
        interactions = [
            [0, 0],                # Create Purchase Requisition (purchase_req, material)
            [0, 0],                 # Material 2 stuff
            [3, 3],                # Create Purchase Order (quotation, purchase_order)
            [5, 5],               # Create Goods Receipt (purchase_order@10, goods_receipt@8)
            [1, 1],                # Approve Purchase Req (purchase_req, material)
            [1, 1],
            [2, 2],                # Create Request for Quotation (quotation, purchase_req)
            [4, 4],                # Approve Purchase Order (quotation, purchase_order)
            [6, 6],              # Create Invoice Receipt (invoice_receipt, goods_receipt)
            [7, 7],              # Perform Two-Way Match (invoice_receipt, goods_receipt)
            [8, 8, 8, 8],      # Execute Payment (purchase_order, payment, invoice, goods)
        ]

    elif TARGET == (3,):
        positions = [
            [5, 6, 7, 8],               # goods receipt: 4 commons
            [6, 7, 8],                   # invoice receipt: 3 commons
            [0, 1],        # material: 1 common + 1 choice(Delegate/Approve)
            [8],                           # payment: 1 common
            [3, 4, 5, 8],                 # purchase_order: 4 commons
            [0, 1, 2],     # purchase_req: 1 common + 1 choice + 1 common
            [2, 3, 4],                      # quotation: 3 commons
        ]
        interactions = [
            [0, 0],                # Create Purchase Requisition (purchase_req, material)
            [3, 3],                # Create Purchase Order (quotation, purchase_order)
            [5, 5],               # Create Goods Receipt (purchase_order@10, goods_receipt@8)
            [1, 1],                # Approve Purchase Req (purchase_req, material)
            [2, 2],                # Create Request for Quotation (quotation, purchase_req)
            [4, 4],                # Approve Purchase Order (quotation, purchase_order)
            [6, 6],              # Create Invoice Receipt (invoice_receipt, goods_receipt)
            [7, 7],              # Perform Two-Way Match (invoice_receipt, goods_receipt)
            [8, 8, 8, 8],      # Execute Payment (purchase_order, payment, invoice, goods)
        ]

    elif TARGET == (9,):
        positions = [
            [5, 6, 7, 8],               # goods receipt: 4 commons
            [6, 7, 8],                   # invoice receipt: 3 commons
            [0, 1],        # material: 1 common + 1 choice(Delegate/Approve)
            [8],                           # payment: 1 common
            [3, 4, 5, 8],                 # purchase_order: 4 commons
            [0, 1, 2],     # purchase_req: 1 common + 1 choice + 1 common
            [2, 3, 4],                      # quotation: 3 commons
        ]
        interactions = [
            [0, 0],                # Create Purchase Requisition (purchase_req, material)
            [0, 0],
            [3, 3],                # Create Purchase Order (quotation, purchase_order)
            [5, 5],                # Create Purchase Order (quotation, purchase_order)
            [2, 2],               # Create Goods Receipt (purchase_order@10, goods_receipt@8)
            [1, 1],                # Approve Purchase Req (purchase_req, material)
            [2, 2],                # Create Request for Quotation (quotation, purchase_req)
            [4, 4],                # Approve Purchase Order (quotation, purchase_order)
            [6, 6],              # Create Invoice Receipt (invoice_receipt, goods_receipt)
            [7, 7],              # Perform Two-Way Match (invoice_receipt, goods_receipt)
            [8, 8, 8, 8],      # Execute Payment (purchase_order, payment, invoice, goods)
        ]


    sv = manual_alignment(sv, positions, interactions)

    print("Saved:", render(sv))
else:
    print(f"\nTarget {TARGET} not produced by the hierarchy. "
          f"Closest nodes containing the same indices:")
    tset = set(TARGET)
    for nid in sorted(nodes, key=lambda t: (len(t), t)):
        if tset & set(nid):
            print("   ", nid)
