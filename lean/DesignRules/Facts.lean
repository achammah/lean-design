import DesignRules.Basic

/-! The facts that the theorems of Checks.lean state. -/

namespace DesignRules.Facts
open DesignRules

/-- The rules whose numbers are all typed: each is the citation of a value or a typed number. -/
def valuesDone : List RuleId := [
  .AFFORD_1, .AFFORD_2, .AFFORD_3, .AFFORD_4, .AFFORD_5, .AFFORD_6, .AFFORD_7, .AFFORD_8,
  .AFFORD_9, .AFFORD_10, .AFFORD_11, .AFFORD_12, .AFFORD_13, .AFFORD_14, .AFFORD_15, .AFFORD_16, .AFFORD_17, .CRAFT_1,
  .CRAFT_2, .CRAFT_3, .CRAFT_4, .CRAFT_5, .CRAFT_6, .CRAFT_7, .CRAFT_8, .CRAFT_9,
  .CRAFT_10, .CRAFT_11, .CRAFT_12, .CRAFT_13, .COLOR_1, .COLOR_2, .COLOR_3, .COLOR_4,
  .COLOR_5, .COLOR_6, .COLOR_7, .COLOR_8, .COLOR_9, .COLOR_10, .COLOR_11, .COLOR_12, .COLOR_13, .COLOR_14, .COLOR_15, .COPY_1,
  .COPY_2, .COPY_3, .COPY_4, .COPY_5, .COPY_6, .COPY_7, .COPY_8, .XCON_1, .XCON_2,
  .XCON_3, .XCON_4, .XCON_5, .XCON_6, .XCON_7, .XCON_8, .XCON_9, .DATA_1,
  .DATA_2, .DATA_3, .DATA_4, .DATA_5, .DATA_6, .DATA_7, .DATA_8, .DATA_9,
  .DATA_10, .DATA_11, .DATA_12, .DATA_13, .DATA_14, .DATA_15, .DATA_16, .DATA_17, .DENS_1, .DENS_2, .DENS_3, .DENS_4, .DENS_5,
  .DENS_6, .DENS_7, .DENS_8, .DENS_9, .DENS_10, .DENS_11, .DEPTH_1, .DEPTH_2,
  .DEPTH_3, .DEPTH_4, .DEPTH_5, .DLG_1, .DLG_2, .DLG_3, .DLG_4, .DLG_5,
  .DLG_6, .DLG_7, .DLG_8, .DLG_9, .DLG_10, .EMPTY_1, .EMPTY_2, .EMPTY_3, .EMPTY_4, .EMPTY_5, .ERR_1,
  .ERR_2, .ERR_3, .ERR_4, .ERR_5, .ERR_6, .ERR_7, .ERR_8, .ERR_9, .ERR_10, .FEED_1,
  .FEED_2, .FEED_3, .FEED_4, .FEED_5, .FEED_6, .FEED_7, .FEED_8, .FEED_9, .FEED_10, .FEED_11, .FEED_12, .FEED_13, .FEED_14, .FEED_15, .FEED_16,
  .FORM_1, .FORM_2, .FORM_3, .FORM_4, .FORM_5, .FORM_6, .FORM_7, .FORM_8,
  .FORM_9, .FORM_10, .FORM_11, .FORM_12, .FORM_13, .FORM_14, .FORM_15, .FORM_16, .FORM_17, .GEST_1, .GEST_2, .GEST_3, .GEST_4, .GEST_5,
  .GEST_6, .GEST_7, .HIER_1, .HIER_2, .HIER_3, .HIER_4, .HIER_5, .HIER_6,
  .HIER_7, .HIER_8, .HIER_9, .HIER_10, .HIER_11, .HIER_12, .HIER_13, .LAY_1, .LAY_2,
  .LAY_3, .LAY_4, .LAY_5, .LAY_6, .LAY_7, .LAY_8, .LAY_9, .LAY_10,
  .LAY_11, .LAY_12, .LAY_13, .LAY_14, .LAY_15, .LAY_16, .LAY_17, .LAY_18, .LAY_19, .NAV_1, .NAV_2, .NAV_3, .NAV_4, .NAV_5, .NAV_6, .NAV_7,
  .NAV_8, .NAV_9, .NAV_10, .NAV_11, .NAV_12, .NAV_13, .NAV_14, .NAV_15, .NAV_16, .NAV_17, .PERF_1, .PERF_2, .PERF_3, .PERF_4, .PERF_5, .PERF_6, .PERF_7, .PERF_8, .PERF_9, .METH_1,
  .METH_2, .METH_3, .METH_4, .METH_5, .METH_6, .METH_7, .METH_8, .METH_9,
  .METH_10, .SPACE_1, .SPACE_2, .SPACE_3, .SPACE_4, .SPACE_5, .SPACE_6, .SPACE_7, .TABLE_1,
  .TABLE_2, .TABLE_3, .TABLE_4, .TABLE_5, .TABLE_6, .TABLE_7, .TABLE_8, .TABLE_9, .TYPE_1, .TYPE_2,
  .TYPE_3, .TYPE_4, .TYPE_5, .TYPE_6, .TYPE_7, .TYPE_8, .TYPE_9, .A11Y_1, .A11Y_2, .A11Y_3, .A11Y_4, .A11Y_5, .A11Y_6, .A11Y_7, .A11Y_8, .LOC_1, .LOC_2, .LOC_3, .SHOW_1, .SHOW_2, .SHOW_3, .CHOICE_1, .CHOICE_2, .CHOICE_3, .CHOICE_4, .CHOICE_5, .CHOICE_6, .CHOICE_7, .CHOICE_8, .CHOICE_9, .GEN_1, .GEN_2, .GEN_3, .DIAG_1, .DIAG_2, .DIAG_3, .DIAG_4, .COMP_1, .COMP_2, .COMP_3, .COMP_4, .COMP_5, .COMP_6, .COMP_7, .COMP_8, .COMP_9, .COMP_10, .COMP_11, .COMP_12, .COMP_13
]

/-- The pairs that one family joins only through a third value, while the text states no relation between the two. -/
def apartToday : List (ValueId × ValueId) := [
]

/-- The pairs of values that conflict today: the same thing, scopes that overlap, other numbers, and neither refines the other. -/
def conflictsToday : List (ValueId × ValueId) := [

]

end DesignRules.Facts
