"""Tests for agent topos theory."""

import pytest

from agent_topos_theory import (
    AgentTopos,
    Morphism,
    Object,
    SubobjectClassifier,
    Topos,
    TruthValue,
)


class TestTruthValue:
    """Test intuitionistic truth values."""
    
    def test_create_truth_value(self):
        tv = TruthValue(0.7)
        assert tv.value == 0.7
    
    def test_conjunction(self):
        p = TruthValue(0.8)
        q = TruthValue(0.6)
        result = p & q
        assert result.value == 0.6  # min
    
    def test_disjunction(self):
        p = TruthValue(0.3)
        q = TruthValue(0.9)
        result = p | q
        assert result.value == 0.9  # max
    
    def test_negation(self):
        p = TruthValue(0.7)
        result = ~p
        assert result.value == 0.0
    
    def test_implication(self):
        p = TruthValue(0.8)
        q = TruthValue(0.6)
        result = p.implies(q)
        # In a chain, p → q = q when p > q.
        assert result.value == 0.6

    def test_implication_is_top_when_antecedent_below_consequent(self):
        assert TruthValue(0.2).implies(TruthValue(0.8)) == TruthValue(1.0)

    @pytest.mark.parametrize("a", [0.0, 0.2, 0.5, 1.0])
    @pytest.mark.parametrize("b", [0.0, 0.3, 0.7, 1.0])
    @pytest.mark.parametrize("x", [0.0, 0.4, 0.9, 1.0])
    def test_heyting_residuation(self, a, b, x):
        left = (TruthValue(a) & TruthValue(x)).value <= b
        right = x <= TruthValue(a).implies(TruthValue(b)).value
        assert left == right

    def test_pseudocomplement(self):
        assert ~TruthValue(0.0) == TruthValue(1.0)
        assert ~TruthValue(0.4) == TruthValue(0.0)

    @pytest.mark.parametrize("value", [-0.1, 1.1, float("inf"), float("nan")])
    def test_rejects_invalid_truth_values(self, value):
        with pytest.raises(ValueError):
            TruthValue(value)
    
    def test_bool_conversion(self):
        assert bool(TruthValue(0.7)) is True
        assert bool(TruthValue(0.3)) is False
    
    def test_repr(self):
        tv = TruthValue(0.75)
        assert "0.75" in repr(tv)


class TestSubobjectClassifier:
    """Test subobject classifier Ω."""
    
    def test_create_classifier(self):
        tvs = [TruthValue(0.0), TruthValue(0.5), TruthValue(1.0)]
        omega = SubobjectClassifier(tvs)
        assert len(omega.truth_values) == 3
    
    def test_classify(self):
        omega = SubobjectClassifier([TruthValue(0.0), TruthValue(1.0)])
        tv = omega.classify("test", 0.8)
        assert tv.value == 0.8
    
    def test_classify_clipping(self):
        omega = SubobjectClassifier([TruthValue(0.0), TruthValue(1.0)])
        tv = omega.classify("test", 1.5)
        assert tv.value == 1.0

    def test_classify_rejects_non_finite_confidence(self):
        omega = SubobjectClassifier([])
        with pytest.raises(ValueError):
            omega.classify("test", float("nan"))
    
    def test_evaluate_conjunction(self):
        omega = SubobjectClassifier([])
        p = TruthValue(0.7)
        q = TruthValue(0.4)
        result = omega.evaluate_conjunction(p, q)
        assert result.value == 0.4
    
    def test_evaluate_disjunction(self):
        omega = SubobjectClassifier([])
        p = TruthValue(0.3)
        q = TruthValue(0.8)
        result = omega.evaluate_disjunction(p, q)
        assert result.value == 0.8
    
    def test_evaluate_implication(self):
        omega = SubobjectClassifier([])
        p = TruthValue(0.9)
        q = TruthValue(0.5)
        result = omega.evaluate_implication(p, q)
        assert result.value == 0.5
    
    def test_evaluate_negation(self):
        omega = SubobjectClassifier([])
        p = TruthValue(0.6)
        result = omega.evaluate_negation(p)
        assert result.value == 0.0


