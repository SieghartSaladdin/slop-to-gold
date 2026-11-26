# Formal Methods Playbook for AI-Assisted Engineering

Spend verification tokens where traditional unit tests are blind: interleavings,
multi-device state drift, boundary math, and unexpected UI action sequences.

## Tool Selection Matrix

| Problem Domain | Recommended Tool | What It Proves / Catches |
| :--- | :--- | :--- |
| Product flow alignment & human PR review | **User-facing Statechart** (Mermaid `stateDiagram-v2`) | Mismatches between user intent and agent implementation |
| Async / multi-device / distributed protocols | **TLA+** (`tlc` model checker) | Race conditions, deadlocks, stale notifications, lost updates |
| Pure algorithms & numerical invariants | **Lean 4** (`lake build`) | Off-by-one bounds, virtualization jitter/flicker, monotonicity |
| Interactive UI state machines | **Property-based UI testing** (e.g., Bombadil, fast-check) | Broken states reachable only via weird click/keyboard/navigation sequences |

## 1. User-Facing Statechart Template (Review Artifact)

Model states from the **user's point of view** (not internal variable names):

```mermaid
stateDiagram-v2
    [*] --> Idle
    Idle --> Submitting: Click Send
    Submitting --> Delivered: Server ACK
    Submitting --> RetryableError: Timeout / Network Error
    RetryableError --> Submitting: Click Retry
    Delivered --> Idle: Clear Composer
```

Review checklist for statecharts:
- Is every error state recoverable by the user?
- Are impossible transitions explicitly absent?
- Does every loading state have a bounded exit?

## 2. TLA+ Starter Skeleton (Multi-Device Flow)

```tla
---- MODULE NotificationSync ----
EXTENDS Naturals, FiniteSets

VARIABLES unread, readOnDeviceA, readOnDeviceB

TypeOK ==
  /\ unread \in BOOLEAN
  /\ readOnDeviceA \in BOOLEAN
  /\ readOnDeviceB \in BOOLEAN

\* Safety invariant: once read on any device, unread must not flip back to TRUE
NoResurrectedUnread ==
  (readOnDeviceA \/ readOnDeviceB) => ~unread
====
```

Run with TLC to explore all interleavings up to your configured state bound.

## 3. Lean 4 Starter Skeleton (Pure Algorithm Invariant)

Use Lean when proving structural math properties (e.g., a custom list virtualizer's
visible window calculation always covers the viewport without negative offsets):

```lean
theorem window_bounds_valid (scrollTop viewportHeight itemHeight : Nat)
    (hItem : itemHeight > 0) :
    let startIdx := scrollTop / itemHeight
    startIdx * itemHeight <= scrollTop := by
  exact Nat.div_mul_le_self scrollTop itemHeight
```

## 4. UI Property-Based Testing Principles

Define properties that must hold after **any** random sequence of user actions:
1. No uncaught exceptions or error boundaries triggered.
2. No orphaned modals/spinners after navigation or `Escape`.
3. Visible item count and selection state stay consistent with backing store.
4. Rapid input/switching never leaves stale content from a previous view.
