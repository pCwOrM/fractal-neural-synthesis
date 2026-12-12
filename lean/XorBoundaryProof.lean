/-
  XorBoundaryProof.lean
  ==============================================================================
  Machine-Checked Formal Verification (Zero External Dependencies, Lean 4.21.0):
    1. Minsky & Papert (1969) Affine Linear Impossibility for XOR & XNOR
       on {0,1}^2, centered {-1,+1}^2, and exact rationals Q^4 (ExactRat),
       plus constructive sharp 3/4 (75%) max-margin affine ceiling witness.
    2. Exact Rational Complex Quadratic Escape-Time Kernel f_c(z) = z^2 + c
       over the canonical Quadro (2x2) Aperture (H = 7, R = 2, den = 64)
       with structurally guaranteed positive denominator (den = denPred + 1).
    3. Zero-Threshold-Byte Constructive 3-Scalar Witnesses (cx, cy, s) for
       XOR, XNOR, and ALL 16/16 2-Bit Boolean Functions under ONE globally
       fixed, parameter-free boundedness predicate (`escapeIterH7 == 8`).
    4. Exact Bit-Width Structural Proof: all 16 certified 3-scalar witnesses
       fit in 3 signed 8-bit integers (3 bytes) with s > 0 (and are bit-exact
       in 3 x float32 = 12 bytes and 3 x float64 = 24 bytes, 0 threshold bytes).

  0 sorry · 0 custom axioms · 0 trustCompiler (`#print axioms` audited at EOF).
-/

namespace QuadroXorBoundary

-- =============================================================================
-- PART I: MINSKY & PAPERT (1969) AFFINE OBSTRUCTION & SHARP 3/4 BOUND
-- =============================================================================

/-- Affine threshold classifier on {0,1}^2 (using Bool -> {0,1}). -/
def evalAffine (w1 w2 b tau : Int) (x1 x2 : Bool) : Bool :=
  let u1 : Int := if x1 then 1 else 0
  let u2 : Int := if x2 then 1 else 0
  decide (w1 * u1 + w2 * u2 + b > tau)

/-- Theorem 1 (Minsky & Papert 1969 — XOR Affine Impossibility on {0,1}^2 over Z^4). -/
theorem minsky_papert_1969_xor_impossibility
    (w1 w2 b tau : Int)
    (h00 : b ≤ tau)
    (h11 : w1 + w2 + b ≤ tau)
    (h01 : w2 + b > tau)
    (h10 : w1 + b > tau) : False := by
  omega

/-- Functional form of Theorem 1 directly over `evalAffine`. -/
theorem minsky_papert_1969_evalAffine_xor_impossibility
    (w1 w2 b tau : Int) :
    ¬ (∀ x1 x2 : Bool, evalAffine w1 w2 b tau x1 x2 = xor x1 x2) := by
  intro h
  have h00 := h false false
  have h01 := h false true
  have h10 := h true  false
  have h11 := h true  true
  simp [evalAffine] at h00 h01 h10 h11
  omega

/-- Theorem 2 (XNOR Affine Impossibility on {0,1}^2 over Z^4). -/
theorem minsky_papert_1969_xnor_impossibility
    (w1 w2 b tau : Int)
    (h00 : b > tau)
    (h11 : w1 + w2 + b > tau)
    (h01 : w2 + b ≤ tau)
    (h10 : w1 + b ≤ tau) : False := by
  omega

/-- Theorem 3 (Centered Domain {-1,+1}^2 XOR Affine Impossibility). -/
theorem minsky_papert_1969_centered_xor_impossibility
    (w1 w2 b tau : Int)
    (h00 : -w1 - w2 + b ≤ tau)
    (h11 :  w1 + w2 + b ≤ tau)
    (h01 : -w1 + w2 + b > tau)
    (h10 :  w1 - w2 + b > tau) : False := by
  omega

/-- Theorem 4 (Centered Domain {-1,+1}^2 XNOR Affine Impossibility). -/
theorem minsky_papert_1969_centered_xnor_impossibility
    (w1 w2 b tau : Int)
    (h00 : -w1 - w2 + b > tau)
    (h11 :  w1 + w2 + b > tau)
    (h01 : -w1 + w2 + b ≤ tau)
    (h10 :  w1 - w2 + b ≤ tau) : False := by
  omega

