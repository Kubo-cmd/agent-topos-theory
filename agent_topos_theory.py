#!/usr/bin/env python3
"""
Agent Topos Theory — Intuitionistic logic for incomplete information.

A topos is a category with enough structure to do mathematics internally.
Unlike set theory, topos theory uses intuitionistic logic (no excluded middle),
making it ideal for reasoning under uncertainty.

Key concepts:
- Subobject classifier Ω: generalized truth values
- Internal logic: reasoning within the topos
- Grothendieck topos: category of sheaves
- Geometric morphisms: maps between toposes

For agents:
- Classical logic: true/false (complete information)
- Intuitionistic logic: partial truth values (incomplete information)
- Topos: mathematical universe for agent reasoning
"""

from dataclasses import dataclass
from typing import Any, Callable, Dict, List, Optional, Set, Tuple
import numpy as np


@dataclass
class TruthValue:
    """
    Intuitionistic truth value in a topos.
    
    Unlike classical {True, False}, we have a lattice of truth values
    representing partial information.
    """
    value: float  # 0.0 = false, 1.0 = true, intermediate = partial
    
    def __and__(self, other: 'TruthValue') -> 'TruthValue':
        """Conjunction (meet in lattice)."""
        return TruthValue(min(self.value, other.value))
    
    def __or__(self, other: 'TruthValue') -> 'TruthValue':
        """Disjunction (join in lattice)."""
        return TruthValue(max(self.value, other.value))
    
    def __invert__(self) -> 'TruthValue':
        """Negation (pseudo-complement)."""
        return TruthValue(1.0 - self.value)
    
    def implies(self, other: 'TruthValue') -> 'TruthValue':
        """Implication (Heyting algebra)."""
        # In intuitionistic logic: a → b = ¬a ∨ b
        return (~self) | other
    
    def __bool__(self) -> bool:
        """Classical truth value (for compatibility)."""
        return self.value > 0.5
    
    def __repr__(self) -> str:
        return f"TruthValue({self.value:.2f})"


class SubobjectClassifier:
    """
    The subobject classifier Ω in a topos.
    
    In Set, Ω = {True, False}.
    In a general topos, Ω can be much richer.
    """
    
    def __init__(self, truth_values: List[TruthValue]):
        self.truth_values = truth_values
        self.true = TruthValue(1.0)
        self.false = TruthValue(0.0)
    
    def classify(self, proposition: str, confidence: float) -> TruthValue:
        """
        Classify a proposition with given confidence.
        
        Args:
            proposition: The statement to classify
            confidence: Confidence level [0, 1]
        
        Returns:
            Truth value in the topos
        """
        return TruthValue(np.clip(confidence, 0.0, 1.0))
    
    def evaluate_conjunction(self, p: TruthValue, q: TruthValue) -> TruthValue:
        """Evaluate p ∧ q."""
        return p & q
    
    def evaluate_disjunction(self, p: TruthValue, q: TruthValue) -> TruthValue:
        """Evaluate p ∨ q."""
        return p | q
    
    def evaluate_implication(self, p: TruthValue, q: TruthValue) -> TruthValue:
        """Evaluate p → q."""
        return p.implies(q)
    
    def evaluate_negation(self, p: TruthValue) -> TruthValue:
        """Evaluate ¬p."""
        return ~p


@dataclass
class Object:
    """Object in a topos."""
    name: str
    cardinality: int  # Size of the object
    
    def __repr__(self) -> str:
        return f"Object({self.name}, |·|={self.cardinality})"


@dataclass
class Morphism:
    """Morphism (arrow) in a topos."""
    source: Object
    target: Object
    mapping: Dict[Any, Any]
    
    def apply(self, x: Any) -> Any:
        """Apply morphism to element."""
        return self.mapping.get(x)
    
    def __repr__(self) -> str:
        return f"{self.source.name} → {self.target.name}"


