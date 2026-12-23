/-
  PublishedCircuitUnitarity.lean
  ==============================================================================
  Whole-circuit unitarity of the Paper 7 Yang-Baxter / Cayley brickwork
  (Zero External Dependencies, Lean 4.21.0).

  Paper:       V. Dağlı, Z. Dağlı, D. Dağlı, "Unitary Black Hole Page Curve
               Reconstruction ...", Version 6.0, doi:10.5281/zenodo.25433516, Section 5.
  Contributed: Dan Hawkley — research and software contributions using
               Reading Level Test (RLT). Proofs drafted with AI assistance
               (Claude, Anthropic) and checked by Lean, Nanoda and OxiLean.
  License:     SPDX-License-Identifier: CC-BY-4.0

  Theorem 13 of `BlackHoleV6.lean` proves unitarity of ONE Cayley rotation, and
  Theorem 10 proves it for ONE gate R. This file composes them: every circuit of
  the published form is unitary, for every even number of qubits n = 2m, every
  depth, and every choice of rational generators.

  NORMALIZATION. All arithmetic is exact over the Gaussian integers Z[i], so each
  gate is stored without its denominator:

      stored rotation   U_int = D · U            with D = q² + a² + b² + c²
      stored gate       R_int = √2 · R           (the integer matrix of Theorem 10)

  Such a gate satisfies  G† G = s · I  with scale  s = D²  or  s = 2. For a circuit
  the scales multiply. The published circuit C on 2m qubits with depth L has

      ⟨C ψ, C φ⟩ = S · ⟨ψ, φ⟩,     S = (∏_{l<L, k<2m} D(l,k)²) · 2^(L·m),   S > 0,

  so (1/√S) · C is the normalized circuit, and it preserves inner products. On a
  finite-dimensional space this is unitarity. The factor 1/√S need not belong to
  Z[i], so normalization is interpreted outside the formal Gaussian-integer model.

  ASSUMPTIONS. The unitarity statement holds for all integers q, a, b, c. The positivity
  of S assumes q ≠ 0 for every generator. The register size is even, as in the paper.

  CORRESPONDENCE WITH `scripts/run_v6_experiments.py` (exp2, n = 10, depth 16).
    * Qubit 0 is the most significant bit; a register is a function Fin n → Bool.
    * Layer l applies U(l,0), …, U(l,n−1), then R on (o, o+1), (o+2, o+3), …
      with o = l mod 2 and indices mod n. For odd l the last pair is (n−1, 0).
    * The published generators are (a,b,c)/q with q = 8192 and a, b, c the three
      signed 16-bit integers read from SHA-256(seed ‖ layer ‖ site). The theorems
      hold for all integers, so the hash itself plays no part in the proof.

  OUT OF SCOPE. Floating-point evaluation, entanglement entropy, the Page curve and
  every physical interpretation.

  0 sorry · 0 custom axioms · 0 native code (`#print axioms` audited at EOF).
-/

namespace PublishedCircuit

-- =============================================================================
-- PART I: GAUSSIAN INTEGERS
-- =============================================================================

/-- Gaussian integer `re + im·i`. -/
structure GaussInt where
  re : Int
  im : Int
  deriving DecidableEq, Repr

namespace GaussInt
def add (x y : GaussInt) : GaussInt := ⟨x.re + y.re, x.im + y.im⟩
def mul (x y : GaussInt) : GaussInt := ⟨x.re * y.re - x.im * y.im, x.re * y.im + x.im * y.re⟩
def conj (x : GaussInt) : GaussInt := ⟨x.re, -x.im⟩
/-- The ordinary integer `d`. -/
def ofInt (d : Int) : GaussInt := ⟨d, 0⟩
end GaussInt
open GaussInt

private theorem gext {x y : GaussInt} (h1 : x.re = y.re) (h2 : x.im = y.im) : x = y := by
  cases x; cases y; cases h1; cases h2; rfl

