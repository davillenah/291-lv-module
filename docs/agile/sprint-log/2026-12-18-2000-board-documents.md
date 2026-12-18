## 2026-12-18: documents per board (CHG-034)
The designer's per-board calculation report and summary are now templates of a new module, `board-documents`, written
once per board beside an index. The core repeats loop lines of a template and renders extra documents of a module;
short circuit and voltage drop now give the busbar values of every board, with the incomers chained from the origin.
CHG-035 records that the accumulated drop is shown but not yet checked against the limit.