class Topos:
    """
    A topos: category with enough structure for internal logic.
    
    Requirements:
    1. Finite limits (products, pullbacks, terminal object)
    2. Exponentials (function objects)
    3. Subobject classifier Ω
    """
    
    def __init__(self, name: str):
        self.name = name
        self.objects: Dict[str, Object] = {}
        self.morphisms: List[Morphism] = []
        self.omega = SubobjectClassifier([
            TruthValue(0.0),
            TruthValue(0.25),
            TruthValue(0.5),
            TruthValue(0.75),
            TruthValue(1.0),
        ])
    
    def add_object(self, name: str, cardinality: int) -> Object:
        """Add an object to the topos."""
        obj = Object(name, cardinality)
        self.objects[name] = obj
        return obj
    
    def add_morphism(
        self,
        source: Object,
        target: Object,
        mapping: Dict[Any, Any]
    ) -> Morphism:
        """Add a morphism to the topos."""
        morph = Morphism(source, target, mapping)
        self.morphisms.append(morph)
        return morph
    
    def terminal_object(self) -> Object:
        """
        Terminal object 1: unique morphism from every object.
        
        In Set, this is a singleton set {*}.
        """
        if "1" not in self.objects:
            self.add_object("1", 1)
        return self.objects["1"]
    
    def product(self, A: Object, B: Object) -> Object:
        """
        Product A × B with projections.
        
        In Set, this is the Cartesian product.
        """
        name = f"{A.name}×{B.name}"
        cardinality = A.cardinality * B.cardinality
        return self.add_object(name, cardinality)
    
    def exponential(self, B: Object, C: Object) -> Object:
        """
        Exponential C^B: object of morphisms B → C.
        
        In Set, this is the function space C^B.
        """
        name = f"{C.name}^{B.name}"
        # Cardinality is |C|^|B|
        cardinality = C.cardinality ** B.cardinality
        return self.add_object(name, cardinality)
    
    def pullback(
        self,
        f: Morphism,
        g: Morphism
    ) -> Tuple[Object, Morphism, Morphism]:
        """
        Pullback of f: A → C and g: B → C.
        
        Returns (P, p1: P → A, p2: P → B) where P = A ×_C B.
        """
        # Simplified: just create product
        # Full implementation would compute fiber product
        P = self.product(f.source, g.source)
        p1 = self.add_morphism(P, f.source, {})
        p2 = self.add_morphism(P, g.source, {})
        return P, p1, p2
    
    def subobject_classifier(self) -> SubobjectClassifier:
        """Return the subobject classifier Ω."""
        return self.omega
    
    def internal_logic(self) -> Dict[str, Any]:
        """
        Return the internal logic of the topos.
        
        This includes:
        - Truth values (Ω)
        - Logical operations (∧, ∨, →, ¬)
        - Quantifiers (∀, ∃)
        """
        return {
            "truth_values": self.omega.truth_values,
            "conjunction": "meet in Ω",
            "disjunction": "join in Ω",
            "implication": "Heyting implication",
            "negation": "pseudo-complement",
            "excluded_middle": False,  # Intuitionistic!
        }


