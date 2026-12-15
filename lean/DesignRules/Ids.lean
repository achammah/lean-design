/-! Every rule of the design library has one constructor here. A rule that is not listed cannot be cited. -/

namespace DesignRules

inductive RuleId where
  | AFFORD_1 | AFFORD_2 | AFFORD_3 | AFFORD_4 | AFFORD_5 | AFFORD_6 | AFFORD_7 | AFFORD_8
  | AFFORD_9 | AFFORD_10 | AFFORD_11 | AFFORD_12 | AFFORD_13 | AFFORD_14 | AFFORD_15 | AFFORD_16 | CRAFT_1
  | CRAFT_2 | CRAFT_3 | CRAFT_4 | CRAFT_5 | CRAFT_6 | CRAFT_7 | CRAFT_8 | CRAFT_9
  | CRAFT_10 | CRAFT_11 | CRAFT_12 | CRAFT_13 | COLOR_1 | COLOR_2 | COLOR_3 | COLOR_4
  | COLOR_5 | COLOR_6 | COLOR_7 | COLOR_8 | COLOR_9 | COLOR_10 | COLOR_11 | COLOR_12 | COPY_1
  | COPY_2 | COPY_3 | COPY_4 | COPY_5 | COPY_6 | COPY_7 | XCON_1 | XCON_2
  | XCON_3 | XCON_4 | XCON_5 | XCON_6 | XCON_7 | XCON_8 | XCON_9 | DATA_1
  | DATA_2 | DATA_3 | DATA_4 | DATA_5 | DATA_6 | DATA_7 | DATA_8 | DATA_9
  | DATA_10 | DATA_11 | DATA_12 | DATA_13 | DATA_14 | DATA_15 | DENS_1 | DENS_2 | DENS_3 | DENS_4 | DENS_5
  | DENS_6 | DENS_7 | DENS_8 | DENS_9 | DENS_10 | DENS_11 | DEPTH_1 | DEPTH_2
  | DEPTH_3 | DEPTH_4 | DEPTH_5 | DLG_1 | DLG_2 | DLG_3 | DLG_4 | DLG_5
  | DLG_6 | DLG_7 | DLG_8 | DLG_9 | EMPTY_1 | EMPTY_2 | EMPTY_3 | EMPTY_4 | ERR_1
  | ERR_2 | ERR_3 | ERR_4 | ERR_5 | ERR_6 | ERR_7 | ERR_8 | ERR_9 | FEED_1
  | FEED_2 | FEED_3 | FEED_4 | FEED_5 | FEED_6 | FEED_7 | FEED_8 | FEED_9 | FEED_10 | FEED_11 | FEED_12 | FEED_13 | FEED_14 | FEED_15
  | FORM_1 | FORM_2 | FORM_3 | FORM_4 | FORM_5 | FORM_6 | FORM_7 | FORM_8
  | FORM_9 | FORM_10 | FORM_11 | FORM_12 | FORM_13 | GEST_1 | GEST_2 | GEST_3 | GEST_4 | GEST_5
  | GEST_6 | GEST_7 | HIER_1 | HIER_2 | HIER_3 | HIER_4 | HIER_5 | HIER_6
  | HIER_7 | HIER_8 | HIER_9 | HIER_10 | HIER_11 | HIER_12 | LAY_1 | LAY_2
  | LAY_3 | LAY_4 | LAY_5 | LAY_6 | LAY_7 | LAY_8 | LAY_9 | LAY_10
  | LAY_11 | LAY_12 | LAY_13 | NAV_1 | NAV_2 | NAV_3 | NAV_4 | NAV_5 | NAV_6 | NAV_7
  | NAV_8 | NAV_9 | PERF_1 | PERF_2 | PERF_3 | PERF_4 | PERF_5 | PERF_6 | PERF_7 | METH_1
  | METH_2 | METH_3 | METH_4 | METH_5 | METH_6 | METH_7 | METH_8 | METH_9
  | METH_10 | SPACE_1 | SPACE_2 | SPACE_3 | SPACE_4 | SPACE_5 | SPACE_6 | SPACE_7 | TABLE_1
  | TABLE_2 | TABLE_3 | TABLE_4 | TABLE_5 | TABLE_6 | TABLE_7 | TYPE_1 | TYPE_2
  | TYPE_3 | TYPE_4 | TYPE_5 | TYPE_6 | TYPE_7 | TYPE_8 | A11Y_1 | A11Y_2 | A11Y_3 | A11Y_4 | A11Y_5 | A11Y_6 | A11Y_7 | LOC_1 | LOC_2 | LOC_3 | SHOW_1 | SHOW_2 | SHOW_3
  deriving DecidableEq

