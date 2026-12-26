# Scientific knowledge graph

## Local setup

Neo4j is optional. On macOS install Neo4j Community with `brew install neo4j`. For a new, empty native instance set the initial password once with `neo4j-admin dbms set-initial-password` and the chosen password as its argument. Follow the installed version's administration instructions. Start with `neo4j console`. The [existing Podman setup](../README.md#historical-graph-setup) is another option. Use a separate, authorized database. Keep credentials out of version control.

Set `ENABLE_GRAPHRAG=true`, `NEO4J_URI=bolt://127.0.0.1:7687`, `NEO4J_DATABASE=neo4j`, `NEO4J_USERNAME` and `NEO4J_PASSWORD` in the server environment. Restart, check Settings, then select **Rebuild** in Knowledge Graph. Rebuild at most 20 papers per call. The service account needs graph read/write and index creation rights. Keep the database reachable for cleanup. Disable graph indexing for a fresh offline deployment. The browser can inspect relationships reconstructed from authorized SQL evidence with Neo4j off. Only Neo4j traversal is labeled graph retrieval.

## Representation

`ResearchEntity` nodes use a stable ID, scoped owner, project, name and type. A composite Neo4j index covers scope and ID. Typed `LINK` edges store kind, stable ID, direction, chunk ID, paper, page, source version, mention, method, reported/inferred basis and review state. The relational store retains extracted features on chunks and reviewed studies. The web view projects edges from these sources. It avoids maintaining a second SQL graph.

| Sources | Relationships | Targets |
|---|---|---|
| Paper | AUTHORED_BY, ADDRESSES, CONTAINS, HAS_EVIDENCE, CITES | Author, Research Topic, Scientific Claim, Source Evidence, cited DOI paper |
| Paper | USES, PROPOSES, USES_CONFIGURATION | Algorithm, Dataset, Model Architecture, Methodology, Preprocessing Technique, Hyperparameter, Experimental Configuration |
| Paper | REPORTS, HAS_LIMITATION | Evaluation Metric, Reported Result, Research Limitation |
| Scientific Claim | SUPPORTED_BY, CONCERNS | Source Evidence, Dataset |
| Algorithm | EVALUATED_USING | Evaluation Metric |
| Reported Result | ASSOCIATED_WITH, MEASURED_ON, USES_CONFIGURATION, SOURCED_FROM | Algorithm, Dataset, Experimental Configuration, Source Evidence |
| Research Gap | DERIVED_FROM | Source Evidence |

Literal Phase 1 facts must have a checked quotation and the value must occur within it. Claim fields must occur in the specific evidence. Deterministic labeled fields, metric patterns and row headers supplement these. Co-occurrence links require unambiguous groups on a single claim or row and are flagged inferred. Reference-section DOI mentions yield DOI nodes. Author metadata is used when the mention appears on the first page. Unknown citation targets, unrecognized relationships and unsupported model fields can remain absent. RF, SVM and CNN are normalized in algorithm context. Version labels distinguish datasets and ambiguous versions stay paper-scoped. Abbreviations and ambiguous mentions still need human review.

Traversal uses fixed parameterized Cypher with up to `GRAPH_MAX_TRAVERSAL_DEPTH` hops (default 2, maximum 3), three seconds per read and a frontier capped at 100 results per hop. `GRAPH_RETRIEVAL_TOP_K` controls the source count. Each hop checks both node scopes and the edge paper. Returned IDs must resolve to live authorized SQL chunks at the same version. No model writes Cypher. A selected paper is replaced transactionally in Neo4j. The SQL generation controls visibility. Inspect and rebuild after an external service interruption.

The Cytoscape view starts with at most 60 nodes. Filter by paper or entity, select nodes and edges, pan, zoom and use **Expand node**. The side panel exposes the supporting page. Results describe extracted reports. An edge or reviewer action cannot establish scientific verification.
