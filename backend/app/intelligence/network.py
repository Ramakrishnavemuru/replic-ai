"""A local provenance projection and an optional indexed Neo4j traversal."""

from ..rag.graph import GraphUnavailable
from .entities import canonical, ALIASES
from .chunking import digest, citation
from ..rag.retrieval import terms
from neo4j import Query

TYPES = {
    "authors": ("Author", "AUTHORED_BY"),
    "domain": ("Research Topic", "ADDRESSES"),
    "dataset": ("Dataset", "USES"),
    "algorithm": ("Algorithm", "USES"),
    "proposed_algorithm": ("Algorithm", "PROPOSES"),
    "architecture": ("Model Architecture", "USES"),
    "model": ("Model Architecture", "USES"),
    "methodology": ("Methodology", "USES"),
    "preprocessing": ("Preprocessing Technique", "USES"),
    "metric": ("Evaluation Metric", "REPORTS"),
    "measurement": ("Reported Result", "REPORTS"),
    "result": ("Reported Result", "REPORTS"),
    "hyperparameters": ("Experimental Configuration", "USES_CONFIGURATION"),
    **{
        k: ("Hyperparameter", "USES")
        for k in ("learning_rate", "random_seed", "epochs", "batch_size", "optimizer", "loss")
    },
    **{
        k: ("Research Limitation", "HAS_LIMITATION")
        for k in (
            "limitation",
            "methodology_limitation",
            "dataset_limitation",
            "computational_constraint",
            "evaluation_weakness",
            "generalizability",
        )
    },
}