class TestObject:
    """Test topos objects."""
    
    def test_create_object(self):
        obj = Object("TestObj", 5)
        assert obj.name == "TestObj"
        assert obj.cardinality == 5
    
    def test_repr(self):
        obj = Object("A", 3)
        assert "A" in repr(obj)
        assert "3" in repr(obj)

    @pytest.mark.parametrize("cardinality", [-1, -100])
    def test_rejects_negative_cardinality(self, cardinality):
        with pytest.raises(ValueError, match="non-negative"):
            Object("A", cardinality)

    @pytest.mark.parametrize("cardinality", [True, 1.5, "2"])
    def test_rejects_non_integer_cardinality(self, cardinality):
        with pytest.raises(TypeError, match="integer"):
            Object("A", cardinality)

    @pytest.mark.parametrize("name", ["", None])
    def test_rejects_invalid_name(self, name):
        with pytest.raises(ValueError, match="non-empty"):
            Object(name, 1)


class TestMorphism:
    """Test topos morphisms."""
    
    def test_create_morphism(self):
        A = Object("A", 2)
        B = Object("B", 3)
        mapping = {1: "x", 2: "y"}
        morph = Morphism(A, B, mapping)
        assert morph.source == A
        assert morph.target == B
    
    def test_apply(self):
        A = Object("A", 2)
        B = Object("B", 2)
        mapping = {1: 10, 2: 20}
        morph = Morphism(A, B, mapping)
        assert morph.apply(1) == 10
        assert morph.apply(2) == 20
    
    def test_apply_missing(self):
        A = Object("A", 2)
        B = Object("B", 2)
        mapping = {1: 10}
        morph = Morphism(A, B, mapping)
        assert morph.apply(2) is None
    
    def test_repr(self):
        A = Object("A", 2)
        B = Object("B", 3)
        morph = Morphism(A, B, {})
        assert "A" in repr(morph)
        assert "B" in repr(morph)


class TestTopos:
    """Test topos structure."""
    
    def test_create_topos(self):
        topos = Topos("TestTopos")
        assert topos.name == "TestTopos"
        assert len(topos.objects) == 0
    
    def test_add_object(self):
        topos = Topos("T")
        obj = topos.add_object("A", 5)
        assert "A" in topos.objects
        assert obj.cardinality == 5
    
    def test_add_morphism(self):
        topos = Topos("T")
        A = topos.add_object("A", 2)
        B = topos.add_object("B", 3)
        morph = topos.add_morphism(A, B, {1: "x"})
        assert len(topos.morphisms) == 1
        assert morph.source == A
    
    def test_terminal_object(self):
        topos = Topos("T")
        terminal = topos.terminal_object()
        assert terminal.name == "1"
        assert terminal.cardinality == 1
    
    def test_product(self):
        topos = Topos("T")
        A = topos.add_object("A", 3)
        B = topos.add_object("B", 4)
        product = topos.product(A, B)
        assert product.cardinality == 12
        assert "A×B" in product.name
    
    def test_exponential(self):
        topos = Topos("T")
        B = topos.add_object("B", 2)
        C = topos.add_object("C", 3)
        exp = topos.exponential(B, C)
        assert exp.cardinality == 9  # 3^2
        assert "C^B" in exp.name
    
    def test_pullback(self):
        topos = Topos("T")
        A = topos.add_object("A", 2)
        B = topos.add_object("B", 3)
        C = topos.add_object("C", 4)
        f = topos.add_morphism(A, C, {"a0": "c0", "a1": "c1"})
        g = topos.add_morphism(B, C, {"b0": "c1", "b1": "c0", "b2": "c1"})
        P, p1, p2 = topos.pullback(f, g)
        expected = {("a0", "b1"), ("a1", "b0"), ("a1", "b2")}
        assert P.cardinality == len(expected)
        assert set(p1.mapping) == expected
        assert set(p2.mapping) == expected
        for pair in expected:
            assert f.apply(p1.apply(pair)) == g.apply(p2.apply(pair))

    def test_pullback_rejects_different_codomain(self):
        topos = Topos("T")
        A = topos.add_object("A", 1)
        B = topos.add_object("B", 1)
        C = topos.add_object("C", 1)
        D = topos.add_object("D", 1)
        f = topos.add_morphism(A, C, {0: 0})
        g = topos.add_morphism(B, D, {0: 0})
        with pytest.raises(ValueError, match="same target"):
            topos.pullback(f, g)
    
    def test_subobject_classifier(self):
        topos = Topos("T")
        omega = topos.subobject_classifier()
        assert isinstance(omega, SubobjectClassifier)
    
    def test_internal_logic(self):
        topos = Topos("T")
        logic = topos.internal_logic()
        assert "truth_values" in logic
        assert "excluded_middle" in logic
        assert logic["excluded_middle"] is False


