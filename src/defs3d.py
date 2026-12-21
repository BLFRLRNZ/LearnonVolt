"""Le scene 3D dell'app: elenco dei solidi, punti dei pezzi, colori del mondo."""
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import scenes as S
import rec3d
import build as B


def defs():
    out = {}
    for name, fn, world, spots, walls in (
            ('banco', S.banco, 'mat', 'banco', None),
            ('casa', lambda s: S.casa(s, 'lab'), 'blue', 'casa', True),
            ('dev', lambda s: S.casa(s, 'dev'), 'blue', 'dev', True),
            ('scheda', S.scheda, 'cad', 'scheda', None)):
        d = rec3d.export(fn)
        w = B.WORLD[world]
        d['ink'] = {'mat': '#B9E86B', 'blue': '#CFE3FF', 'cad': '#CDB2FF'}[world]
        d['edge'] = w['edge']
        d['center'] = [round((a + b) / 2, 2) for a, b in zip(d['lo'], d['hi'])]
        d['anchors'] = {k: [v[1], v[0], v[2]] for k, v in S.SPOTS[spots].items()}
        if walls:
            d['walls'] = [dict(tag='~wx', axis=1, at=0), dict(tag='~wy', axis=0, at=0)]
        out[name] = d
    return out
