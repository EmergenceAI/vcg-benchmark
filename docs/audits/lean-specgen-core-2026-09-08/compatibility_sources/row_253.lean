import Mathlib

def generatedSpec (c : Char) : Char :=
  if 'A' ≤ c && c ≤ 'Z' then
    Char.ofNat (Char.toNat c + 32)
  else
    c

def normalize_str (s : String) : List Char :=
  s.data.map toLower

True

let chars := normalize_str s
  (result ↔ List.all ['a', 'e', 'i', 'o', 'u'] (fun v => chars.contains v))

def problem_spec (s : String) (result : Bool) : Prop :=
  generatedSpec (fun (_ : String) => result) s
