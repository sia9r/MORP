# MORP 1.6.3 — CEC Catalog & Experiment Protocol Update

## CEC 2019
- The CEC catalog now routes CEC 2019 through MORP's official 100-Digit Challenge loader.
- F1/F2/F3 are loaded at their official dimensions 9/16/18; F4-F10 at D=10.
- The previous generic same-dimension OPFUNU route no longer hides or incorrectly instantiates CEC 2019 functions.
- Fixed-dimension CEC 2019 functions are represented once in multi-dimension experiment plans at their actual dimension.

## CEC 2022
- CEC 2022 remains available through the supported OPFUNU-core provider year list.
- The suite contains 12 functions (F1-F12).
- The GUI now explains the standard dimensions D=10 and D=20 and provides quick actions that set both catalog dimension and Experiment protocol dimension.

## Experiment selection and parameter synchronization
- Added a clear action to select all functions belonging to the currently selected benchmark suites.
- `population_size` shown under Algorithm-specific parameters is now synchronized to the global Experiment protocol value and is read-only there to avoid conflicting values.
- The global benchmark dimension is inherited by every selected algorithm through the benchmark problem; it is not an independent algorithm hyperparameter.
- The algorithm parameter payload now always receives the same `population_size` value as the Experiment protocol.

## Validation
- Full Python test suite: 491 passed.
- New regression coverage verifies CEC 2019 uses the official loader, CEC 2022 exposes F1-F12 through the provider adapter, and fixed-dimension CEC 2019 cells are not duplicated.
- OPFUNU-core was not installed in the build environment; live loading of the 22 CEC functions was not executed here.
- Frontend production build could not be run because npm dependencies were not present and offline package installation had no cache. TypeScript/Vite build must be confirmed in the user's environment.

## Sources
- OPFUNU-core documents CEC competition years including 2022 and the `get_functions_based_classname` discovery API.
- OPFUNU documentation lists CEC 2022 functions F1-F12 and their dimension restrictions.
