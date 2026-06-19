from ocpa.objects.log.importer.ocel import factory as ocel_import_factory
from ocpa.visualization.log.variants import factory as variants_visualization_factory

from src.summarization import (
    summarization_selection as SS,
    intra_variant_summarization as IAVS,
    inter_variant_summarization as IEVS,
)
from src.generation import (
    inter_variant_generation as IEVG,
    intra_variant_generation as IAVG,
)
from src.visualization import (
    super_variant_hierarchy as SVH,
    super_variant_visualization as SVV,
)
import src.visualization.super_variant_visualization as SVV
from src.model import (
    input_extraction_definition as IED,
    super_variant_definition as SVD,
)

if __name__ == "__main__":
    MODE = 9

    """
    lanes_1 = []
elements = [SVD.InteractionConstruct("D",1,IED.BasePosition(0,2), 2)]
realization = SVD.SuperLane(0,"realization_0", "customers", elements, "1", 1, [])
lanes_1.append(SVD.SuperLane(0,"customers_1", "customers",elements,"1",1,[realization]))

elements = [SVD.InteractionConstruct("D",1,IED.BasePosition(0,2), 2), SVD.CommonConstruct("G",1,IED.BasePosition(0,3),3), SVD.InteractionConstruct("G",1,IED.BasePosition(0,4),4)]
realization = SVD.SuperLane(0,"realization_0", "items", elements, "1", 1, [])
lanes_1.append(SVD.SuperLane(1,"items_1", "items",elements,"1",1,[realization]))

elements = [SVD.InteractionConstruct("D",1,IED.BasePosition(0,2), 2), SVD.CommonConstruct("F",1,IED.BasePosition(0,3),3), SVD.InteractionConstruct("G",1,IED.BasePosition(0,4),4)]
realization = SVD.SuperLane(0,"realization_0", "items", elements, "1", 1, [])
lanes_1.append(SVD.SuperLane(2,"items_2", "items",elements,"1",1,[realization]))

elements = [SVD.CommonConstruct("A",1,IED.BasePosition(0,0),0), SVD.CommonConstruct("B",1,IED.BasePosition(0,1),1), SVD.InteractionConstruct("D",1,IED.BasePosition(0,2), 2), SVD.CommonConstruct("E",1,IED.BasePosition(0,3),3)]
realization = SVD.SuperLane(0,"realization_0", "orders", elements, "1", 1, [])
lanes_1.append(SVD.SuperLane(3,"orders_1", "orders",elements,"1",1,[realization]))

interaction_points_1 = [IED.InteractionPoint("D", [0,1,2,3], {"customers","items","orders"},2,[IED.BasePosition(0,2),IED.BasePosition(0,2),IED.BasePosition(0,2),IED.BasePosition(0,2)]), IED.InteractionPoint("G", [1,2], {"items"},4,[IED.BasePosition(0,4),IED.BasePosition(0,4)])]

super_variant_1 = SVD.SuperVariant(tuple()+(1,),lanes_1, {"customers","items","orders"}, interaction_points_1, 0.5)

lanes_2 = []
elements = [SVD.InteractionConstruct("C",1,IED.BasePosition(0,2), 2)]
realization = SVD.SuperLane(0,"realization_0", "customers", elements, "1", 1, [])
lanes_2.append(SVD.SuperLane(5,"customers_1", "customers",elements,"1",1,[realization]))

elements = [SVD.InteractionConstruct("C",1,IED.BasePosition(0,2), 2), SVD.CommonConstruct("G",1,IED.BasePosition(0,3),3), SVD.InteractionConstruct("G",1,IED.BasePosition(0,4),4)]
realization = SVD.SuperLane(0,"realization_0", "items", elements, "1", 1, [])
lanes_2.append(SVD.SuperLane(6,"items_1", "items",elements,"1",1,[realization]))

elements = [SVD.InteractionConstruct("C",1,IED.BasePosition(0,2), 2), SVD.CommonConstruct("G",1, IED.BasePosition(0,3),3), SVD.InteractionConstruct("G",1,IED.BasePosition(0,4),4)]
realization = SVD.SuperLane(0,"realization_0", "items", elements, "1", 1, [])
lanes_2.append(SVD.SuperLane(7,"items_2", "items",elements,"1",1,[realization]))

elements = [SVD.CommonConstruct("A",1,IED.BasePosition(0,0),0), SVD.CommonConstruct("B",1,IED.BasePosition(0,1),1), SVD.InteractionConstruct("C",1,IED.BasePosition(0,2), 2), SVD.CommonConstruct("E",1,IED.BasePosition(0,3),3)]
realization = SVD.SuperLane(0,"realization_0", "orders", elements, "1", 1, [])
lanes_2.append(SVD.SuperLane(8,"orders_1", "orders",elements,"1",1,[realization]))

interaction_points_2 = [IED.InteractionPoint("C", [5,6,7,8], {"customers","items","orders"},2,[IED.BasePosition(0,2),IED.BasePosition(0,2),IED.BasePosition(0,2),IED.BasePosition(0,2)]), IED.InteractionPoint("G", [6,7], {"items"},4,[IED.BasePosition(0,4),IED.BasePosition(0,4)])]

super_variant_2 = SVD.SuperVariant(tuple()+(2,),lanes_2, {"customers","items","orders"}, interaction_points_2, 0.5)

SVV.visualize_super_variant(super_variant_1, mode= SVV.Mode.NO_FREQUENCY)
SVV.visualize_super_variant(super_variant_2, mode= SVV.Mode.NO_FREQUENCY)

super_variant = IEVS.inter_variant_summarization(super_variant_1,super_variant_2,[(0,5),(1,6),(2,7),(3,8)], False, False)

for interaction_point in super_variant.interaction_points:
    print(interaction_point)

#print(super_variant)
SVV.visualize_super_variant(super_variant, mode=SVV.Mode.NO_FREQUENCY)
    """

    filename = "../data/Presentation_Example.jsonocel"
    ocel = ocel_import_factory.apply(file_path=filename)

    variant_layouting = variants_visualization_factory.apply(ocel)
    for i in range(len(ocel.variants)):
        extracted_variant = IED.extract_lanes(
            variant_layouting[ocel.variants[i]], ocel.variant_frequencies[i]
        )
        SVV.visualize_variant(extracted_variant, i)

    all_summarizations, per_variant_dict, per_encoding_dict = (
        IAVG.complete_intra_variant_summarization_from_variants(
            ocel, list(zip(ocel.variants[:4], ocel.variant_frequencies[:4]))
        )
    )
    summarizations = SS.intra_variant_summarization_selection(
        all_summarizations, per_variant_dict, per_encoding_dict
    )

    SVV.visualize_super_variant(
        all_summarizations[0][1][1][0].to_super_variant(tuple() + (0,))
    )
    SVV.visualize_super_variant(
        all_summarizations[1][1][1][0].to_super_variant(tuple() + (1,))
    )
    SVV.visualize_super_variant(
        all_summarizations[2][1][1][0].to_super_variant(tuple() + (1,))
    )
    SVV.visualize_super_variant(
        all_summarizations[3][1][1][0].to_super_variant(tuple() + (1,))
    )

    super_variant_1, cost = IEVS.join_super_variants(
        all_summarizations[0][1][1][0].to_super_variant(tuple() + (0,)),
        all_summarizations[1][1][1][0].to_super_variant(tuple() + (1,)),
        False,
        False,
    )
    super_variant_2, cost = IEVS.join_super_variants(
        all_summarizations[2][1][1][0].to_super_variant(tuple() + (0,)),
        super_variant_1,
        False,
        False,
    )
    SVV.visualize_super_variant(super_variant_1, mode=SVV.Mode.NO_FREQUENCY)
    SVV.visualize_super_variant(super_variant_2, mode=SVV.Mode.NO_FREQUENCY)

    # super_variant_3, cost = IEVS.join_super_variants(super_variant_1, super_variant_2,True, False)
    # SVV.visualize_super_variant(super_variant_3, mode=SVV.Mode.ACTIVITY_FREQUENCY)
    pass
