# Intermediate quantity trace: before the parser repair

This trace inspected completed records available while the frozen batch was
still finishing. It is an intermediate diagnostic, not a new model run or the
final semantic review. It uses the pre-repair quantity parser preserved in
`../small-product-source-capsule-0001`.

The initial direct Python-file invocation could not import the repository
package. The successful invocation used `runpy.run_path` from the repository
working directory. No product/model failure occurred in that launcher attempt.

Do not overwrite the saved JSON with a rerun under newer code. The completed
original records, later revalidation and final assistant/audit reports are in
the neighbouring `small-product-run-0001`, `small-product-revalidation-0001`
and `small-product-review-0001` directories. Human review remains pending.
