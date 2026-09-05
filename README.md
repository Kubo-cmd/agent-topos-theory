# Agent Topos Theory

Finite Heyting-chain logic for agent reasoning under incomplete information.

## Overview

Classical logic assumes complete information: every proposition is either true or false (law of excluded middle). But agents in the real world operate with uncertainty, partial knowledge, and incomplete data.

Topos theory motivates reasoning without assuming excluded middle. This project implements a small executable model: the unit interval as a linearly ordered Heyting algebra, together with finite-set cardinality and explicit-map helpers.

This is not a construction or verifier for a general elementary or Grothendieck topos. Confidence values are ordered logical values, not calibrated probabilities. The `Topos` name remains for API compatibility.

## Core Concepts

### Intuitionistic Logic
- **No excluded middle**: `p ∨ ¬p` may not equal `true`
- **Partial truth values**: confidence levels in [0, 1]
- **Constructive reasoning**: existence requires construction

### Subobject Classifier (Ω)
The "object of truth values" in a topos. In classical logic, Ω = {true, false}. In our agent topos, Ω contains intermediate truth values representing uncertainty.

### Agent reasoning facade
An API-compatible model where:
- Objects represent agent concepts (beliefs, goals, observations)
- Morphisms represent relationships and transformations
- Internal logic uses intuitionistic reasoning
- Beliefs have confidence levels, not just true/false

## Usage

```python
from agent_topos_theory import AgentTopos

# Create an agent reasoning system
agent = AgentTopos("MyAgent")

# Add beliefs with confidence levels
agent.believe("sensor_working", 0.9)
agent.believe("obstacle_ahead", 0.6)
agent.believe("goal_reachable", 0.75)

# Reason with intuitionistic logic
combined = agent.reason_conjunction("sensor_working", "obstacle_ahead")
print(f"Combined confidence: {combined.value}")  # 0.6

# Check if excluded middle holds
em_holds = agent.check_excluded_middle("obstacle_ahead")
print(f"Excluded middle holds: {em_holds}")  # False (uncertain)

# Detect uncertainty
is_uncertain = agent.detect_uncertainty("obstacle_ahead")
print(f"Is uncertain: {is_uncertain}")  # True
```

## Mathematical Structure

### Truth Value Operations
- **Conjunction** (∧): `min(p, q)`
- **Disjunction** (∨): `max(p, q)`
- **Negation** (¬): `1` when `p = 0`, otherwise `0`
- **Implication** (→): `1` when `p ≤ q`, otherwise `q`

### Topos Requirements
1. **Finite limits**: terminal object, products, pullbacks
2. **Exponentials**: function objects C^B
3. **Subobject classifier**: Ω with truth value operations

The code models the Heyting operations directly. Its object and morphism helpers cover explicit finite mappings but do not prove all topos axioms or universal properties. Pullbacks are computed from the supplied mapping dictionaries.

### Deliberate Limits

The project does not implement geometric morphisms, sheaves, quantifiers, equalizers, concrete product projections, or proofs of universal properties. The finite-map pullback helper returns the matching pairs and their two projections for the supplied dictionaries.

## Why This Matters

### For Agent Systems
1. **Uncertainty representation**: explicit confidence levels
2. **No false certainty**: avoids forcing binary decisions on uncertain data
3. **Compositional reasoning**: combine uncertain beliefs systematically
4. **Testable semantics**: Heyting residuation and pullback commutativity are checked

### Comparison to Other Approaches

| Approach | Truth Values | Excluded Middle | Mathematical Foundation |
|----------|--------------|-----------------|------------------------|
| Classical Logic | {true, false} | Always holds | Boolean algebra |
| Fuzzy Logic | [0, 1] | May not hold | t-norms |
| Probability | [0, 1] | Always holds | Measure theory |
| **Topos Theory** | Lattice | May not hold | Category theory |

General topos theory is richer than this model. The implementation deliberately stays within a finite, testable fragment.

## Examples

### Sensor Fusion
```python
agent = AgentTopos("Robot")
agent.believe("lidar_working", 0.95)
agent.believe("camera_working", 0.88)

# Both sensors must work for reliable perception
reliable = agent.reason_conjunction("lidar_working", "camera_working")
# reliable.value = 0.88
```

### Goal Planning
```python
agent = AgentTopos("Planner")
agent.believe("path_clear", 0.7)
agent.believe("goal_reachable", 0.85)

# If path is clear, then goal is reachable
implication = agent.reason_implication("path_clear", "goal_reachable")
# implication.value = 1.0 because 0.7 ≤ 0.85
```

### Uncertainty Detection
```python
agent = AgentTopos("Explorer")
agent.believe("terrain_safe", 0.5)  # Maximum uncertainty

if agent.detect_uncertainty("terrain_safe"):
    print("Need more information before proceeding")
```

## Testing

```bash
pytest tests/ -v
```

The test suite covers:
- Truth value operations
- Subobject classifier
- Finite object, map, cardinality, and pullback helpers
- Agent reasoning (beliefs, conjunction, implication)
- Excluded middle violations
- Uncertainty detection

## Installation

```bash
pip install .
```

## Dependencies

The runtime uses only the Python standard library.

## Theoretical Background

### What is a Topos?

A topos is a category that behaves like the category of sets. It has:
1. All finite limits (products, equalizers, pullbacks)
2. Exponentials (function spaces)
3. A subobject classifier Ω

The category of sets is the prototypical topos, but there are many others:
- Sheaves on a topological space
- G-sets (sets with group action)
- Functor categories

### Intuitionistic Logic

In a topos, the internal logic is intuitionistic:
- **No excluded middle**: `p ∨ ¬p` is not always true
- **No double negation elimination**: `¬¬p` does not imply `p`
- **Constructive existence**: `∃x. P(x)` requires providing a witness

This matches agent reasoning: we can't always decide if something is true or false.

### Grothendieck Toposes

A Grothendieck topos is a category of sheaves on a site (category with Grothendieck topology). These are the toposes most relevant to algebraic geometry and provide the foundation for modern mathematics.

This project is a simplified finite model focusing on the logical structure; it must not be treated as a complete Grothendieck-topos implementation.

## Future Directions

1. **Geometric morphisms**: structure-preserving maps between agent toposes
2. **Cohomology**: detect "holes" in agent knowledge
3. **Sheaf semantics**: local-to-global reasoning for distributed agents
4. **Higher toposes**: (∞,1)-categories for homotopical reasoning

## References

- Mac Lane, S., & Moerdijk, I. (1992). *Sheaves in Geometry and Logic*
- Johnstone, P. T. (2002). *Sketches of an Elephant: A Topos Theory Compendium*
- Goldblatt, R. (2006). *Topoi: The Categorial Analysis of Category*

## License

MIT
