# LOST and FOUND Development and Integration

LOST and FOUND are developed independently in their own repositories and are
compiled as standalone binaries. The science inference application, named
`Science::ScienceApplication` in the current SDD, calls LOST and FOUND as part
of the configured science processing chain. The invocation details and data
exchange must be documented and verified for the deployed configuration.

## Development and verification

Each project maintains its own development and verification workflow, including
`cpplint` checks and test coverage reported by `gcovr`. Dependency injection and
mock implementations let tests exercise algorithms and error paths without
requiring flight hardware or every production dependency. The resulting test
and coverage results apply to the tested build and are not, by themselves,
evidence that the flight-target binary uses the same configuration.

## Embedded memory strategy

For the embedded configuration, the intended approach is to replace dynamically
allocated STL containers with bounded Embedded Template Library (ETL) containers.
An ETL container stores its elements within the container object; placing that
object on the stack gives its storage automatic lifetime, while a static object
uses static storage. Container capacities and stack budgets must be selected and
verified for the target.

The flight configuration aims to avoid heap allocation. ETL containers alone do
not prove that the entire binary is heap-free: allocations by other code and
third-party dependencies must also be checked in the target build. Host-side
functional tests may use heap-backed standard containers for convenience; they
should not be treated as proof of the embedded allocation or stack budget.
