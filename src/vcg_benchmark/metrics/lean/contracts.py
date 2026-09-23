"""Conservative, source-preserving contract extraction shared by evaluators.

This scanner recognizes a deliberately restricted declaration envelope. Lean
remains responsible for parsing, elaborating and checking every selected wrapper.
Unknown envelopes are unavailable, never evidence against a candidate.
"""
from dataclasses import dataclass, asdict
import hashlib
import re
import textwrap
from pathlib import Path

LEAN_HELPER = Path(__file__).with_name("contract_helper.lean").read_text(encoding="utf-8")

from ...lean import strip_markdown_fence


class ContractError(ValueError):
    pass


def masked(source: str) -> str:
    """Mask nested comments and strings without changing offsets or newlines."""
    out = list(source)
    i = 0
    depth = 0
    quoted = False
    while i < len(source):
        n = 1
        if depth:
            if source.startswith('/-', i):
                depth += 1
                n = 2
            elif source.startswith('-/', i):
                depth -= 1
                n = 2
        elif quoted:
            if source[i] == '\\':
                n = min(2, len(source) - i)
            elif source[i] == '"':
                quoted = False
        elif source.startswith('/-', i):
            depth = 1
            n = 2
        elif source.startswith('--', i):
            end = source.find('\n', i)
            n = (len(source) if end < 0 else end) - i
        elif source[i] == '"':
            quoted = True
        else:
            i += 1
            continue
        for j in range(i, i + n):
            if out[j] != '\n':
                out[j] = ' '
        i += n
    if depth or quoted:
        raise ContractError('unterminated_comment_or_string')
    return ''.join(out)


@dataclass(frozen=True)
class Declaration:
    name: str
    binders: tuple[tuple[str, str], ...]
    body: str


@dataclass(frozen=True)
class Contract:
    original: str
    declarations: str
    strategy: str
    entrypoint: str
    precondition: str | None
    postcondition: str
    dependent: bool = False
    definitions: tuple[str, ...] = ()
    validation_source: str = ""

    def evidence(self):
        return {**asdict(self), 'original_sha256': hashlib.sha256(self.original.encode()).hexdigest(),
                'transformations': ['strip_outer_markdown_fence', 'add_typed_wrapper'] + (['specialize_input_forall_checked_by_Iff.rfl'] if self.validation_source else []),
                'quantifier_transformations': []}

    def pre_source(self, binders: str) -> str:
        if self.precondition is None:
            raise ContractError('precondition_not_identifiable')
        return f'{self.declarations}\n{self.validation_source}\ndef candidatePre {binders} : Prop :=\n' + textwrap.indent(self.precondition, '  ') + '\n'

    def post_source(self, binders: str, return_type: str) -> str:
        proof = f' (h_pre : {self.precondition})' if self.dependent else ''
        return (f'{self.declarations}\n{self.validation_source}\ndef candidate {binders} (result : {return_type}){proof} : Prop :=\n'
                + textwrap.indent(self.postcondition, '  ') + '\n')


def _declarations(source: str, clean: str) -> list[Declaration]:
    starts = list(re.finditer(r'(?m)^(?:@\[[^\n]*\]\s*)*(?:(?:noncomputable|private|protected)\s+)?def\s+([\w\'.]+)', clean))
    result = []
    for pos, match in enumerate(starts):
        end = starts[pos + 1].start() if pos + 1 < len(starts) else len(clean)
        cursor = match.end()
        binders = []
        while cursor < end:
            while cursor < end and clean[cursor].isspace():
                cursor += 1
            if clean[cursor:cursor + 1] != '(':
                break
            start = cursor + 1
            depth = 1
            cursor += 1
            while cursor < end and depth:
                depth += (clean[cursor] == '(') - (clean[cursor] == ')')
                cursor += 1
            if depth:
                raise ContractError('unbalanced_binder')
            content = source[start:cursor - 1]
            names, sep, kind = content.partition(':')
            if not sep or not re.fullmatch(r"[\w' ]+", names.strip()):
                raise ContractError('unsupported_binder')
            binders.extend((name, kind.strip()) for name in names.split())
        assignment = clean.find(':=', cursor, end)
        if assignment < 0 or clean[cursor:assignment].strip() != ': Prop':
            continue  # Helpers are retained verbatim, but cannot be entrypoints.
        result.append(Declaration(match.group(1), tuple(binders), source[assignment + 2:end].strip()))
    return result


def _leading_guard(body: str) -> str | None:
    clean = masked(body)
    depth = 0
    for i, char in enumerate(clean):
        if char in "([{": depth += 1
        elif char in ")]}": depth -= 1
        elif depth == 0 and (char == "\u2192" or clean[i:i+2] == "->"):
            guard = body[:i].strip()
            # Exclude binders/let expressions: these need AST-level extraction.
            if re.search(r"\b(?:fun|let|forall)\b|[\u2200\u2203]", masked(guard).strip('() ')):
                return None
            return guard
    return None