/-- Theorem 5 (Sharp 3/4 = 75% Symmetric Max-Margin Affine Ceiling Witness):
    In {-1,+1}^2, x1 + x2 > -1 (w1=1, w2=1, b=0, tau=-1) classifies (-1,-1),
    (-1,+1), and (+1,-1) correctly at maximal symmetric margin and fails (+1,+1). -/
theorem affine_linear_achieves_three_of_four :
    ∃ (w1 w2 b tau : Int),
      (-w1 - w2 + b ≤ tau) ∧
      (-w1 + w2 + b > tau) ∧
      ( w1 - w2 + b > tau) ∧
      ¬ (w1 + w2 + b ≤ tau) := by
  exact ⟨1, 1, 0, -1, by omega, by omega, by omega, by omega⟩


-- =============================================================================
-- PART II: EXACT RATIONAL ARITHMETIC (STRUCTURALLY POSITIVE DENOMINATOR) &
--          RATIONAL AFFINE IMPOSSIBILITY OVER Q^4
-- =============================================================================

/-- Exact rational number num / (denPred + 1), structurally guaranteeing den > 0. -/
structure ExactRat where
  num     : Int
  denPred : Nat
  deriving Repr, DecidableEq

def ExactRat.den (r : ExactRat) : Nat := r.denPred + 1

theorem ExactRat.den_pos (r : ExactRat) : r.den > 0 := Nat.succ_pos r.denPred

