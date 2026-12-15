"""Check the citation graph offline. Link reachability and scientific review are separate."""
from pathlib import Path
import os
import re

RESEARCH = Path(__file__).resolve().parents[1] / 'research'


def check(directory):
    guide = (directory / 'sources-and-evidence.md').read_text()
    sections = re.split(r'<a id="(p\d+-\d+)"></a>', guide)
    ids = sections[1::2]
    if not ids or len(ids) != len(set(ids)):
        raise ValueError('Missing or duplicate source IDs')
    cited = {key: set() for key in ids}
    pages = list(directory.glob('[0-9]*/*.md'))
    pages.extend((directory.parent / 'experiments').glob('*.md'))
    for chapter in pages:
        for key in re.findall(r'sources-and-evidence\.md#(p\d+-\d+)\)', chapter.read_text()):
            if key not in cited:
                raise ValueError(f'{chapter.name}: unknown citation {key}')
            cited[key].add(Path(os.path.relpath(chapter, directory)).as_posix())
    urls = set()
    for key, section in zip(ids, sections[2::2]):
        links = re.findall(r'\]\((https?://[^)]+)\)', section)
        if len(links) != 1 or links[0] in urls:
            raise ValueError(f'{key}: expected one distinct primary URL')
        urls.add(links[0])
        backlinks = set(re.findall(r'\]\(((?:[0-9]|\.\./experiments/)[^)]*\.md)\)', section))
        if not cited[key] or cited[key] != backlinks:
            raise ValueError(f'{key}: cited by {sorted(cited[key])}, linked back to {sorted(backlinks)}')
    return len(ids), sum(map(len, cited.values()))


if __name__ == '__main__':
    count, uses = check(RESEARCH)
    print(f'{count} sources, {uses} source/chapter pairs checked in both directions')
