import Mathlib

def find? {K V : Type} [BEq K] [BEq V] (m : Map K V) (k : K) : Option V :=
  m.entries.find? (fun p => p.1 == k) |>.map (·.2)

def problem_spec (m1 : Map Int Int) (m2 : Map Int Int) (result : Map Int Int) : Prop :=
  List.Pairwise (fun a b => a.1 ≤ b.1) result.entries ∧
    m2.entries.all (fun x => find? result x.1 = some x.2) ∧
    m1.entries.all (fun x =>
      match find? m2 x.1 with
      | some _ => true
      | none => find? result x.1 = some x.2
    ) ∧
    result.entries.all (fun x =>
      match find? m1 x.1 with
      | some v => match find? m2 x.1 with
        | some v' => x.2 = v'
        | none => x.2 = v
      | none => find? m2 x.1 = some x.2
    )
