"""Seeded public setups and independent press mechanisms for the four-die workshop."""

from functools import cache
from importlib.resources import files
from itertools import permutations, product
import json

from nexus.generator.randomness import rng_for

from .adaptive_laws import MARKS, MOUNTED_LAWS
from .adaptive_schema import FAMILY, Layout

CATALOGUE_VERSION = "six-pass-high-usage-v1"
CATALOGUE_FILE = f"{CATALOGUE_VERSION}.json"
FACES = tuple(product(range(5), repeat=3))
ROUTES = tuple(permutations(MARKS))


@cache
def catalogue():
    # Each row represents its three cyclic rotations. The selector starts on ribs.
    return tuple(map(tuple, json.loads(files(__package__).joinpath(CATALOGUE_FILE).read_text())))


def select(seed, mode):
    rng = rng_for(seed, FAMILY, "four-die-v1", mode)
    if mode == "catalogue":
        route_id, offset, sign, seal_id, *face_ids = rng.choice(catalogue())
        rotation = rng.randrange(3)
        route = tuple(MARKS[(MARKS.index(mark) + rotation) % 3] for mark in ROUTES[route_id])

        def rotate(face_id):
            marks = FACES[face_id]
            return marks[-rotation:] + marks[:-rotation]

        seal = rotate(seal_id)
        faces = tuple(rotate(i) for i in face_ids)
    else:
        route = rng.choice(ROUTES)
        offset, sign = rng.randrange(5), rng.choice((-1, 1))
        seal = tuple(rng.randint(1, 4) for _ in MARKS)
        faces = tuple(FACES[i] for i in sorted(rng.sample(range(1, len(FACES)), 4)))
    layout = Layout(
        selector=route[0], response_zero=route[1], response_one=route[2], offset=offset, sign=sign
    )
    # Die labels are independent of which diagnostic experiments preserve certainty.
    faces = tuple(rng.sample(faces, len(faces)))
    goal = rng_for(seed, FAMILY, "four-die-v1", "goal").randrange(5)
    law = rng_for(seed, FAMILY, "four-die-v1", "mechanism").choice(MOUNTED_LAWS)
    return layout, seal, goal, law, faces
