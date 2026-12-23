# Graph Report - geant4_rea_project  (2026-12-23)

## Corpus Check
- cluster-only mode — file stats not available

## Summary
- 160 nodes · 160 edges · 15 communities (9 shown, 6 thin omitted)
- Extraction: 100% EXTRACTED · 0% INFERRED · 0% AMBIGUOUS
- Token cost: 0 input · 0 output

## Graph Freshness
- Built from commit: `48e4f280`
- Run `git rev-parse HEAD` and compare to check if the graph is stale.
- Run `graphify update .` after code changes (no API cost).

## Community Hubs (Navigation)
- Community 0
- Community 1
- Community 2
- Community 3
- Community 4
- Community 5
- Community 6
- Community 7
- Community 8
- Community 9
- Community 10
- Community 11
- Community 12
- Community 13
- Community 14

## God Nodes (most connected - your core abstractions)
1. `lock()` - 5 edges
2. `evidence` - 4 edges
3. `main()` - 3 edges
4. `input_bytes` - 3 edges
5. `input_sha256` - 3 edges
6. `output_bytes` - 3 edges
7. `output_sha256` - 3 edges
8. `run_id` - 3 edges
9. `analysis_wall_sec` - 3 edges
10. `binary_sha256` - 3 edges

## Surprising Connections (you probably didn't know these)
- None detected - all connections are within the same source files.

## Import Cycles
- None detected.

## Communities (15 total, 6 thin omitted)

### Community 0 - "Community 0"
Cohesion: 0.07
Nodes (30): const, const, minimum, type, pattern, type, minimum, type (+22 more)

### Community 1 - "Community 1"
Cohesion: 0.07
Nodes (30): minimum, type, pattern, type, minLength, type, minimum, type (+22 more)

### Community 2 - "Community 2"
Cohesion: 0.07
Nodes (28): additionalProperties, allOf, pattern, type, pattern, type, format, type (+20 more)

### Community 3 - "Community 3"
Cohesion: 0.22
Nodes (7): check(), gcc_pin(), lock(), node_ok(), PATH, py_pin(), verify_m0.sh script

### Community 4 - "Community 4"
Cohesion: 0.18
Nodes (11): items, minItems, type, additionalProperties, minLength, required, type, evidence (+3 more)

### Community 5 - "Community 5"
Cohesion: 0.22
Nodes (9): pattern, type, minLength, type, properties, address, claim, symbol (+1 more)

### Community 7 - "Community 7"
Cohesion: 0.29
Nodes (8): items, type, minLength, type, items, type, coverage_limits, plaintext_survivors

### Community 8 - "Community 8"
Cohesion: 0.33
Nodes (5): additionalProperties, required, $schema, title, type

### Community 9 - "Community 9"
Cohesion: 0.33
Nodes (5): additionalProperties, required, $schema, title, type

## Knowledge Gaps
- **1 isolated node(s):** `PATH`
  These have ≤1 connection - possible missing edges. (Counts symbols only; 98 node(s) total have ≤1 connection when file, concept and rationale nodes are included.)
- **6 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `properties` connect `Community 1` to `Community 4`, `Community 9`?**
  _High betweenness centrality (0.101) - this node is a cross-community bridge._
- **What connects `PATH` to the rest of the system?**
  _1 weakly-connected nodes found - possible missing edges._
- **Should `Community 0` be split into smaller, more focused modules?**
  _Cohesion score 0.06666666666666667 - nodes in this community are weakly interconnected._
- **Why does `properties` connect `Community 0` to `Community 7`, `Community 8`?**
  _High betweenness centrality (0.067) - this node is a cross-community bridge._
- **Should `Community 1` be split into smaller, more focused modules?**
  _Cohesion score 0.06666666666666667 - nodes in this community are weakly interconnected._
- **Why does `evidence` connect `Community 4` to `Community 1`?**
  _High betweenness centrality (0.045) - this node is a cross-community bridge._
- **Should `Community 2` be split into smaller, more focused modules?**
  _Cohesion score 0.06896551724137931 - nodes in this community are weakly interconnected._