/-- The id as it is printed. -/
def RuleId.name : RuleId → String
  | .AFFORD_1 => "AFFORD-1"
  | .AFFORD_2 => "AFFORD-2"
  | .AFFORD_3 => "AFFORD-3"
  | .AFFORD_4 => "AFFORD-4"
  | .AFFORD_5 => "AFFORD-5"
  | .AFFORD_6 => "AFFORD-6"
  | .AFFORD_7 => "AFFORD-7"
  | .AFFORD_8 => "AFFORD-8"
  | .AFFORD_9 => "AFFORD-9"
  | .AFFORD_10 => "AFFORD-10"
  | .AFFORD_11 => "AFFORD-11"
  | .AFFORD_12 => "AFFORD-12"
  | .AFFORD_13 => "AFFORD-13"
  | .AFFORD_14 => "AFFORD-14"
  | .AFFORD_15 => "AFFORD-15"
  | .AFFORD_16 => "AFFORD-16"
  | .CRAFT_1 => "CRAFT-1"
  | .CRAFT_2 => "CRAFT-2"
  | .CRAFT_3 => "CRAFT-3"
  | .CRAFT_4 => "CRAFT-4"
  | .CRAFT_5 => "CRAFT-5"
  | .CRAFT_6 => "CRAFT-6"
  | .CRAFT_7 => "CRAFT-7"
  | .CRAFT_8 => "CRAFT-8"
  | .CRAFT_9 => "CRAFT-9"
  | .CRAFT_10 => "CRAFT-10"
  | .CRAFT_11 => "CRAFT-11"
  | .CRAFT_12 => "CRAFT-12"
  | .CRAFT_13 => "CRAFT-13"
  | .COLOR_1 => "COLOR-1"
  | .COLOR_2 => "COLOR-2"
  | .COLOR_3 => "COLOR-3"
  | .COLOR_4 => "COLOR-4"
  | .COLOR_5 => "COLOR-5"
  | .COLOR_6 => "COLOR-6"
  | .COLOR_7 => "COLOR-7"
  | .COLOR_8 => "COLOR-8"
  | .COLOR_9 => "COLOR-9"
  | .COLOR_10 => "COLOR-10"
  | .COLOR_11 => "COLOR-11"
  | .COLOR_12 => "COLOR-12"
  | .COPY_1 => "COPY-1"
  | .COPY_2 => "COPY-2"
  | .COPY_3 => "COPY-3"
  | .COPY_4 => "COPY-4"
  | .COPY_5 => "COPY-5"
  | .COPY_6 => "COPY-6"
  | .COPY_7 => "COPY-7"
  | .XCON_1 => "XCON-1"
  | .XCON_2 => "XCON-2"
  | .XCON_3 => "XCON-3"
  | .XCON_4 => "XCON-4"
  | .XCON_5 => "XCON-5"
  | .XCON_6 => "XCON-6"
  | .XCON_7 => "XCON-7"
  | .XCON_8 => "XCON-8"
  | .XCON_9 => "XCON-9"
  | .DATA_1 => "DATA-1"
  | .DATA_2 => "DATA-2"
  | .DATA_3 => "DATA-3"
  | .DATA_4 => "DATA-4"
  | .DATA_5 => "DATA-5"
  | .DATA_6 => "DATA-6"
  | .DATA_7 => "DATA-7"
  | .DATA_8 => "DATA-8"
  | .DATA_9 => "DATA-9"
  | .DATA_10 => "DATA-10"
  | .DATA_11 => "DATA-11"
  | .DATA_12 => "DATA-12"
  | .DATA_13 => "DATA-13"
  | .DATA_14 => "DATA-14"
  | .DATA_15 => "DATA-15"
  | .DENS_1 => "DENS-1"
  | .DENS_2 => "DENS-2"
  | .DENS_3 => "DENS-3"
  | .DENS_4 => "DENS-4"
  | .DENS_5 => "DENS-5"
  | .DENS_6 => "DENS-6"
  | .DENS_7 => "DENS-7"
  | .DENS_8 => "DENS-8"
  | .DENS_9 => "DENS-9"
  | .DENS_10 => "DENS-10"
  | .DENS_11 => "DENS-11"
  | .DEPTH_1 => "DEPTH-1"
  | .DEPTH_2 => "DEPTH-2"
  | .DEPTH_3 => "DEPTH-3"
  | .DEPTH_4 => "DEPTH-4"
  | .DEPTH_5 => "DEPTH-5"
  | .DLG_1 => "DLG-1"
  | .DLG_2 => "DLG-2"
  | .DLG_3 => "DLG-3"
  | .DLG_4 => "DLG-4"
  | .DLG_5 => "DLG-5"
  | .DLG_6 => "DLG-6"
  | .DLG_7 => "DLG-7"
  | .DLG_8 => "DLG-8"
  | .DLG_9 => "DLG-9"
  | .EMPTY_1 => "EMPTY-1"
  | .EMPTY_2 => "EMPTY-2"
  | .EMPTY_3 => "EMPTY-3"
  | .EMPTY_4 => "EMPTY-4"
  | .ERR_1 => "ERR-1"
  | .ERR_2 => "ERR-2"
  | .ERR_3 => "ERR-3"
  | .ERR_4 => "ERR-4"
  | .ERR_5 => "ERR-5"
  | .ERR_6 => "ERR-6"
  | .ERR_7 => "ERR-7"
  | .ERR_8 => "ERR-8"
  | .ERR_9 => "ERR-9"
  | .FEED_1 => "FEED-1"
  | .FEED_2 => "FEED-2"
  | .FEED_3 => "FEED-3"
  | .FEED_4 => "FEED-4"
  | .FEED_5 => "FEED-5"
  | .FEED_6 => "FEED-6"
  | .FEED_7 => "FEED-7"
  | .FEED_8 => "FEED-8"
  | .FEED_9 => "FEED-9"
  | .FEED_10 => "FEED-10"
  | .FEED_11 => "FEED-11"
  | .FEED_12 => "FEED-12"
  | .FEED_13 => "FEED-13"
  | .FEED_14 => "FEED-14"
  | .FEED_15 => "FEED-15"
  | .FORM_1 => "FORM-1"
  | .FORM_2 => "FORM-2"
  | .FORM_3 => "FORM-3"
  | .FORM_4 => "FORM-4"
  | .FORM_5 => "FORM-5"
  | .FORM_6 => "FORM-6"
  | .FORM_7 => "FORM-7"
  | .FORM_8 => "FORM-8"
  | .FORM_9 => "FORM-9"
  | .FORM_10 => "FORM-10"
  | .FORM_11 => "FORM-11"
  | .FORM_12 => "FORM-12"
  | .FORM_13 => "FORM-13"
  | .GEST_1 => "GEST-1"
  | .GEST_2 => "GEST-2"
  | .GEST_3 => "GEST-3"
  | .GEST_4 => "GEST-4"
  | .GEST_5 => "GEST-5"
  | .GEST_6 => "GEST-6"
  | .GEST_7 => "GEST-7"
  | .HIER_1 => "HIER-1"
  | .HIER_2 => "HIER-2"
  | .HIER_3 => "HIER-3"
  | .HIER_4 => "HIER-4"
  | .HIER_5 => "HIER-5"
  | .HIER_6 => "HIER-6"
  | .HIER_7 => "HIER-7"
  | .HIER_8 => "HIER-8"
  | .HIER_9 => "HIER-9"
  | .HIER_10 => "HIER-10"
  | .HIER_11 => "HIER-11"
  | .HIER_12 => "HIER-12"
  | .LAY_1 => "LAY-1"
  | .LAY_2 => "LAY-2"
  | .LAY_3 => "LAY-3"
  | .LAY_4 => "LAY-4"
  | .LAY_5 => "LAY-5"
  | .LAY_6 => "LAY-6"
  | .LAY_7 => "LAY-7"
  | .LAY_8 => "LAY-8"
  | .LAY_9 => "LAY-9"
  | .LAY_10 => "LAY-10"
  | .LAY_11 => "LAY-11"
  | .LAY_12 => "LAY-12"
  | .LAY_13 => "LAY-13"
  | .NAV_1 => "NAV-1"
  | .NAV_2 => "NAV-2"
  | .NAV_3 => "NAV-3"
  | .NAV_4 => "NAV-4"
  | .NAV_5 => "NAV-5"
  | .NAV_6 => "NAV-6"
  | .NAV_7 => "NAV-7"
  | .NAV_8 => "NAV-8"
  | .NAV_9 => "NAV-9"
  | .PERF_1 => "PERF-1"
  | .PERF_2 => "PERF-2"
  | .PERF_3 => "PERF-3"
  | .PERF_4 => "PERF-4"
  | .PERF_5 => "PERF-5"
  | .PERF_6 => "PERF-6"
  | .PERF_7 => "PERF-7"
  | .METH_1 => "METH-1"
  | .METH_2 => "METH-2"
  | .METH_3 => "METH-3"
  | .METH_4 => "METH-4"
  | .METH_5 => "METH-5"
  | .METH_6 => "METH-6"
  | .METH_7 => "METH-7"
  | .METH_8 => "METH-8"
  | .METH_9 => "METH-9"
  | .METH_10 => "METH-10"
  | .SPACE_1 => "SPACE-1"
  | .SPACE_2 => "SPACE-2"
  | .SPACE_3 => "SPACE-3"
  | .SPACE_4 => "SPACE-4"
  | .SPACE_5 => "SPACE-5"
  | .SPACE_6 => "SPACE-6"
  | .SPACE_7 => "SPACE-7"
  | .TABLE_1 => "TABLE-1"
  | .TABLE_2 => "TABLE-2"
  | .TABLE_3 => "TABLE-3"
  | .TABLE_4 => "TABLE-4"
  | .TABLE_5 => "TABLE-5"
  | .TABLE_6 => "TABLE-6"
  | .TABLE_7 => "TABLE-7"
  | .TYPE_1 => "TYPE-1"
  | .TYPE_2 => "TYPE-2"
  | .TYPE_3 => "TYPE-3"
  | .TYPE_4 => "TYPE-4"
  | .TYPE_5 => "TYPE-5"
  | .TYPE_6 => "TYPE-6"
  | .TYPE_7 => "TYPE-7"
  | .TYPE_8 => "TYPE-8"
  | .A11Y_1 => "A11Y-1"
  | .A11Y_2 => "A11Y-2"
  | .A11Y_3 => "A11Y-3"
  | .A11Y_4 => "A11Y-4"
  | .A11Y_5 => "A11Y-5"
  | .A11Y_6 => "A11Y-6"
  | .A11Y_7 => "A11Y-7"
  | .LOC_1 => "LOC-1"
  | .LOC_2 => "LOC-2"
  | .LOC_3 => "LOC-3"
  | .SHOW_1 => "SHOW-1"
  | .SHOW_2 => "SHOW-2"
  | .SHOW_3 => "SHOW-3"