def projection(rows, gaps=()):
    nodes = {}
    edges = []
    gaps_by_id = {}
    for gap in gaps:
        if gap.review_status == "rejected":
            continue
        for ev in gap.evidence:
            gaps_by_id.setdefault((ev["chunk_id"], ev["source_version"]), []).append(gap)
    for r in rows:

        def node(kind, mention, ident=None):
            name = ALIASES.get(mention.casefold(), mention) if kind == "Algorithm" else mention
            identity = ident or name.casefold()
            key = digest(f"{r.owner_id}:{r.workspace_id}:{kind}:{identity}")
            nodes[key] = dict(id=key, type=kind, name=name)
            return key

        def add(a, b, rel, method="literal", basis="reported", mention=None):
            edges.append(
                dict(
                    id=digest(f"{a}:{b}:{rel}:{r.id}"),
                    source=a,
                    target=b,
                    kind=rel,
                    chunk_id=r.id,
                    paper_id=r.paper_id,
                    page_number=r.page_start,
                    source_version=r.source_version,
                    method=method,
                    basis=basis,
                    mention=mention or nodes[b]["name"],
                    review=r.attributes.get("review", "pending"),
                )
            )

        paper = node("Paper", r.paper_title, str(r.paper_id))
        src = node("Source Evidence", f"p. {r.page_start} · {r.section or r.content_type}", r.id)

        def linked(item):
            kind, key = item
            if kind == "Source Evidence" and key == r.id:
                return src
            return node(kind, kind + " " + key[:8], key)

        for left, rel, right, basis in r.attributes.get("agent_links", []):
            add(linked(left), linked(right), rel, "workflow ledger", basis)
        if r.content_type != "experiment_run":
            add(paper, src, "HAS_EVIDENCE")
        for author in r.attributes.get("authors", []):
            add(
                paper,
                node("Author", author, f"{r.paper_id}:{author}"),
                "AUTHORED_BY",
                "document metadata",
            )
        for doi in r.attributes.get("citations", []):
            add(paper, node("Paper", doi, "doi:" + doi), "CITES", "reference DOI")
        for gap in gaps_by_id.get((r.id, r.source_version), []):
            add(
                node("Research Gap", gap.detail["title"], gap.id),
                src,
                "DERIVED_FROM",
                "comparison",
                "inferred",
            )
        if r.content_type == "experiment_run":
            data = r.attributes["execution"]
            cid = r.attributes["claim_id"]
            claim = node(
                "Scientific Claim",
                next(
                    (
                        t.content[:140]
                        for t in rows
                        if t.content_type == "scientific_claim" and t.attributes["claim_id"] == cid
                    ),
                    "Claim " + cid,
                ),
                cid,
            )
            plan = node("Experiment Plan", "Plan " + data["plan_id"][:8], data["plan_id"])
            version = node("Dataset Version", data["dataset"], data["version_id"])
            config = node(
                "Experimental Configuration",
                data["algorithm"] + " configuration",
                data["config_id"],
            )
            run = node("Experiment Run", "Run " + data["run_id"][:8], data["run_id"])
            result = node("Evaluation Result", data["values"], data["run_id"])

            def link(a, b, rel):
                add(a, b, rel, "stored record", "measured")

            link(plan, claim, "TESTS")
            link(plan, version, "USES")
            link(plan, node("Algorithm", data["algorithm"]), "IMPLEMENTS")
            link(plan, config, "USES_CONFIGURATION")
            link(
                config,
                node(
                    "Preprocessing Pipeline", "Pipeline " + data["config_id"][:8], data["config_id"]
                ),
                "SPECIFIES",
            )
            link(
                node("Dataset Quality Report", "Quality of " + data["dataset"], data["version_id"]),
                version,
                "ANALYZES",
            )
            link(run, plan, "EXECUTES")
            link(run, result, "PRODUCES")
            link(result, src, "SOURCED_FROM")
            for key, name in data["artifacts"]:
                link(run, node("Execution Artifact", name, key), "PRODUCES")
            if data["verification_id"]:
                z = node("Verification Record", data["status"], data["verification_id"])
                link(z, claim, "EVALUATES")
                link(z, run, "SUPPORTED_BY")
                reported = node(
                    "Reported Result", data.get("reported", "Reported claim " + cid), cid
                )
                add(reported, claim, "REPORTED_IN", "claim", "reported")
                link(result, reported, "COMPARES_WITH")
            continue
        groups = {}
        if r.content_type == "scientific_claim":
            claim = node("Scientific Claim", r.content[:140], r.attributes["claim_id"])
            add(paper, claim, "CONTAINS", "claim", r.attributes["basis"])
            add(claim, src, "SUPPORTED_BY", "claim", r.attributes["basis"])
            groups["Scientific Claim"] = [claim]
        for f in r.attributes["features"]:
            if f["field"] not in TYPES:
                continue
            typ, rel = TYPES[f["field"]]
            name = f["value"]
            if typ == "Hyperparameter":
                name = f["field"].replace("_", " ") + " = " + name
            if typ == "Dataset" and r.attributes.get("dataset_version"):
                name = name + " · " + r.attributes["dataset_version"]
            key = node(typ, name, r.id + name if typ == "Reported Result" else None)
            groups.setdefault(typ, []).append(key)
            add(paper, key, rel, f["method"], f["basis"], f["value"])
            if typ == "Reported Result":
                add(key, src, "SOURCED_FROM", f["method"], f["basis"])
        if r.content_type in ("scientific_claim", "table"):
            for a, b, rel in [
                ("Scientific Claim", "Dataset", "CONCERNS"),
                ("Algorithm", "Evaluation Metric", "EVALUATED_USING"),
                ("Reported Result", "Algorithm", "ASSOCIATED_WITH"),
                ("Reported Result", "Dataset", "MEASURED_ON"),
                ("Reported Result", "Experimental Configuration", "USES_CONFIGURATION"),
            ]:
                if len(groups.get(a, [])) == len(groups.get(b, [])) == 1:
                    add(groups[a][0], groups[b][0], rel, "same row or claim", "inferred")
        if len(edges) > 100000:
            from fastapi import HTTPException

            raise HTTPException(413, "Graph projection limit reached. Select fewer papers.")
    return nodes, list({e["id"]: e for e in edges}.values())


