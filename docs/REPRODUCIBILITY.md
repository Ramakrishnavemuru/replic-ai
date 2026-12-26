# Reproduction records

Keep the database and private storage together. A laboratory dataset version stores original and normalized bytes, provider and source release, parent operations, statistics and checksums. Each plan snapshot fixes its scientific claims, citations, data version, settings and origins, dependency versions, runtime limits, split hash and reviewed template. The downloadable code archive contains the private inputs. Its contents are untrusted and must only be used in the approved sandbox.

1. Review source references and tolerances before approving. Record any deviations. The image ID must be configured in the API and worker. See [Sandbox](SANDBOX.md).
2. Run the approved version. Check the execution manifest, exit status and run events. Histories retain failed and canceled records as well as completed runs. A failure may occur before artifacts are available.
3. Download metrics, indices, prediction rows, fit diagnostics, resource usage, log and applicable curves, matrices, reports or training history. The original row identifier is the zero-based position in the normalized version. Check artifact SHA-256 values against the authenticated listing.
4. Use Rerun for an unchanged current approval. Duplicate or revise a plan to change seed, preprocessing or estimator. The new configuration needs approval. Compare runs side by side and verify a later run for a cumulative summary.
5. Observe model and library defaults, seed, image, CPU and software. Floating-point differences, architecture and scheduling can alter results across machines. The container build uses a versioned Python base tag and fixed core ML packages. Rebuilding may resolve different base layers and transitive packages. Register the new image and reapprove.

No serialized executable model is persisted. The [four benchmark cases](BENCHMARK_RESULTS.md) retain complete public-data outputs separately from historical screenshots and retrieval results.
