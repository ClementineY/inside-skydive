"""Verify the documented attention relation and shifted labels, without a model."""
import ast
import inspect
from pathlib import Path
from itertools import product

chapter = Path(__file__).resolve().parents[1] / 'research/06-validation/README.md'
example = chapter.read_text().split('```python\n', 1)[1].split('```', 1)[0]


def visible(q_tick, q_slot, k_tick, k_slot, inputs=19):
    if k_tick != q_tick:
        return k_tick < q_tick
    if q_slot < inputs:
        return k_slot < inputs
    return k_slot <= q_slot


# Compare syntax trees. Never execute code obtained from Markdown.
assert ast.dump(ast.parse(example)) == ast.dump(ast.parse(inspect.getsource(visible)))
for inputs, outputs in [(19, 4), (20, 6), (22, 6)]:
    width = inputs + outputs
    for step, q in product(range(3), range(width)):
        allowed = {k for k in range(3 * width)
                   if visible(step, q, *divmod(k, width), inputs)}
        prefix = step * width
        # A cached forward pass holds the complete input block followed by
        # the zero or more output positions already presented to the model.
        end = prefix + max(inputs, q + 1)
        assert allowed == set(range(end))
        if inputs <= q < width - 1:
            assert prefix + q + 1 not in allowed
    print(f'{inputs} input positions, {outputs} output positions: visibility checks passed')


def packed_visible(query, key, inputs):
    """A padding slot is None. Real positions carry (episode, tick, slot)."""
    if query is None or key is None or query[0] != key[0]:
        return False
    return visible(*query[1:], *key[1:], inputs)


# Construct the expected relation by walking each episode's prefix. Mask
# padding on both sides and discard the prefix at the next episode.
for inputs, outputs in [(19, 4), (20, 6), (22, 6)]:
    positions = [None]
    expected = [set()]
    for episode in range(2):
        prefix = set()
        for tick in range(2):
            block = len(positions)
            prefix.update(range(block, block + inputs))
            for slot in range(inputs + outputs):
                if slot >= inputs:
                    prefix.add(len(positions))
                positions.append((episode, tick, slot))
                expected.append(prefix.copy())
        positions.append(None)
        expected.append(set())
    for q, position in enumerate(positions):
        actual = {k for k, key in enumerate(positions) if packed_visible(position, key, inputs)}
        assert actual == expected[q], (inputs, q, actual ^ expected[q])
print('Packed episodes: reset boundaries and padding isolation checked')
