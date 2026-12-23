# Graph Report - geant4_rea_project  (2026-12-23)

## Corpus Check
- cluster-only mode — file stats not available

## Summary
- 358 nodes · 504 edges · 20 communities (15 shown, 5 thin omitted)
- Extraction: 98% EXTRACTED · 2% INFERRED · 0% AMBIGUOUS · INFERRED: 10 edges (avg confidence: 0.85)
- Token cost: 0 input · 0 output

## Graph Freshness
- Built from commit: `13416f18`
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
- Community 15
- Community 16
- Community 17
- Community 18
- Community 19

## God Nodes (most connected - your core abstractions)
1. `DetectorConstruction` - 21 edges
2. `EventAction` - 15 edges
3. `main()` - 14 edges
4. `main()` - 10 edges
5. `ActionInitialization` - 9 edges
6. `SteppingAction` - 9 edges
7. `libraries_sha256()` - 9 edges
8. `sha256()` - 8 edges
9. `current()` - 8 edges
10. `RunAction` - 7 edges

## Surprising Connections (you probably didn't know these)
- `dump()` --calls--> `clean_env()`  [INFERRED]
  scripts/check_m1.py → pipeline/runner/sweep.py
- `current()` --calls--> `libraries_sha256()`  [INFERRED]
  scripts/check_m1.py → pipeline/runner/sweep.py
- `current()` --calls--> `sha256()`  [INFERRED]
  scripts/check_m1.py → pipeline/runner/sweep.py
- `RunAction::BeginOfRunAction()` --references--> `G4Run`  [EXTRACTED]
  sim/geant4-b4/b4a/src/RunAction.cc → sim/geant4-b4/b4a/include/RunAction.hh
- `RunAction::EndOfRunAction()` --references--> `G4Run`  [EXTRACTED]
  sim/geant4-b4/b4a/src/RunAction.cc → sim/geant4-b4/b4a/include/RunAction.hh

## Import Cycles
- None detected.

## Communities (20 total, 5 thin omitted)

### Community 0 - "Community 0"
Cohesion: 0.11
Nodes (21): main(), clean_env(), cpu_ticks(), cv(), host(), libraries_sha256(), main(), measure() (+13 more)

### Community 1 - "Community 1"
Cohesion: 0.05
Nodes (43): additionalProperties, const, items, type, const, minimum, type, pattern (+35 more)

### Community 2 - "Community 2"
Cohesion: 0.06
Nodes (35): additionalProperties, minimum, type, pattern, type, minLength, type, minimum (+27 more)

### Community 3 - "Community 3"
Cohesion: 0.08
Nodes (11): DetectorConstruction, fAbsorberPV, fCheckOverlaps, fGapPV, fMagFieldMessenger, G4GlobalMagFieldMessenger, G4VPhysicalVolume, DetectorConstruction::Construct() (+3 more)

### Community 4 - "Community 4"
Cohesion: 0.09
Nodes (14): EventAction, fEnergyAbs, fEnergyGap, fTrackLAbs, fTrackLGap, G4Event, DetectorConstruction, EventAction (+6 more)

### Community 5 - "Community 5"
Cohesion: 0.07
Nodes (28): additionalProperties, allOf, pattern, type, pattern, type, format, type (+20 more)

### Community 6 - "Community 6"
Cohesion: 0.11
Nodes (8): main(), PrintUsage(), ActionInitialization, fDetConstruction, DetectorConstruction, ActionInitialization::ActionInitialization(), ActionInitialization::Build(), ActionInitialization::BuildForMaster()

### Community 7 - "Community 7"
Cohesion: 0.10
Nodes (20): pattern, type, minLength, type, items, minItems, type, additionalProperties (+12 more)

### Community 8 - "Community 8"
Cohesion: 0.16
Nodes (6): G4Run, RunAction, EventAction::BeginOfEventAction(), EventAction::EndOfEventAction(), RunAction::BeginOfRunAction(), RunAction::EndOfRunAction()

### Community 9 - "Community 9"
Cohesion: 0.14
Nodes (5): G4Event, G4ParticleGun, PrimaryGeneratorAction, fParticleGun, PrimaryGeneratorAction::GeneratePrimaries()

### Community 10 - "Community 10"
Cohesion: 0.14
Nodes (3): Ray, p, v

### Community 11 - "Community 11"
Cohesion: 0.22
Nodes (7): check(), gcc_pin(), lock(), node_ok(), PATH, py_pin(), verify_m0.sh script

### Community 12 - "Community 12"
Cohesion: 0.57
Nodes (5): main(), outside_point(), ray(), uniform(), unit()

### Community 13 - "Community 13"
Cohesion: 0.47
Nodes (5): cached(), check(), PATH, verify_m1.sh script, variants()

### Community 14 - "Community 14"
Cohesion: 0.83
Nodes (3): pinned(), preset(), build_geant4.sh script

## Knowledge Gaps
- **17 isolated node(s):** `p`, `v`, `PATH`, `PATH`, `PATH` (+12 more)
  These have ≤1 connection - possible missing edges. (Counts symbols only; 177 node(s) total have ≤1 connection when file, concept and rationale nodes are included.)
- **5 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `properties` connect `Community 2` to `Community 7`?**
  _High betweenness centrality (0.020) - this node is a cross-community bridge._
- **What connects `p`, `v`, `PATH` to the rest of the system?**
  _17 weakly-connected nodes found - possible missing edges._
- **Should `Community 0` be split into smaller, more focused modules?**
  _Cohesion score 0.10799319727891156 - nodes in this community are weakly interconnected._
- **Why does `EventAction` connect `Community 4` to `Community 8`?**
  _High betweenness centrality (0.019) - this node is a cross-community bridge._
- **Should `Community 1` be split into smaller, more focused modules?**
  _Cohesion score 0.04756871035940803 - nodes in this community are weakly interconnected._
- **Should `Community 2` be split into smaller, more focused modules?**
  _Cohesion score 0.05555555555555555 - nodes in this community are weakly interconnected._
- **Should `Community 3` be split into smaller, more focused modules?**
  _Cohesion score 0.08377896613190731 - nodes in this community are weakly interconnected._