class AgentTopos(Topos):
    """
    A topos for agent reasoning under incomplete information.
    
    Unlike classical logic (true/false), agents operate with
    partial truth values representing uncertainty.
    """
    
    def __init__(self, name: str = "AgentTopos"):
        super().__init__(name)
        self.beliefs: Dict[str, TruthValue] = {}
    
    def believe(self, proposition: str, confidence: float):
        """
        Add a belief with confidence level.
        
        Args:
            proposition: The statement to believe
            confidence: Confidence in [0, 1]
        """
        self.beliefs[proposition] = TruthValue(confidence)
    
    def query_belief(self, proposition: str) -> TruthValue:
        """Query belief in a proposition."""
        return self.beliefs.get(proposition, TruthValue(0.5))
    
    def reason_conjunction(self, p: str, q: str) -> TruthValue:
        """Reason about p ∧ q."""
        return self.query_belief(p) & self.query_belief(q)
    
    def reason_disjunction(self, p: str, q: str) -> TruthValue:
        """Reason about p ∨ q."""
        return self.query_belief(p) | self.query_belief(q)
    
    def reason_implication(self, p: str, q: str) -> TruthValue:
        """Reason about p → q."""
        return self.query_belief(p).implies(self.query_belief(q))
    
    def check_excluded_middle(self, p: str) -> bool:
        """
        Check if excluded middle holds: p ∨ ¬p = True.
        
        In intuitionistic logic, this may not hold!
        """
        belief_p = self.query_belief(p)
        belief_not_p = ~belief_p
        disjunction = belief_p | belief_not_p
        return disjunction.value == 1.0
    
    def detect_uncertainty(self, proposition: str) -> bool:
        """
        Detect if a proposition has uncertain truth value.
        
        Returns True if truth value is strictly between 0 and 1.
        """
        tv = self.query_belief(proposition)
        return 0.0 < tv.value < 1.0


def main():
    """Demonstrate topos theory for agent reasoning."""
    print("=" * 70)
    print("Agent Topos Theory — Intuitionistic Logic")
    print("=" * 70)
    print()
    
    # Create agent topos
    topos = AgentTopos("AgentReasoning")
    
    # Add some objects
    Agent = topos.add_object("Agent", 1)
    Belief = topos.add_object("Belief", 5)
    Action = topos.add_object("Action", 3)
    
    print("Objects in topos:")
    print(f"  {Agent}")
    print(f"  {Belief}")
    print(f"  {Action}")
    print()
    
    # Internal logic
    logic = topos.internal_logic()
    print("Internal logic:")
    print(f"  Excluded middle: {logic['excluded_middle']}")
    print(f"  Truth values: {len(logic['truth_values'])} levels")
    print()
    
    # Agent beliefs
    topos.believe("sensor_working", 0.9)
    topos.believe("obstacle_ahead", 0.6)
    topos.believe("goal_reachable", 0.75)
    
    print("Agent beliefs:")
    for prop, tv in topos.beliefs.items():
        print(f"  {prop}: {tv}")
    print()
    
    # Reasoning
    print("Reasoning:")
    
    # Conjunction
    both = topos.reason_conjunction("sensor_working", "obstacle_ahead")
    print(f"  sensor_working ∧ obstacle_ahead = {both}")
    
    # Disjunction
    either = topos.reason_disjunction("sensor_working", "obstacle_ahead")
    print(f"  sensor_working ∨ obstacle_ahead = {either}")
    
    # Implication
    impl = topos.reason_implication("obstacle_ahead", "goal_reachable")
    print(f"  obstacle_ahead → goal_reachable = {impl}")
    print()
    
    # Check excluded middle
    print("Excluded middle check:")
    em_holds = topos.check_excluded_middle("obstacle_ahead")
    print(f"  obstacle_ahead ∨ ¬obstacle_ahead = {em_holds}")
    print(f"  (In intuitionistic logic, this may not hold!)")
    print()
    
    # Detect uncertainty
    print("Uncertainty detection:")
    for prop in ["sensor_working", "obstacle_ahead", "goal_reachable"]:
        uncertain = topos.detect_uncertainty(prop)
        print(f"  {prop}: {'uncertain' if uncertain else 'certain'}")
    print()
    
    # Subobject classifier
    omega = topos.subobject_classifier()
    print("Subobject classifier Ω:")
    print(f"  Truth values: {omega.truth_values}")
    print(f"  True: {omega.true}")
    print(f"  False: {omega.false}")
    print()
    
    print("=" * 70)
    print("Topos theory provides:")
    print("  • Intuitionistic logic for incomplete information")
    print("  • Partial truth values (not just true/false)")
    print("  • Internal logic for agent reasoning")
    print("  • Mathematical foundation for uncertainty")
    print("=" * 70)


if __name__ == "__main__":
    main()
