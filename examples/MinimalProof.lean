/-!
Minimal standalone Lean 4 example for the `MixScienceHistoireLean` studio.
Zero external dependencies, zero `sorry`, standard axioms only.
-/

namespace MixScienceHistoireLean.Example

/-!
======================================================================
ANNEXE A.1 | Dual-Scale AM-GM Integer Inequality
======================================================================
-/

/-- Helper: every integer square is non-negative. -/
private theorem int_sq_nonneg (x : Int) : x * x ≥ 0 := by
  by_cases h : x ≥ 0
  · exact Int.mul_nonneg h h
  · have hneg : -x ≥ 0 := by omega
    have heq : (-x) * (-x) = x * x := by rw [Int.neg_mul_neg]
    rw [← heq]
    exact Int.mul_nonneg hneg hneg

/-- For all integers `R` and `a`, `R² + a² ≥ 2aR`. -/
theorem dual_scale_sq_ge_two_prod (R a : Int) : R * R + a * a ≥ 2 * a * R := by
  have hsq : (R - a) * (R - a) ≥ 0 := int_sq_nonneg (R - a)
  have hexp : (R - a) * (R - a) = R * R - 2 * a * R + a * a := by
    rw [Int.sub_mul, Int.mul_sub, Int.mul_sub]
    have h1 : R * a = a * R := Int.mul_comm R a
    have h2 : a * R + a * R = 2 * a * R := by
      have h2a : a + a = 2 * a := by omega
      rw [← Int.add_mul, h2a]
    rw [h1, ← h2]
    omega
  omega

/-!
======================================================================
ANNEXE A.2 | Human Comprehension Gate for Formal Proofs
======================================================================
-/

structure TransferCertificate where
  kernelZeroSorry : Bool
  statementFidelityChecked : Bool
  independentReplay : Bool
  humanUnderstood : Bool

def transferAccepted (c : TransferCertificate) : Bool :=
  c.kernelZeroSorry && c.statementFidelityChecked && c.independentReplay && c.humanUnderstood

/-- A Lean 4 proof without human comprehension is never accepted as transferred knowledge. -/
theorem lean_without_comprehension_rejected :
    transferAccepted {
      kernelZeroSorry := true
      statementFidelityChecked := true
      independentReplay := true
      humanUnderstood := false
    } = false := rfl

/-- Only a fully audited, replayed, and human-understood certificate passes the gate. -/
theorem full_certificate_accepted :
    transferAccepted {
      kernelZeroSorry := true
      statementFidelityChecked := true
      independentReplay := true
      humanUnderstood := true
    } = true := rfl

end MixScienceHistoireLean.Example