def _input_forall(body: str, types: list[str]):
    match = re.match(r"(?:\u2200|forall)\s+", body)
    if not match:
        return None
    clean = masked(body)
    depth = 0
    comma = None
    for i in range(match.end(), len(clean)):
        if clean[i] == '(': depth += 1
        elif clean[i] == ')': depth -= 1
        elif clean[i] == ',' and depth == 0:
            comma = i
            break
    if comma is None:
        return None
    header = body[match.end():comma].strip()
    if header.startswith('(') and header.endswith(')'):
        header = header[1:-1]
    names, sep, kind = header.partition(':')
    names = names.split()
    if not sep or len(names) != len(types) or not all(re.fullmatch(r"[A-Za-z_][A-Za-z0-9_']*", n) for n in names):
        return None
    normalized = lambda t: re.sub(r"\s+", "", t)
    if any(normalized(t) != normalized(kind) for t in types):
        return None
    return tuple((n, kind.strip()) for n in names), body[comma+1:].strip()


def extract_contract(prediction: str, names: list[str], types: list[str], return_type: str) -> Contract:
    source = strip_markdown_fence(prediction).replace('\r\n', '\n').strip()
    clean = masked(source)
    if re.search(r'\b(?:sorry|admit|axiom|unsafe)\b|(?m:^\s*#)', clean):
        raise ContractError('unsupported_candidate_commands_or_admissions')
    if re.search(r'(?m)^\s*(?:namespace|section|end|open|variable|set_option)\b', clean):
        raise ContractError('unsupported_declaration_scope')
    declarations = _declarations(source, clean)
    definitions = tuple(re.findall(r'\bdef\s+([\w\'.]+)', clean))
    if any(n in {'candidate', 'candidatePre'} for n in definitions):
        raise ContractError('reserved_wrapper_name_collision')
    arguments = ' '.join(names)
    if not definitions:
        pre, sep, post = source.partition('\n\n')
        return Contract(prediction, '', 'body_pair' if sep else 'post_body', '',
                        pre.strip() if sep else None, post.strip() if sep else source)
    posts = [d for d in declarations if d.name.endswith('_postcond')]
    if len(posts) == 1:
        post = posts[0]
        pre_name = post.name[:-9] + '_precond'
        pres = [d for d in declarations if d.name == pre_name]
        if len(pres) != 1:
            raise ContractError('missing_paired_precondition')
        if len(post.binders) not in (len(names) + 1, len(names) + 2):
            raise ContractError('unsupported_postcondition_signature')
        pre = f'{pre_name} {arguments}'.strip()
        dependent = len(post.binders) == len(names) + 2
        application = f'{post.name} {arguments} result'.strip()
        if dependent:
            application = f'{application} h_pre'
        return Contract(prediction, source, 'named_pre_post', post.name, pre, application, dependent, definitions)
    if posts:
        raise ContractError('ambiguous_entrypoint')
    preferred = [d for d in declarations if d.name in {'generated_spec', 'problem_spec', 'spec', 'specification'} or d.name.endswith('_spec')]
    candidates = preferred or [d for d in declarations if len(d.binders) == len(names) + 1]
    if len(candidates) != 1:
        raise ContractError('ambiguous_entrypoint')
    entry = candidates[0]
    if len(entry.binders) == 1:
        peeled = _input_forall(entry.body, types)
        impl_name, impl_type = entry.binders[0]
        expected_impl = re.sub(r"\s+", "", "->".join([*types, return_type])).replace("\u2192", "->")
        if peeled and re.sub(r"\s+", "", impl_type).replace("\u2192", "->") == expected_impl:
            input_binders, body = peeled
            binder_source = ' '.join(f'({n} : {t})' for n,t in input_binders)
            impl = '(fun ' + ' '.join(f'(_ : {t})' for t in types) + ' => result)'
            post = f'(fun ({impl_name} : {impl_type}) {binder_source} => (\n' + textwrap.indent(body, '  ') + f'\n)) {impl} {arguments}'
            guard = _leading_guard(body)
            pre = None
            if guard and not re.search(r"\b" + re.escape(impl_name) + r"\b", masked(guard)):
                pre = f'(fun {binder_source} => ({guard})) {arguments}'
            check = f'example ({impl_name} : {impl_type}) : {entry.name} {impl_name} \u2194 (\u2200 {binder_source},\n' + textwrap.indent(body, '  ') + '\n) := Iff.rfl\n'
            return Contract(prediction, source, 'specialized_input_forall', entry.name, pre, post, pre is not None, definitions, check)
    if len(entry.binders) != len(names) + 1:
        raise ContractError('unsupported_entrypoint_signature')
    implementation_type = re.sub(r'\s+', '', '→'.join([*types, return_type]))
    actual_type = re.sub(r'\s+', '', entry.binders[0][1]).replace('->', '→')
    if actual_type == implementation_type:
        impl_name = entry.binders[0][0]
        impl = '(fun ' + ' '.join(f'(_ : {t})' for t in types) + ' => result)'
        guard = _leading_guard(entry.body)
        pre = None
        if guard and not re.search(r"\b" + re.escape(impl_name) + r"\b", masked(guard)):
            locals_ = ' '.join(f'({n} : {t})' for n, t in entry.binders[1:])
            pre = f'(fun {locals_} => ({guard})) {arguments}'
        return Contract(prediction, source, 'implementation_predicate', entry.name, pre,
                        f'{entry.name} {impl} {arguments}', pre is not None, definitions)
    expected = [*types, return_type]
    if [re.sub(r'\s+', '', t) for _, t in entry.binders] != [re.sub(r'\s+', '', t) for t in expected]:
        raise ContractError('unsupported_entrypoint_signature')
    return Contract(prediction, source, 'input_output_predicate', entry.name, None,
                    f'{entry.name} {arguments} result', False, definitions)
