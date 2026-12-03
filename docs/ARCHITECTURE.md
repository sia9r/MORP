# Architecture
The scientific core is independent of the GUI. Algorithms implement a common interface. Benchmark problems expose objective, bounds, dimension, and reference metadata. Engineering problems return objective and explicit constraint diagnostics. Experiments preserve raw runs and provenance. The API and GUI are clients of the core.

Current implementation: five classical functions, one Random Search smoke-test algorithm, basic API endpoints, and starter statistical helpers. CEC and engineering entries are scaffolds pending authoritative source verification.
