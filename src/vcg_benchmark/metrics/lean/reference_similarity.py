"""Deterministic textual and structural comparison against a reference spec."""

from collections import Counter
import re

from ...lean import extract_declarations, normalize_text, strip_markdown_fence

_TOKEN = re.compile(
    r"[A-Za-z_][A-Za-z0-9_'.]*|∀|∃|→|↔|∧|∨|¬|:=|=>|<=|>=|==|!=|"
    r"[(){}\[\],:=<>+\-*/%∈∉⊆⊂]"
)
_LOGICAL_SYMBOLS = {
    "∀", "∃", "→", "↔", "∧", "∨", "¬", "=", "<", ">", "<=", ">=",
    "==", "!=", "∈", "∉", "⊆", "⊂", "+", "-", "*", "/", "%",
}
_KEYWORDS = {
    "def", "theorem", "lemma", "example", "let", "fun", "match", "with",
    "if", "then", "else", "where", "by", "true", "false", "True", "False",
    "Prop", "Type",
}


def _f1(reference: Counter[str], prediction: Counter[str]) -> float:
    """Return multiset token F1, treating two empty sets as an exact match."""
    if not reference and not prediction:
        return 1.0
    overlap = sum((reference & prediction).values())
    precision = overlap / sum(prediction.values()) if prediction else 0.0
    recall = overlap / sum(reference.values()) if reference else 0.0
    return 2 * precision * recall / (precision + recall) if precision + recall else 0.0


def _canonical_text(source: str) -> str:
    """Normalize source while ignoring the first declaration's chosen name."""
    text = normalize_text(source)
    return re.sub(
        r"\b(def|theorem|lemma|abbrev)\s+[A-Za-z_][A-Za-z0-9_'.]*",
        r"\1 __declaration__",
        text,
        count=1,
    )


def normalized_exact_match(reference: str, prediction: str) -> bool:
    return _canonical_text(reference) == _canonical_text(prediction)


def _signature_tokens(source: str) -> Counter[str]:
    declarations = extract_declarations(strip_markdown_fence(source))
    if not declarations:
        return Counter()
    signature = declarations[0].signature
    signature = signature.split(":=", 1)[0].rstrip()
    signature = re.sub(
        r"^\s*(?:def|theorem|lemma|abbrev|structure|inductive|class|instance|axiom|opaque)\s+"
        r"[A-Za-z_][A-Za-z0-9_'.]*",
        "__declaration__",
        signature,
        count=1,
    )
    # Names are intentionally discarded; binder punctuation, types, arrows,
    # and explicit/implicit binder shapes remain.
    def erase_binder_names(match: re.Match[str]) -> str:
        opening, contents, closing = match.groups()
        names, separator, kind = contents.partition(":")
        if not separator:
            return match.group(0)
        erased = " ".join(
            "__binder__" for name in names.split() if re.fullmatch(r"[A-Za-z_][A-Za-z0-9_']*", name)
        )
        return f"{opening}{erased} : {kind}{closing}"

    signature = re.sub(r"([({\[])([^(){}\[\]]+)([)}\]])", erase_binder_names, signature)
    return Counter(token for token in _TOKEN.findall(signature) if token != "__declaration__")


def signature_f1(reference: str, prediction: str) -> float:
    return round(_f1(_signature_tokens(reference), _signature_tokens(prediction)), 6)


def _logical_atoms(source: str) -> Counter[str]:
    text = _canonical_text(source)
    binders: set[str] = set()
    for names in re.findall(r"[\(\{\[]\s*([^:(){}\[\]]+)\s*:", text):
        binders.update(re.findall(r"[A-Za-z_][A-Za-z0-9_']*", names))
    for binder in sorted(binders, key=len, reverse=True):
        text = re.sub(rf"\b{re.escape(binder)}\b", "__binder__", text)
    atoms: list[str] = []
    for token in _TOKEN.findall(text):
        if token in _LOGICAL_SYMBOLS:
            atoms.append(token)
        elif (
            re.match(r"[A-Za-z_]", token)
            and token not in _KEYWORDS
            and token not in binders
            and token != "__binder__"
            and token != "__declaration__"
        ):
            atoms.append(token)
    return Counter(atoms)


def logical_atom_f1(reference: str, prediction: str) -> float:
    return round(_f1(_logical_atoms(reference), _logical_atoms(prediction)), 6)