/-- Every id, in the order of the files. -/
def RuleId.all : List RuleId := [
  .AFFORD_1, .AFFORD_2, .AFFORD_3, .AFFORD_4, .AFFORD_5, .AFFORD_6, .AFFORD_7, .AFFORD_8,
  .AFFORD_9, .AFFORD_10, .AFFORD_11, .AFFORD_12, .AFFORD_13, .AFFORD_14, .AFFORD_15, .AFFORD_16, .CRAFT_1,
  .CRAFT_2, .CRAFT_3, .CRAFT_4, .CRAFT_5, .CRAFT_6, .CRAFT_7, .CRAFT_8, .CRAFT_9,
  .CRAFT_10, .CRAFT_11, .CRAFT_12, .CRAFT_13, .COLOR_1, .COLOR_2, .COLOR_3, .COLOR_4,
  .COLOR_5, .COLOR_6, .COLOR_7, .COLOR_8, .COLOR_9, .COLOR_10, .COLOR_11, .COLOR_12, .COPY_1,
  .COPY_2, .COPY_3, .COPY_4, .COPY_5, .COPY_6, .COPY_7, .XCON_1, .XCON_2,
  .XCON_3, .XCON_4, .XCON_5, .XCON_6, .XCON_7, .XCON_8, .XCON_9, .DATA_1,
  .DATA_2, .DATA_3, .DATA_4, .DATA_5, .DATA_6, .DATA_7, .DATA_8, .DATA_9,
  .DATA_10, .DATA_11, .DATA_12, .DATA_13, .DATA_14, .DATA_15, .DENS_1, .DENS_2, .DENS_3, .DENS_4, .DENS_5,
  .DENS_6, .DENS_7, .DENS_8, .DENS_9, .DENS_10, .DENS_11, .DEPTH_1, .DEPTH_2,
  .DEPTH_3, .DEPTH_4, .DEPTH_5, .DLG_1, .DLG_2, .DLG_3, .DLG_4, .DLG_5,
  .DLG_6, .DLG_7, .DLG_8, .DLG_9, .EMPTY_1, .EMPTY_2, .EMPTY_3, .EMPTY_4, .ERR_1,
  .ERR_2, .ERR_3, .ERR_4, .ERR_5, .ERR_6, .ERR_7, .ERR_8, .ERR_9, .FEED_1,
  .FEED_2, .FEED_3, .FEED_4, .FEED_5, .FEED_6, .FEED_7, .FEED_8, .FEED_9, .FEED_10, .FEED_11, .FEED_12, .FEED_13, .FEED_14, .FEED_15,
  .FORM_1, .FORM_2, .FORM_3, .FORM_4, .FORM_5, .FORM_6, .FORM_7, .FORM_8,
  .FORM_9, .FORM_10, .FORM_11, .FORM_12, .FORM_13, .GEST_1, .GEST_2, .GEST_3, .GEST_4, .GEST_5,
  .GEST_6, .GEST_7, .HIER_1, .HIER_2, .HIER_3, .HIER_4, .HIER_5, .HIER_6,
  .HIER_7, .HIER_8, .HIER_9, .HIER_10, .HIER_11, .HIER_12, .LAY_1, .LAY_2,
  .LAY_3, .LAY_4, .LAY_5, .LAY_6, .LAY_7, .LAY_8, .LAY_9, .LAY_10,
  .LAY_11, .LAY_12, .LAY_13, .NAV_1, .NAV_2, .NAV_3, .NAV_4, .NAV_5, .NAV_6, .NAV_7,
  .NAV_8, .NAV_9, .PERF_1, .PERF_2, .PERF_3, .PERF_4, .PERF_5, .PERF_6, .PERF_7, .METH_1,
  .METH_2, .METH_3, .METH_4, .METH_5, .METH_6, .METH_7, .METH_8, .METH_9,
  .METH_10, .SPACE_1, .SPACE_2, .SPACE_3, .SPACE_4, .SPACE_5, .SPACE_6, .SPACE_7, .TABLE_1,
  .TABLE_2, .TABLE_3, .TABLE_4, .TABLE_5, .TABLE_6, .TABLE_7, .TYPE_1, .TYPE_2,
  .TYPE_3, .TYPE_4, .TYPE_5, .TYPE_6, .TYPE_7, .TYPE_8, .A11Y_1, .A11Y_2, .A11Y_3, .A11Y_4, .A11Y_5, .A11Y_6, .A11Y_7, .LOC_1, .LOC_2, .LOC_3, .SHOW_1, .SHOW_2, .SHOW_3
]

end DesignRules