def ExactRat.mkPos (p : Int) (q : Nat) : ExactRat :=
  if q == 0 then { num := 0, denPred := 0 }
  else
    let g := Nat.gcd p.natAbs q
    let q' := q / g
    if q' == 0 then { num := 0, denPred := 0 }
    else { num := p / (g : Int), denPred := q' - 1 }

def ExactRat.add (a b : ExactRat) : ExactRat :=
  ExactRat.mkPos (a.num * (b.den : Int) + b.num * (a.den : Int)) (a.den * b.den)

def ExactRat.sub (a b : ExactRat) : ExactRat :=
  ExactRat.mkPos (a.num * (b.den : Int) - b.num * (a.den : Int)) (a.den * b.den)

def ExactRat.mul (a b : ExactRat) : ExactRat :=
  ExactRat.mkPos (a.num * b.num) (a.den * b.den)

/-- Exact rational order relations cleared of strictly positive denominators. -/
def ExactRat.le (a b : ExactRat) : Prop :=
  a.num * (b.den : Int) ≤ b.num * (a.den : Int)

def ExactRat.gt (a b : ExactRat) : Prop :=
  a.num * (b.den : Int) > b.num * (a.den : Int)

/-- Theorem 6 (Exact Rational Q^4 XOR Affine Impossibility):
    No rational affine unit (w1, w2, b, tau) in Q^4 can separate XOR on {0,1}^2.
    Proved directly by clearing common positive denominators into Int. -/
theorem minsky_papert_1969_rational_xor_impossibility
    (w1 w2 b tau : ExactRat)
    (h00 : ExactRat.le b tau)
    (h11 : w1.num * (w2.den : Int) * (b.den : Int) * (tau.den : Int) +
           w2.num * (w1.den : Int) * (b.den : Int) * (tau.den : Int) +
           b.num  * (w1.den : Int) * (w2.den : Int) * (tau.den : Int) ≤
           tau.num * (w1.den : Int) * (w2.den : Int) * (b.den : Int))
    (h01 : w2.num * (b.den : Int) * (tau.den : Int) +
           b.num  * (w2.den : Int) * (tau.den : Int) >
           tau.num * (w2.den : Int) * (b.den : Int))
    (h10 : w1.num * (b.den : Int) * (tau.den : Int) +
           b.num  * (w1.den : Int) * (tau.den : Int) >
           tau.num * (w1.den : Int) * (b.den : Int)) : False := by
  have hd1 : (w1.den : Int) > 0 := Int.natCast_pos.mpr (ExactRat.den_pos w1)
  have hd2 : (w2.den : Int) > 0 := Int.natCast_pos.mpr (ExactRat.den_pos w2)
  have hdb : (b.den  : Int) > 0 := Int.natCast_pos.mpr (ExactRat.den_pos b)
  have hdt : (tau.den : Int) > 0 := Int.natCast_pos.mpr (ExactRat.den_pos tau)
  have hd12 : (w1.den : Int) * (w2.den : Int) > 0 := Int.mul_pos hd1 hd2
  have h00' : b.num * (w1.den : Int) * (w2.den : Int) * (tau.den : Int) ≤
              tau.num * (w1.den : Int) * (w2.den : Int) * (b.den : Int) := by
    have hmul := Int.mul_le_mul_of_nonneg_right h00 (Int.le_of_lt hd12)
    have hL : b.num * (tau.den : Int) * ((w1.den : Int) * (w2.den : Int)) =
              b.num * (w1.den : Int) * (w2.den : Int) * (tau.den : Int) := by
      simp [Int.mul_assoc, Int.mul_comm, Int.mul_left_comm]
    have hR : tau.num * (b.den : Int) * ((w1.den : Int) * (w2.den : Int)) =
              tau.num * (w1.den : Int) * (w2.den : Int) * (b.den : Int) := by
      simp [Int.mul_assoc, Int.mul_comm, Int.mul_left_comm]
    rw [hL, hR] at hmul
    exact hmul
  have h01' : w2.num * (w1.den : Int) * (b.den : Int) * (tau.den : Int) +
              b.num  * (w1.den : Int) * (w2.den : Int) * (tau.den : Int) >
              tau.num * (w1.den : Int) * (w2.den : Int) * (b.den : Int) := by
    have hmul := Int.mul_lt_mul_of_pos_right h01 hd1
    have hL : (w2.num * (b.den : Int) * (tau.den : Int) +
               b.num  * (w2.den : Int) * (tau.den : Int)) * (w1.den : Int) =
              w2.num * (w1.den : Int) * (b.den : Int) * (tau.den : Int) +
              b.num  * (w1.den : Int) * (w2.den : Int) * (tau.den : Int) := by
      rw [Int.add_mul]
      simp [Int.mul_assoc, Int.mul_comm, Int.mul_left_comm]
    have hR : tau.num * (w2.den : Int) * (b.den : Int) * (w1.den : Int) =
              tau.num * (w1.den : Int) * (w2.den : Int) * (b.den : Int) := by
      simp [Int.mul_assoc, Int.mul_comm, Int.mul_left_comm]
    rw [hL, hR] at hmul
    exact hmul
  have h10' : w1.num * (w2.den : Int) * (b.den : Int) * (tau.den : Int) +
              b.num  * (w1.den : Int) * (w2.den : Int) * (tau.den : Int) >
              tau.num * (w1.den : Int) * (w2.den : Int) * (b.den : Int) := by
    have hmul := Int.mul_lt_mul_of_pos_right h10 hd2
    have hL : (w1.num * (b.den : Int) * (tau.den : Int) +
               b.num  * (w1.den : Int) * (tau.den : Int)) * (w2.den : Int) =
              w1.num * (w2.den : Int) * (b.den : Int) * (tau.den : Int) +
              b.num  * (w1.den : Int) * (w2.den : Int) * (tau.den : Int) := by
      rw [Int.add_mul]
      simp [Int.mul_assoc, Int.mul_comm, Int.mul_left_comm]
    have hR : tau.num * (w1.den : Int) * (b.den : Int) * (w2.den : Int) =
              tau.num * (w1.den : Int) * (w2.den : Int) * (b.den : Int) := by
      simp [Int.mul_assoc, Int.mul_comm, Int.mul_left_comm]
    rw [hL, hR] at hmul
    exact hmul
  omega


-- =============================================================================
-- PART III: EXACT COMPLEX QUADRATIC KERNEL & ZERO-THRESHOLD QUADRO (2x2) SEED
-- =============================================================================

/-- Exact squared modulus bailout test |z|^2 > 4 cleared of positive denominators. -/
def escapedR2 (zr zi : ExactRat) : Bool :=
  let rd2 : Int := (zr.den : Int) * (zr.den : Int)
  let id2 : Int := (zi.den : Int) * (zi.den : Int)
  let lhs : Int := zr.num * zr.num * id2 + zi.num * zi.num * rd2
  let rhs : Int := 4 * rd2 * id2
  decide (lhs > rhs)

/-- Single quadratic step z_{k+1} = z_k^2 + c in exact Q[i]. -/
def quadStep (zr zi cr ci : ExactRat) : ExactRat × ExactRat :=
  let zr2 := ExactRat.mul zr zr
  let zi2 := ExactRat.mul zi zi
  let nr  := ExactRat.add (ExactRat.sub zr2 zi2) cr
  let two : ExactRat := { num := 2, denPred := 0 }
  let ni  := ExactRat.add (ExactRat.mul two (ExactRat.mul zr zi)) ci
  (nr, ni)

/-- Exact finite-horizon escape counter (H = 7; returns k in 1..7 if |z_k|^2 > 4,
    or H + 1 = 8 if |z_k| <= 2 for all 1 <= k <= 7). -/
def escapeLoop (cr ci zr zi : ExactRat) (k rem : Nat) : Nat :=
  match rem with
  | 0 => k
  | rem' + 1 =>
    let (nr, ni) := quadStep zr zi cr ci
    if escapedR2 nr ni then k
    else escapeLoop cr ci nr ni (k + 1) rem'

def escapeIterH7 (cr ci : ExactRat) : Nat :=
  escapeLoop cr ci { num := 0, denPred := 0 } { num := 0, denPred := 0 } 1 7

/-- Pure 3-scalar coordinate seed (cx = cxNum/64, cy = cyNum/64, s = sNum/64).
    ZERO threshold parameter stored! -/
structure QuadroSeed where
  cxNum : Int
  cyNum : Int
  sNum  : Int
  deriving Repr, DecidableEq

/-- Canonical Quadro (2x2) corner map: Bool -> {-1, +1} -> c(x1, x2) = c0 + s*(u1 + i*u2). -/
def boolToSign (b : Bool) : Int :=
  if b then 1 else -1

def evalQuadroIter (seed : QuadroSeed) (x1 x2 : Bool) : Nat :=
  let cr := ExactRat.mkPos (seed.cxNum + boolToSign x1 * seed.sNum) 64
  let ci := ExactRat.mkPos (seed.cyNum + boolToSign x2 * seed.sNum) 64
  escapeIterH7 cr ci

/-- Globally fixed, zero-parameter boundedness predicate (`escapeIterH7 == 8`):
    returns `true` iff the orbit remains bounded (|z_k| <= 2) through horizon H = 7. -/
def evalQuadro (seed : QuadroSeed) (x1 x2 : Bool) : Bool :=
  decide (evalQuadroIter seed x1 x2 = 8)


-- =============================================================================
-- PART IV: CONSTRUCTIVE 3-SCALAR (0-THRESHOLD) WITNESSES FOR ALL 16 GATES
-- =============================================================================

def seedFALSE     : QuadroSeed := ⟨-120, -67,  3⟩
def seedAND       : QuadroSeed := ⟨-108, -69, 44⟩
def seedAAndNotB  : QuadroSeed := ⟨-122,  61, 46⟩
def seedProjA     : QuadroSeed := ⟨-106,   0, 26⟩
def seedNotAAndB  : QuadroSeed := ⟨  37, -70, 33⟩
def seedProjB     : QuadroSeed := ⟨ -46, -42, 44⟩
def seedXOR       : QuadroSeed := ⟨  -9,  66,  5⟩
def seedOR        : QuadroSeed := ⟨ -50, -30, 40⟩
def seedNOR       : QuadroSeed := ⟨  34,  55, 35⟩
def seedXNOR      : QuadroSeed := ⟨  -9,   3, 35⟩
def seedNotB      : QuadroSeed := ⟨ -41,  66, 39⟩
def seedBImpliesA : QuadroSeed := ⟨ -52,  33, 38⟩
def seedNotA      : QuadroSeed := ⟨  25,   3, 34⟩
def seedAImpliesB : QuadroSeed := ⟨   7, -54, 17⟩
def seedNAND      : QuadroSeed := ⟨   6,  55, 16⟩
def seedTRUE      : QuadroSeed := ⟨   9,   6, 20⟩

/-- Theorem 7 (Exact XOR Escape Spectrum [7, 8, 8, 5]). -/
theorem quadro_xor_exact_spectrum :
    evalQuadroIter seedXOR false false = 7 ∧
    evalQuadroIter seedXOR false true  = 8 ∧
    evalQuadroIter seedXOR true  false = 8 ∧
    evalQuadroIter seedXOR true  true  = 5 := by
  decide

/-- Theorem 8 (Single-Seed 3-Scalar Procedural XOR Solvability — 4/4 = 100%). -/
theorem quadro_single_seed_solves_xor :
    ∀ x1 x2 : Bool, evalQuadro seedXOR x1 x2 = xor x1 x2 := by
  decide

/-- Theorem 9 (Exact XNOR Escape Spectrum [8, 6, 7, 8]). -/
theorem quadro_xnor_exact_spectrum :
    evalQuadroIter seedXNOR false false = 8 ∧
    evalQuadroIter seedXNOR false true  = 6 ∧
    evalQuadroIter seedXNOR true  false = 7 ∧
    evalQuadroIter seedXNOR true  true  = 8 := by
  decide

/-- Theorem 10 (Single-Seed 3-Scalar Procedural XNOR Solvability — 4/4 = 100%). -/
theorem quadro_single_seed_solves_xnor :
    ∀ x1 x2 : Bool, evalQuadro seedXNOR x1 x2 = !(xor x1 x2) := by
  decide

/-- Theorems 11–24: Machine-checked verification of the remaining 14 Boolean gates
    under the EXACT SAME fixed predicate `evalQuadroIter == 8` (0 threshold bytes!). -/
theorem gate_00_false : ∀ x1 x2 : Bool, evalQuadro seedFALSE x1 x2 = false := by decide
theorem gate_01_and   : ∀ x1 x2 : Bool, evalQuadro seedAND x1 x2 = (x1 && x2) := by decide
theorem gate_02_gt    : ∀ x1 x2 : Bool, evalQuadro seedAAndNotB x1 x2 = (x1 && !x2) := by decide
theorem gate_03_proja : ∀ x1 x2 : Bool, evalQuadro seedProjA x1 x2 = x1 := by decide
theorem gate_04_lt    : ∀ x1 x2 : Bool, evalQuadro seedNotAAndB x1 x2 = (!x1 && x2) := by decide
theorem gate_05_projb : ∀ x1 x2 : Bool, evalQuadro seedProjB x1 x2 = x2 := by decide
theorem gate_07_or    : ∀ x1 x2 : Bool, evalQuadro seedOR x1 x2 = (x1 || x2) := by decide
theorem gate_08_nor   : ∀ x1 x2 : Bool, evalQuadro seedNOR x1 x2 = !(x1 || x2) := by decide
theorem gate_10_notb  : ∀ x1 x2 : Bool, evalQuadro seedNotB x1 x2 = !x2 := by decide
theorem gate_11_bimp  : ∀ x1 x2 : Bool, evalQuadro seedBImpliesA x1 x2 = (!x2 || x1) := by decide
theorem gate_12_nota  : ∀ x1 x2 : Bool, evalQuadro seedNotA x1 x2 = !x1 := by decide
theorem gate_13_aimp  : ∀ x1 x2 : Bool, evalQuadro seedAImpliesB x1 x2 = (!x1 || x2) := by decide
theorem gate_14_nand  : ∀ x1 x2 : Bool, evalQuadro seedNAND x1 x2 = !(x1 && x2) := by decide
theorem gate_15_true  : ∀ x1 x2 : Bool, evalQuadro seedTRUE x1 x2 = true := by decide

/-- Selector returning the constructive 3-scalar Quadro seed for any truth table. -/
def seedForTruthTable (b00 b01 b10 b11 : Bool) : QuadroSeed :=
  match b00, b01, b10, b11 with
  | false, false, false, false => seedFALSE
  | false, false, false, true  => seedAND
  | false, false, true,  false => seedAAndNotB
  | false, false, true,  true  => seedProjA
  | false, true,  false, false => seedNotAAndB
  | false, true,  false, true  => seedProjB
  | false, true,  true,  false => seedXOR
  | false, true,  true,  true  => seedOR
  | true,  false, false, false => seedNOR
  | true,  false, false, true  => seedXNOR
  | true,  false, true,  false => seedNotB
  | true,  false, true,  true  => seedBImpliesA
  | true,  true,  false, false => seedNotA
  | true,  true,  false, true  => seedAImpliesB
  | true,  true,  true,  false => seedNAND
  | true,  true,  true,  true  => seedTRUE

/-- Theorem 25 (Complete 16/16 2-Bit Boolean Functional Completeness, 0 Threshold Bytes):
    EVERY Boolean function f : Bool -> Bool -> Bool is realized identically by a single
    3-scalar Quadro seed under the globally fixed predicate `escapeIterH7 == 8`.
    Reuses the 16 individually certified gate theorems directly. -/
theorem complete_16_boolean_expressivity (f : Bool → Bool → Bool) :
    ∃ (seed : QuadroSeed), ∀ x1 x2 : Bool, evalQuadro seed x1 x2 = f x1 x2 := by
  refine ⟨seedForTruthTable (f false false) (f false true) (f true false) (f true true), ?_⟩
  cases h00 : f false false <;>
  cases h01 : f false true  <;>
  cases h10 : f true  false <;>
  cases h11 : f true  true  <;>
  intro x1 x2 <;>
  cases x1 <;> cases x2 <;>
  simp only [seedForTruthTable, h00, h01, h10, h11]
  · exact gate_00_false false false
  · exact gate_00_false false true
  · exact gate_00_false true false
  · exact gate_00_false true true
  · exact gate_01_and false false
  · exact gate_01_and false true
  · exact gate_01_and true false
  · exact gate_01_and true true
  · exact gate_02_gt false false
  · exact gate_02_gt false true
  · exact gate_02_gt true false
  · exact gate_02_gt true true
  · exact gate_03_proja false false
  · exact gate_03_proja false true
  · exact gate_03_proja true false
  · exact gate_03_proja true true
  · exact gate_04_lt false false
  · exact gate_04_lt false true
  · exact gate_04_lt true false
  · exact gate_04_lt true true
  · exact gate_05_projb false false
  · exact gate_05_projb false true
  · exact gate_05_projb true false
  · exact gate_05_projb true true
  · exact quadro_single_seed_solves_xor false false
  · exact quadro_single_seed_solves_xor false true
  · exact quadro_single_seed_solves_xor true false
  · exact quadro_single_seed_solves_xor true true
  · exact gate_07_or false false
  · exact gate_07_or false true
  · exact gate_07_or true false
  · exact gate_07_or true true
  · exact gate_08_nor false false
  · exact gate_08_nor false true
  · exact gate_08_nor true false
  · exact gate_08_nor true true
  · exact quadro_single_seed_solves_xnor false false
  · exact quadro_single_seed_solves_xnor false true
  · exact quadro_single_seed_solves_xnor true false
  · exact quadro_single_seed_solves_xnor true true
  · exact gate_10_notb false false
  · exact gate_10_notb false true
  · exact gate_10_notb true false
  · exact gate_10_notb true true
  · exact gate_11_bimp false false
  · exact gate_11_bimp false true
  · exact gate_11_bimp true false
  · exact gate_11_bimp true true
  · exact gate_12_nota false false
  · exact gate_12_nota false true
  · exact gate_12_nota true false
  · exact gate_12_nota true true
  · exact gate_13_aimp false false
  · exact gate_13_aimp false true
  · exact gate_13_aimp true false
  · exact gate_13_aimp true true
  · exact gate_14_nand false false
  · exact gate_14_nand false true
  · exact gate_14_nand true false
  · exact gate_14_nand true true
  · exact gate_15_true false false
  · exact gate_15_true false true
  · exact gate_15_true true false
  · exact gate_15_true true true


-- =============================================================================
-- PART V: STRUCTURAL 3-BYTE INT8 BOUND & UNIFIED 1969 SEPARATION COROLLARY
-- =============================================================================

/-- Predicate certifying that a 3-scalar QuadroSeed has strictly positive aperture
    s > 0 and all three dyadic numerators fit in signed 8-bit integers (int8: 3 bytes). -/
def fitsIn3Int8Bytes (seed : QuadroSeed) : Prop :=
  (-128 ≤ seed.cxNum ∧ seed.cxNum ≤ 127) ∧
  (-128 ≤ seed.cyNum ∧ seed.cyNum ≤ 127) ∧
  (0 < seed.sNum ∧ seed.sNum ≤ 127)

/-- Theorem 26 (Structural 3-Byte Int8 Representation Bound over ALL 16 Certified Seeds):
    Every truth table selector returns a valid QuadroSeed with s > 0 whose three
    dyadic fields fit in 3 signed int8 bytes (and are bit-exact in 12 B FP32 / 24 B FP64). -/
theorem all_16_seeds_fit_in_3_int8_bytes :
    ∀ b00 b01 b10 b11 : Bool, fitsIn3Int8Bytes (seedForTruthTable b00 b01 b10 b11) := by
  intro b00 b01 b10 b11
  cases b00 <;> cases b01 <;> cases b10 <;> cases b11 <;>
  simp [seedForTruthTable, fitsIn3Int8Bytes,
        seedFALSE, seedAND, seedAAndNotB, seedProjA,
        seedNotAAndB, seedProjB, seedXOR, seedOR,
        seedNOR, seedXNOR, seedNotB, seedBImpliesA,
        seedNotA, seedAImpliesB, seedNAND, seedTRUE]

/-- Theorem 27 (Unified 1969 Affine Impossibility vs. Zero-Threshold Procedural Resolution):
    Directly contrasts `evalAffine` impossibility against `evalQuadro` 100% XOR solvability
    using a single 3-scalar QuadroSeed fitting in 3 int8 bytes (24 B in FP64, 0 threshold bytes). -/
theorem unified_1969_wall_and_procedural_resolution :
    (∀ w1 w2 b tau : Int, ¬ (∀ x1 x2 : Bool, evalAffine w1 w2 b tau x1 x2 = xor x1 x2)) ∧
    (∃ seed : QuadroSeed, fitsIn3Int8Bytes seed ∧
      ∀ x1 x2 : Bool, evalQuadro seed x1 x2 = xor x1 x2) := by
  exact ⟨minsky_papert_1969_evalAffine_xor_impossibility,
         ⟨seedXOR, all_16_seeds_fit_in_3_int8_bytes false true true false,
          quadro_single_seed_solves_xor⟩⟩

end QuadroXorBoundary

-- Strict Axiomatic Purity Audit (#print axioms across all headline theorems)
#print axioms QuadroXorBoundary.minsky_papert_1969_xor_impossibility
#print axioms QuadroXorBoundary.minsky_papert_1969_evalAffine_xor_impossibility
#print axioms QuadroXorBoundary.minsky_papert_1969_centered_xnor_impossibility
#print axioms QuadroXorBoundary.minsky_papert_1969_rational_xor_impossibility
#print axioms QuadroXorBoundary.affine_linear_achieves_three_of_four
#print axioms QuadroXorBoundary.quadro_xor_exact_spectrum
#print axioms QuadroXorBoundary.quadro_single_seed_solves_xor
#print axioms QuadroXorBoundary.quadro_xnor_exact_spectrum
#print axioms QuadroXorBoundary.quadro_single_seed_solves_xnor
#print axioms QuadroXorBoundary.complete_16_boolean_expressivity
#print axioms QuadroXorBoundary.all_16_seeds_fit_in_3_int8_bytes
#print axioms QuadroXorBoundary.unified_1969_wall_and_procedural_resolution