class TestAgentTopos:
    """Test agent-specific topos functionality."""
    
    def test_create_agent_topos(self):
        topos = AgentTopos("Agent1")
        assert topos.name == "Agent1"
        assert len(topos.beliefs) == 0
    
    def test_believe(self):
        topos = AgentTopos()
        topos.believe("test_prop", 0.8)
        assert "test_prop" in topos.beliefs
        assert topos.beliefs["test_prop"].value == 0.8
    
    def test_query_belief(self):
        topos = AgentTopos()
        topos.believe("p", 0.7)
        tv = topos.query_belief("p")
        assert tv.value == 0.7
    
    def test_query_belief_default(self):
        topos = AgentTopos()
        tv = topos.query_belief("unknown")
        assert tv.value == 0.5  # Default uncertainty
    
    def test_reason_conjunction(self):
        topos = AgentTopos()
        topos.believe("p", 0.9)
        topos.believe("q", 0.6)
        result = topos.reason_conjunction("p", "q")
        assert result.value == 0.6
    
    def test_reason_disjunction(self):
        topos = AgentTopos()
        topos.believe("p", 0.3)
        topos.believe("q", 0.8)
        result = topos.reason_disjunction("p", "q")
        assert result.value == 0.8
    
    def test_reason_implication(self):
        topos = AgentTopos()
        topos.believe("p", 0.9)
        topos.believe("q", 0.5)
        result = topos.reason_implication("p", "q")
        # In a chain, p → q = q when p > q.
        assert result.value == 0.5
    
    def test_check_excluded_middle_false(self):
        topos = AgentTopos()
        topos.believe("p", 0.7)
        # The pseudo-complement of every positive value is 0.
        assert topos.check_excluded_middle("p") is False
    
    def test_check_excluded_middle_true(self):
        topos = AgentTopos()
        topos.believe("p", 1.0)
        # p ∨ ¬p = 1.0 ∨ 0.0 = 1.0
        assert topos.check_excluded_middle("p") is True
    
    def test_detect_uncertainty_true(self):
        topos = AgentTopos()
        topos.believe("p", 0.6)
        assert topos.detect_uncertainty("p") is True
    
    def test_detect_uncertainty_false_certain(self):
        topos = AgentTopos()
        topos.believe("p", 1.0)
        assert topos.detect_uncertainty("p") is False
    
    def test_detect_uncertainty_false_impossible(self):
        topos = AgentTopos()
        topos.believe("p", 0.0)
        assert topos.detect_uncertainty("p") is False
    
    def test_detect_uncertainty_default(self):
        topos = AgentTopos()
        # Default is 0.5, which is uncertain
        assert topos.detect_uncertainty("unknown") is True


class TestIntegration:
    """Integration tests for complex scenarios."""
    
    def test_multi_step_reasoning(self):
        topos = AgentTopos()
        topos.believe("A", 0.9)
        topos.believe("B", 0.8)
        topos.believe("C", 0.7)
        
        # A ∧ B
        ab = topos.reason_conjunction("A", "B")
        assert ab.value == 0.8
        
        # (A ∧ B) → C
        # In a chain, 0.8 → 0.7 = 0.7.
        # But we need to manually compute since we can't store intermediate
        impl = ab.implies(TruthValue(0.7))
        assert impl.value == 0.7
    
    def test_uncertainty_propagation(self):
        topos = AgentTopos()
        topos.believe("sensor_ok", 0.95)
        topos.believe("data_valid", 0.90)
        
        # Both must be true for reliable data
        reliable = topos.reason_conjunction("sensor_ok", "data_valid")
        assert reliable.value == 0.90
        
        # Should be uncertain
        assert topos.detect_uncertainty("sensor_ok") is True
        assert topos.detect_uncertainty("data_valid") is True
    
    def test_topos_with_objects_and_beliefs(self):
        topos = AgentTopos("ReasoningAgent")
        
        # Add objects
        topos.add_object("Agent", 1)
        topos.add_object("World", 10)
        
        # Add beliefs
        topos.believe("world_stable", 0.85)
        topos.believe("goal_achievable", 0.70)
        
        # Reason
        combined = topos.reason_conjunction("world_stable", "goal_achievable")
        assert combined.value == 0.70
        
        # Check objects still exist
        assert "Agent" in topos.objects
        assert "World" in topos.objects