def view(rows, q="", kind="", focus="", limit=60, gaps=()):
    nodes, edges = projection(rows, gaps)
    keys = {
        k
        for k, n in nodes.items()
        if (not focus or focus == k)
        and (not q or canonical(q) in n["name"].casefold())
        and (not kind or kind == n["type"])
    }
    selected = []
    visible = set()
    for e in sorted(edges, key=lambda e: e["kind"] == "HAS_EVIDENCE"):
        pair = {e["source"], e["target"]}
        if not pair & keys or len(visible | pair) > limit:
            continue
        selected.append(e)
        visible.update(pair)
        if len(selected) >= limit * 2:
            break
    chunks = {r.id: r for r in rows}
    return dict(
        nodes=[nodes[k] for k in sorted(visible)],
        edges=selected,
        evidence={e["chunk_id"]: citation(chunks[e["chunk_id"]]) for e in selected},
        types=sorted(set(n["type"] for n in nodes.values())),
        total_nodes=len(nodes),
        total_edges=len(edges),
    )


def persist(graph, uid, wid, pid, rows, gaps=()):
    nodes, edges = projection(rows, gaps)
    scope = f"{graph.scoped_user(uid)}:{wid}"

    def tx_write(tx):
        tx.run(
            "MATCH (:ResearchEntity {scope:$scope})-[r:LINK {paper_id:$pid}]->() DELETE r",
            scope=scope,
            pid=pid,
        ).consume()
        tx.run(
            "MATCH (n:ResearchEntity {scope:$scope}) WHERE NOT (n)--() DELETE n", scope=scope
        ).consume()
        tx.run(
            """UNWIND $nodes AS item MERGE (n:ResearchEntity {scope:$scope,id:item.id})
                  SET n.name=item.name,n.type=item.type,n.user_id=$uid,n.project_id=$wid""",
            scope=scope,
            uid=graph.scoped_user(uid),
            wid=wid,
            nodes=list(nodes.values()),
        ).consume()
        tx.run(
            """UNWIND $edges AS item MATCH (a:ResearchEntity {scope:$scope,id:item.source}),
               (b:ResearchEntity {scope:$scope,id:item.target}) CREATE (a)-[r:LINK]->(b) SET r=item""",
            scope=scope,
            edges=edges,
        ).consume()

    graph.write(
        lambda tx: tx.run(
            "CREATE INDEX research_entities IF NOT EXISTS FOR (n:ResearchEntity) ON (n.scope,n.id)"
        ).consume()
    )
    graph.write(tx_write)


def traverse(graph, uid, wid, pids, query, limit, max_depth=3):
    if not pids:
        raise GraphUnavailable("No graph index")
    scope = f"{graph.scoped_user(uid)}:{wid}"
    words = list(dict.fromkeys([canonical(w) for w in terms(query) if len(w) >= 2]))[:18]
    hits = {}
    with graph.connect().session(database=graph.settings.neo4j_database) as session:
        # Fixed one-hop queries make both the frontier and each result set bounded.
        ids = []
        for depth in range(min(max_depth, graph.settings.graph_max_traversal_depth)):
            result = session.run(
                Query(
                    """MATCH (a:ResearchEntity {scope:$scope})-[r:LINK]-(b:ResearchEntity {scope:$scope})
            WHERE r.paper_id IN $pids AND
            (($first AND a.type <> 'Source Evidence' AND any(w IN $words WHERE toLower(a.name) CONTAINS w))
            OR (NOT $first AND a.id IN $ids))
            RETURN properties(r) AS edge,b.id AS next ORDER BY r.kind='HAS_EVIDENCE', r.id LIMIT $limit""",
                    timeout=3,
                ),
                scope=scope,
                pids=pids,
                first=depth == 0,
                words=words,
                ids=ids,
                limit=min(100, limit * 4),
            )
            ids = []
            for rec in result:
                e = rec["edge"]
                hits.setdefault(e["chunk_id"], []).append(e)
                ids.append(rec["next"])
            if not ids:
                break
    return hits
