# MATLAB-to-Python Converter — Scope and Validation

The v1.1.0 converter is a conservative syntax-assisted translator. It is not a full MATLAB parser, interpreter, or compiler.

## Current supported subset

- Simple `function y = name(x, ...)` declarations.
- Simple scalar/array variable assignments.
- Selected element-wise operators and basic arithmetic.
- Selected calls such as `sum`, `mean`, `std`, `sqrt`, `abs`, `sin`, `cos`, `exp`, `log`, `min`, `max`, `reshape`, `zeros`, `ones`, `rand`, `randn`, and `eye`.
- Basic bracket array literals.

## Not generally supported

- MATLAB classes, packages, nested functions and multiple-output declarations.
- Function handles, anonymous functions, `eval`, `feval`, scripts with workspace side effects.
- `for`, `while`, `switch`, advanced `if`/`elseif` structures and `parfor`.
- MATLAB toolboxes and proprietary functions.
- Full MATLAB indexing semantics (1-based indices), colon expressions, sparse arrays, tables, structs, cell arrays and complex broadcasting rules.
- Matrix multiplication and element-wise multiplication cannot be assumed equivalent in all translated expressions.

Unsupported lines are reported. Generated Python is editable and should be manually reviewed. The converter returns `equivalence_status=not_verified`.

## Numerical equivalence workflow

1. Select representative input vectors, including boundaries, zero, negative and non-square cases where relevant.
2. Evaluate the original MATLAB code in a MATLAB-compatible environment.
3. Evaluate the converted Python code separately.
4. Submit paired outputs and explicit absolute/relative tolerances to `/api/v1/converters/validate-equivalence`.
5. Report sample count, matched count, max absolute error and max relative error.

Passing the supplied cases is not a proof of universal equivalence. Test coverage and tolerances must be described in the research report.