/-- Proves polynomial identities over Z[i]: expand both parts, sort each monomial, finish linearly. -/
local macro "gauss" : tactic => `(tactic|
  (apply gext <;>
   simp only [add, mul, conj, ofInt, Int.mul_add, Int.add_mul, Int.mul_sub, Int.sub_mul, Int.neg_mul, Int.mul_neg,
     Int.mul_zero, Int.zero_mul, Int.mul_one, Int.one_mul, Int.mul_comm, Int.mul_left_comm, Int.mul_assoc] <;>
   omega))

private theorem add4 (a b c d : GaussInt) : add (add a b) (add c d) = add (add a c) (add b d) := by gauss
private theorem mul_add' (c x y : GaussInt) : mul c (add x y) = add (mul c x) (mul c y) := by gauss
private theorem add_mul' (c x y : GaussInt) : mul (add x y) c = add (mul x c) (mul y c) := by gauss
private theorem mul_assoc' (x y z : GaussInt) : mul (mul x y) z = mul x (mul y z) := by gauss
private theorem mul_comm' (x y : GaussInt) : mul x y = mul y x := by gauss
private theorem mul_left (x y z : GaussInt) : mul x (mul y z) = mul y (mul x z) := by
  rw [← mul_assoc', mul_comm' x y, mul_assoc']
private theorem conj_add (x y : GaussInt) : conj (add x y) = add (conj x) (conj y) := by gauss
private theorem conj_mul (x y : GaussInt) : conj (mul x y) = mul (conj x) (conj y) := by gauss
private theorem ofInt_mul (a b : Int) (x : GaussInt) : mul (ofInt a) (mul (ofInt b) x) = mul (ofInt (b * a)) x := by gauss
private theorem one_mul' (x : GaussInt) : mul (ofInt 1) x = x := by gauss

-- =============================================================================
-- PART II: REGISTERS, STATES, GATES AND CIRCUITS
-- =============================================================================

/-- Computational-basis label of an n-qubit register. -/
abbrev Reg (n : Nat) := Fin n → Bool
/-- Unnormalized n-qubit state vector. -/
abbrev State (n : Nat) := Reg n → GaussInt
/-- One-qubit matrix, entry (row, column). -/
abbrev Mat2 := Bool → Bool → GaussInt
/-- Two-qubit matrix, entry (row₁, row₂, column₁, column₂). -/
abbrev Mat4 := Bool → Bool → Bool → Bool → GaussInt

/-- Sum over one bit. -/
def sumBit (f : Bool → GaussInt) : GaussInt := add (f false) (f true)
/-- Label `b` with bit `i` replaced by `s`. -/
def setBit (b : Reg n) (i : Fin n) (s : Bool) : Reg n := fun k => if k = i then s else b k

/-- Apply a one-qubit matrix to qubit `i`. -/
def apply1 (g : Mat2) (i : Fin n) (ψ : State n) : State n := fun b =>
  sumBit fun t => mul (g (b i) t) (ψ (setBit b i t))
/-- Apply a two-qubit matrix to the ordered pair of qubits `(i, j)`. -/
def apply2 (g : Mat4) (i j : Fin n) (ψ : State n) : State n := fun b =>
  sumBit fun s => sumBit fun t => mul (g (b i) (b j) s t) (ψ (setBit (setBit b i s) j t))

/-- Prepend a bit to a label. -/
def consBit (s : Bool) (b : Reg n) : Reg (n + 1) := fun k => Fin.cases s b k
/-- Sum over all 2ⁿ labels. -/
def sumReg : (n : Nat) → (Reg n → GaussInt) → GaussInt
  | 0, F => F (fun k => k.elim0)
  | n + 1, F => sumBit fun s => sumReg n fun b => F (consBit s b)
/-- Inner product ⟨ψ, φ⟩ = Σ_b conj(ψ b) · φ b. -/
def inner (ψ φ : State n) : GaussInt := sumReg n fun b => mul (conj (ψ b)) (φ b)

inductive Gate (n : Nat) where
  | one (i : Fin n) (g : Mat2)
  | two (i j : Fin n) (g : Mat4)

def Gate.apply : Gate n → State n → State n
  | .one i g => apply1 g i
  | .two i j g => apply2 g i j

/-- Run a circuit. The head of the list acts first. -/
def run : List (Gate n) → State n → State n
  | [], ψ => ψ
  | g :: C, ψ => run C (g.apply ψ)

/-- `G† G = s · I` for a one-qubit matrix. -/
def Unitary2 (s : Int) (g : Mat2) : Prop :=
  ∀ x y, sumBit (fun r => mul (conj (g r x)) (g r y)) = if x = y then ofInt s else ofInt 0
/-- `G† G = s · I` for a two-qubit matrix. -/
def Unitary4 (s : Int) (g : Mat4) : Prop :=
  ∀ x x' y y', sumBit (fun r => sumBit fun r' => mul (conj (g r r' x x')) (g r r' y y'))
    = if x = y ∧ x' = y' then ofInt s else ofInt 0
/-- The gate is unitary up to the scale `s`, and a two-qubit gate acts on two different qubits. -/
def Gate.UnitaryUpTo (s : Int) : Gate n → Prop
  | .one _ g => Unitary2 s g
  | .two i j g => i ≠ j ∧ Unitary4 s g

/-- A gate, its scale, and the proof that it is unitary up to that scale. -/
structure ScaledGate (n : Nat) where
  gate : Gate n
  scale : Int
  unitary : gate.UnitaryUpTo scale

def gates (C : List (ScaledGate n)) : List (Gate n) := C.map (·.gate)
/-- Product of all gate scales. -/
def circuitScale : List (ScaledGate n) → Int
  | [] => 1
  | g :: C => g.scale * circuitScale C

-- =============================================================================
-- PART III: EVERY CIRCUIT OF SCALED-UNITARY GATES IS UNITARY UP TO ITS SCALE
-- =============================================================================

private theorem set_same (b : Reg n) (i s) : setBit b i s i = s := by simp [setBit]
private theorem set_other (b : Reg n) {i k} (s) (h : k ≠ i) : setBit b i s k = b k := by simp [setBit, h]
private theorem set_set (b : Reg n) (i s t) : setBit (setBit b i s) i t = setBit b i t := by
  funext k; simp only [setBit]; split <;> rfl
private theorem set_self (b : Reg n) (i) : setBit b i (b i) = b := by
  funext k; simp only [setBit]; split
  · next h => rw [h]
  · rfl
private theorem set_comm (b : Reg n) {i j} (h : i ≠ j) (s t) :
    setBit (setBit b i s) j t = setBit (setBit b j t) i s := by
  funext k; simp only [setBit]; split
  · next h1 => rw [if_neg (fun h2 => h (h2.symm.trans h1))]
  · rfl
private theorem set_left (b : Reg n) {i j} (h : i ≠ j) (s t) : setBit (setBit b i s) j t i = s := by
  rw [set_other _ _ h, set_same]
private theorem set_three (b : Reg n) {i j} (h : i ≠ j) (s t u) :
    setBit (setBit (setBit b i s) j t) i u = setBit (setBit b i u) j t := by
  rw [← set_comm _ h, set_set]

private theorem sumBit_congr {f g : Bool → GaussInt} (h : ∀ t, f t = g t) : sumBit f = sumBit g := by rw [funext h]
private theorem mul_sumBit (c) (f : Bool → GaussInt) : mul c (sumBit f) = sumBit fun t => mul c (f t) := mul_add' ..
private theorem sumBit_mul (c) (f : Bool → GaussInt) : mul (sumBit f) c = sumBit fun t => mul (f t) c := add_mul' ..
private theorem conj_sumBit (f : Bool → GaussInt) : conj (sumBit f) = sumBit fun t => conj (f t) := conj_add ..
private theorem sumBit_comm (f : Bool → Bool → GaussInt) :
    (sumBit fun s => sumBit fun t => f s t) = sumBit fun t => sumBit fun s => f s t := add4 ..

private theorem sumReg_congr {F H : Reg n → GaussInt} (h : ∀ b, F b = H b) : sumReg n F = sumReg n H := by rw [funext h]
private theorem sumReg_add : (n : Nat) → (F H : Reg n → GaussInt) →
    sumReg n (fun b => add (F b) (H b)) = add (sumReg n F) (sumReg n H)
  | 0, _, _ => rfl
  | n + 1, F, H => by simp only [sumReg, sumBit, sumReg_add n]; exact add4 ..
private theorem sumReg_mul (c : GaussInt) : (n : Nat) → (F : Reg n → GaussInt) →
    sumReg n (fun b => mul c (F b)) = mul c (sumReg n F)
  | 0, _ => rfl
  | n + 1, F => by simp only [sumReg, sumBit, sumReg_mul c n, mul_add']
private theorem sumReg_sumBit (F : Reg n → Bool → GaussInt) :
    sumReg n (fun b => sumBit (F b)) = sumBit fun t => sumReg n fun b => F b t := sumReg_add ..

private theorem set_cons_zero (s t : Bool) (b : Reg n) : setBit (consBit s b) 0 t = consBit t b := by
  funext k; refine Fin.cases ?_ (fun k => ?_) k
  · simp [setBit, consBit]
  · simp only [setBit, consBit, Fin.cases_succ]; exact if_neg (Fin.succ_ne_zero k)
private theorem set_cons_succ (s t : Bool) (b : Reg n) (i : Fin n) :
    setBit (consBit s b) i.succ t = consBit s (setBit b i t) := by
  funext k; refine Fin.cases ?_ (fun k => ?_) k
  · simp [setBit, consBit, (Fin.succ_ne_zero i).symm]
  · simp [setBit, consBit, Fin.succ_inj]

/-- In a sum over a label and a new value for bit `i`, old and new labels can be exchanged. -/
private theorem sum_exchange : (n : Nat) → (i : Fin n) → (g : Reg n → Reg n → GaussInt) →
    sumReg n (fun b => sumBit fun t => g b (setBit b i t)) = sumReg n (fun b => sumBit fun t => g (setBit b i t) b)
  | n + 1, i, g => by
    refine Fin.cases ?_ (fun i => ?_) i
    · simp only [sumReg, set_cons_zero, sumReg_sumBit]
      exact sumBit_comm _
    · simp only [sumReg, set_cons_succ]
      exact sumBit_congr fun s => sum_exchange n i fun b c => g (consBit s b) (consBit s c)

/-- Conjugate transpose. -/
def dagger2 (g : Mat2) : Mat2 := fun x y => conj (g y x)
def dagger4 (g : Mat4) : Mat4 := fun x x' y y' => conj (g y y' x x')

private theorem inner_apply1 (g : Mat2) (i : Fin n) (ψ φ : State n) :
    inner (apply1 g i ψ) φ = inner ψ (apply1 (dagger2 g) i φ) := by
  have h := sum_exchange n i fun b c => mul (mul (conj (g (b i) (c i))) (conj (ψ c))) (φ b)
  simp only [set_same] at h
  simp only [inner, apply1, conj_sumBit, conj_mul, sumBit_mul, mul_sumBit, dagger2, h]
  exact sumReg_congr fun b => sumBit_congr fun t => by rw [mul_comm' (conj _) (conj _), mul_assoc']

private theorem inner_apply2 (g : Mat4) {i j : Fin n} (hij : i ≠ j) (ψ φ : State n) :
    inner (apply2 g i j ψ) φ = inner ψ (apply2 (dagger4 g) i j φ) := by
  let f : Reg n → Reg n → GaussInt := fun b c => mul (mul (conj (g (b i) (b j) (c i) (c j))) (conj (ψ c))) (φ b)
  have h1 := sum_exchange n i fun b c => sumBit fun t => f b (setBit c j t)
  have h2 : ∀ s, _ := fun s => sum_exchange n j fun b c => f (setBit b i s) c
  have e1 : inner (apply2 g i j ψ) φ
      = sumReg n fun b => sumBit fun s => sumBit fun t => f b (setBit (setBit b i s) j t) := by
    simp only [inner, apply2, conj_sumBit, conj_mul, sumBit_mul, f, set_same, set_other _ _ hij]
  have e2 : inner ψ (apply2 (dagger4 g) i j φ)
      = sumReg n fun b => sumBit fun s => sumBit fun t => f (setBit (setBit b j t) i s) b := by
    simp only [inner, apply2, mul_sumBit, dagger4, f, ← set_comm _ hij, set_left _ hij, set_same]
    exact sumReg_congr fun b => sumBit_congr fun s => sumBit_congr fun t => by
      rw [mul_comm' (conj (g _ _ _ _)) (conj (ψ b)), mul_assoc']
  rw [e1, h1, sumReg_sumBit, e2, sumReg_sumBit]
  exact sumBit_congr h2

private theorem regroup2 (a c b₀ b₁ d₀ d₁ x y : GaussInt) :
    add (mul a (add (mul b₀ x) (mul d₀ y))) (mul c (add (mul b₁ x) (mul d₁ y)))
      = add (mul (add (mul a b₀) (mul c b₁)) x) (mul (add (mul a d₀) (mul c d₁)) y) := by
  simp only [mul_add', add_mul', mul_assoc']; exact add4 ..

private theorem dagger_apply1 {g : Mat2} {s} (h : Unitary2 s g) (i : Fin n) (ψ : State n) :
    apply1 (dagger2 g) i (apply1 g i ψ) = fun b => mul (ofInt s) (ψ b) := by
  funext b
  have h0 := h (b i) false
  have h1 := h (b i) true
  have hb := set_self b i
  simp only [sumBit] at h0 h1
  simp only [apply1, set_same, set_set, dagger2, sumBit]
  rw [regroup2, h0, h1]
  cases hbi : b i <;> rw [hbi] at hb <;> simp [hb, add, mul, ofInt]

/-- The two-qubit case: apply the one-qubit regrouping to each of the two summation bits. -/
private theorem dagger_apply2 {g : Mat4} {s} (h : Unitary4 s g) {i j : Fin n} (hij : i ≠ j) (ψ : State n) :
    apply2 (dagger4 g) i j (apply2 g i j ψ) = fun b => mul (ofInt s) (ψ b) := by
  funext b
  have hb : setBit (setBit b i (b i)) j (b j) = b := by rw [set_self, set_self]
  have H := h (b i) (b j)
  have step : apply2 (dagger4 g) i j (apply2 g i j ψ) b = sumBit fun t => sumBit fun t' =>
      mul (sumBit fun r => sumBit fun r' => mul (conj (g r r' (b i) (b j))) (g r r' t t'))
        (ψ (setBit (setBit b i t) j t')) := by
    simp only [apply2, dagger4, set_same, set_other _ _ hij, set_three _ hij, set_set]
    calc _ = sumBit fun r => sumBit fun r' => sumBit fun t => sumBit fun t' =>
          mul (mul (conj (g r r' (b i) (b j))) (g r r' t t')) (ψ (setBit (setBit b i t) j t')) := by
            simp only [mul_sumBit, mul_assoc']
      _ = sumBit fun r => sumBit fun t => sumBit fun r' => sumBit fun t' =>
          mul (mul (conj (g r r' (b i) (b j))) (g r r' t t')) (ψ (setBit (setBit b i t) j t')) :=
            sumBit_congr fun r => sumBit_comm _
      _ = sumBit fun t => sumBit fun r => sumBit fun r' => sumBit fun t' =>
          mul (mul (conj (g r r' (b i) (b j))) (g r r' t t')) (ψ (setBit (setBit b i t) j t')) := sumBit_comm _
      _ = sumBit fun t => sumBit fun r => sumBit fun t' => sumBit fun r' =>
          mul (mul (conj (g r r' (b i) (b j))) (g r r' t t')) (ψ (setBit (setBit b i t) j t')) :=
            sumBit_congr fun t => sumBit_congr fun r => sumBit_comm _
      _ = sumBit fun t => sumBit fun t' => sumBit fun r => sumBit fun r' =>
          mul (mul (conj (g r r' (b i) (b j))) (g r r' t t')) (ψ (setBit (setBit b i t) j t')) :=
            sumBit_congr fun t => sumBit_comm _
      _ = _ := by simp only [sumBit_mul]
  rw [step]
  simp only [H]
  cases hi : b i <;> cases hj : b j <;> rw [hi, hj] at hb <;> simp [sumBit, hb, add, mul, ofInt]

private theorem inner_scale (s : Int) (ψ φ : State n) :
    inner ψ (fun b => mul (ofInt s) (φ b)) = mul (ofInt s) (inner ψ φ) := by
  simp only [inner, mul_left _ (ofInt s), sumReg_mul]

/-- Theorem 1 (One gate inside an n-qubit register): a gate with `G† G = s · I` satisfies
    ⟨G ψ, G φ⟩ = s · ⟨ψ, φ⟩ for all states of the full register. -/
theorem gate_preserves_inner {g : Gate n} {s} (h : g.UnitaryUpTo s) (ψ φ : State n) :
    inner (g.apply ψ) (g.apply φ) = mul (ofInt s) (inner ψ φ) := by
  cases g with
  | one i g => rw [Gate.apply, inner_apply1, dagger_apply1 h, inner_scale]
  | two i j g => rw [Gate.apply, inner_apply2 g h.1, dagger_apply2 h.2 h.1, inner_scale]

/-- Theorem 2 (Composition): for every register size and every list of scaled-unitary gates,
    ⟨C ψ, C φ⟩ = (product of the gate scales) · ⟨ψ, φ⟩. Proved by induction on the circuit. -/
theorem circuit_preserves_inner (C : List (ScaledGate n)) (ψ φ : State n) :
    inner (run (gates C) ψ) (run (gates C) φ) = mul (ofInt (circuitScale C)) (inner ψ φ) := by
  induction C generalizing ψ φ with
  | nil => exact (one_mul' _).symm
  | cons g C ih =>
    show inner (run (gates C) (g.gate.apply ψ)) (run (gates C) (g.gate.apply φ)) = _
    rw [ih, gate_preserves_inner g.unitary, ofInt_mul]; rfl

-- =============================================================================
-- PART IV: THE PUBLISHED GATES
-- =============================================================================

/-- Integer generator (q, a, b, c), standing for the rational generator (a/q, b/q, c/q). -/
structure Generator where
  (q a b c : Int)
/-- Cleared denominator D = q² + a² + b² + c² (`cayleyD` of Theorem 13). -/
def Generator.D (g : Generator) : Int := g.q * g.q + g.a * g.a + g.b * g.b + g.c * g.c
/-- Numerator S = q² − (a² + b² + c²) (`cayleyS` of Theorem 13). -/
def Generator.S (g : Generator) : Int := g.q * g.q - (g.a * g.a + g.b * g.b + g.c * g.c)
/-- D times the Cayley rotation: the entries `cayley00 … cayley11` of Theorem 13. -/
def Generator.rotation (g : Generator) : Mat2
  | false, false => ⟨g.S, -2 * g.q * g.c⟩
  | false, true => ⟨-2 * g.q * g.b, -2 * g.q * g.a⟩
  | true, false => ⟨2 * g.q * g.b, -2 * g.q * g.a⟩
  | true, true => ⟨g.S, 2 * g.q * g.c⟩
/-- √2 times the Yang-Baxter gate R: the matrix `R_int` of Theorem 10. -/
def R_int : Mat4
  | false, false, false, false => ⟨1, 0⟩ | false, false, true, true => ⟨1, 0⟩
  | false, true, false, true => ⟨1, 0⟩ | false, true, true, false => ⟨1, 0⟩
  | true, false, false, true => ⟨-1, 0⟩ | true, false, true, false => ⟨1, 0⟩
  | true, true, false, false => ⟨-1, 0⟩ | true, true, true, true => ⟨1, 0⟩
  | _, _, _, _ => ⟨0, 0⟩

/-- Theorem 3 (Cayley rotation): U_int† U_int = D² · I for all integers q, a, b, c. -/
theorem rotation_unitary (g : Generator) : Unitary2 (g.D * g.D) g.rotation := by
  intro x y
  cases x <;> cases y <;>
    simp only [sumBit, Generator.rotation, Generator.D, Generator.S, if_true, if_false, reduceCtorEq,
      Int.neg_mul, Int.two_mul] <;> gauss

/-- Theorem 4 (Yang-Baxter gate): R_int† R_int = 2 · I on two qubits. -/
theorem R_int_unitary : Unitary4 2 R_int := by unfold Unitary4; decide

/-- D ≥ 1 as soon as q ≠ 0, so every rotation can be normalized. -/
private theorem D_pos (g : Generator) (hq : g.q ≠ 0) : 0 < g.D := by
  have sq : ∀ x : Int, 0 ≤ x * x := fun x => by
    rcases Int.le_total 0 x with h | h
    · exact Int.mul_nonneg h h
    · exact Int.mul_nonneg_of_nonpos_of_nonpos h h
  have h0 : g.q * g.q ≠ 0 := Int.mul_ne_zero hq hq
  have h1 := sq g.q; have h2 := sq g.a; have h3 := sq g.b; have h4 := sq g.c
  unfold Generator.D; omega

-- =============================================================================
-- PART V: THE PUBLISHED BRICKWORK ON n = 2m QUBITS
-- =============================================================================

/-- The k-th R gate of layer l acts on qubits (2k + o, 2k + 1 + o) mod 2m, with o = l mod 2. -/
def bond (m l : Nat) (k : Fin m) : Fin (2 * m) × Fin (2 * m) :=
  have : 0 < 2 * m := by have := k.isLt; omega
  (⟨(2 * k.val + l % 2) % (2 * m), Nat.mod_lt _ this⟩, ⟨(2 * k.val + 1 + l % 2) % (2 * m), Nat.mod_lt _ this⟩)

private theorem bond_distinct (m l : Nat) (k : Fin m) : (bond m l k).1 ≠ (bond m l k).2 := by
  intro h
  have h : (2 * k.val + l % 2) % (2 * m) = (2 * k.val + 1 + l % 2) % (2 * m) := congrArg Fin.val h
  have hk := k.isLt
  rw [Nat.mod_eq_of_lt (by omega : 2 * k.val + l % 2 < 2 * m)] at h
  rcases Nat.lt_or_ge (2 * k.val + 1 + l % 2) (2 * m) with h1 | h1
  · rw [Nat.mod_eq_of_lt h1] at h; omega
  · rw [show 2 * k.val + 1 + l % 2 = 2 * m by omega, Nat.mod_self] at h; omega

/-- Layer l: one rotation on every qubit, then R on every bond. -/
def layer (m : Nat) (gen : Nat → Nat → Generator) (l : Nat) : List (ScaledGate (2 * m)) :=
  (List.finRange (2 * m)).map (fun k => ⟨.one k (gen l k).rotation, (gen l k).D * (gen l k).D, rotation_unitary _⟩) ++
  (List.finRange m).map (fun k => ⟨.two (bond m l k).1 (bond m l k).2 R_int, 2, bond_distinct m l k, R_int_unitary⟩)

/-- The published circuit with depth L. `gen l k` is the generator in layer l on qubit k. -/
def publishedCircuit (m : Nat) (gen : Nat → Nat → Generator) : Nat → List (ScaledGate (2 * m))
  | 0 => []
  | L + 1 => publishedCircuit m gen L ++ layer m gen L

/-- ∏_{k<n} f k. -/
def prodTo (f : Nat → Int) : Nat → Int
  | 0 => 1
  | n + 1 => prodTo f n * f n

/-- The scale S = (∏_{l<L} ∏_{k<2m} D(l,k)²) · 2^(L·m). -/
def publishedScale (m : Nat) (gen : Nat → Nat → Generator) (L : Nat) : Int :=
  prodTo (fun l => prodTo (fun k => (gen l k).D * (gen l k).D) (2 * m)) L * 2 ^ (L * m)

private theorem scale_append (C E : List (ScaledGate n)) : circuitScale (C ++ E) = circuitScale C * circuitScale E := by
  induction C with
  | nil => exact (Int.one_mul _).symm
  | cons g C ih => simp only [List.cons_append, circuitScale, ih, Int.mul_assoc]

private theorem scale_finRange (n : Nat) (f : Nat → Int) (G : Fin n → ScaledGate N) (h : ∀ k, (G k).scale = f k) :
    circuitScale ((List.finRange n).map G) = prodTo f n := by
  induction n with
  | zero => simp [circuitScale, prodTo]
  | succ n ih =>
    rw [List.finRange_succ_last, List.map_append, scale_append, List.map_map]
    rw [show circuitScale ((List.finRange n).map (G ∘ Fin.castSucc)) = prodTo f n from ih _ fun k => h k.castSucc]
    simp [circuitScale, prodTo, h]

private theorem prodTo_const (c : Int) (n : Nat) : prodTo (fun _ => c) n = c ^ n := by
  induction n with
  | zero => rfl
  | succ n ih => rw [prodTo, ih, Int.pow_succ]

private theorem pow_add' (c : Int) (a b : Nat) : c ^ (a + b) = c ^ a * c ^ b := by
  induction b with
  | zero => exact (Int.mul_one _).symm
  | succ b ih => rw [← Nat.add_assoc, Int.pow_succ, ih, Int.pow_succ, Int.mul_assoc]

/-- Theorem 5 (Explicit scale): the gate scales of the published circuit multiply to
    S = (∏_{l<L} ∏_{k<2m} D(l,k)²) · 2^(L·m). The circuit has L·m gates R, each contributing 2. -/
theorem published_scale (m : Nat) (gen : Nat → Nat → Generator) (L : Nat) :
    circuitScale (publishedCircuit m gen L) = publishedScale m gen L := by
  induction L with
  | zero => simp [publishedCircuit, circuitScale, publishedScale, prodTo]
  | succ L ih =>
    rw [publishedCircuit, scale_append, ih, layer, scale_append,
      scale_finRange (2 * m) (fun k => (gen L k).D * (gen L k).D) _ (fun _ => rfl),
      scale_finRange m (fun _ => 2) _ (fun _ => rfl), prodTo_const]
    rw [publishedScale, publishedScale, prodTo, Nat.succ_mul L, pow_add']
    simp only [Int.mul_assoc, Int.mul_left_comm]

/-- Theorem 6 (The scale is positive), so 1/√S exists and the circuit can be normalized. -/
theorem published_scale_pos (m : Nat) (gen : Nat → Nat → Generator) (hq : ∀ l k, (gen l k).q ≠ 0) (L : Nat) :
    0 < publishedScale m gen L := by
  have pos : ∀ (f : Nat → Int) (n : Nat), (∀ k, 0 < f k) → 0 < prodTo f n := fun f n h => by
    induction n with
    | zero => exact Int.one_pos
    | succ n ih => exact Int.mul_pos ih (h n)
  exact Int.mul_pos (pos _ _ fun l => pos _ _ fun k => Int.mul_pos (D_pos _ (hq l k)) (D_pos _ (hq l k)))
    (Int.pow_pos (by decide))

/-- Theorem 7 (WHOLE-CIRCUIT UNITARITY): for every register of 2m qubits, every depth L, every choice
    of integer generators and all states ψ, φ, the published circuit C satisfies
    ⟨C ψ, C φ⟩ = S · ⟨ψ, φ⟩ with S as in Theorem 5. Hence C/√S preserves all inner products. -/
theorem published_circuit_unitary (m : Nat) (gen : Nat → Nat → Generator) (L : Nat) (ψ φ : State (2 * m)) :
    inner (run (gates (publishedCircuit m gen L)) ψ) (run (gates (publishedCircuit m gen L)) φ)
      = mul (ofInt (publishedScale m gen L)) (inner ψ φ) := by
  rw [circuit_preserves_inner, published_scale]

/-- Theorem 8 (Correspondence check): for n = 10 the two kinds of layer place R exactly where
    `run_v6_experiments.py` does, including the wrap-around pair (9, 0) in odd layers. -/
theorem published_bonds_ten :
    ((List.finRange 5).map fun k => ((bond 5 0 k).1.val, (bond 5 0 k).2.val)) = [(0,1), (2,3), (4,5), (6,7), (8,9)] ∧
    ((List.finRange 5).map fun k => ((bond 5 1 k).1.val, (bond 5 1 k).2.val)) = [(1,2), (3,4), (5,6), (7,8), (9,0)] := by
  decide

end PublishedCircuit

-- Axiom audit of all headline theorems (standard Lean axioms only)
#print axioms PublishedCircuit.gate_preserves_inner
#print axioms PublishedCircuit.circuit_preserves_inner
#print axioms PublishedCircuit.rotation_unitary
#print axioms PublishedCircuit.R_int_unitary
#print axioms PublishedCircuit.published_scale
#print axioms PublishedCircuit.published_scale_pos
#print axioms PublishedCircuit.published_circuit_unitary
#print axioms PublishedCircuit.published_bonds_ten
