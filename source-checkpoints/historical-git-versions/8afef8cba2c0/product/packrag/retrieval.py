"""Eligible exact search, FTS5 BM25 and dense dot products with deterministic RRF."""
from __future__ import annotations

import re
from dataclasses import dataclass

import numpy as np

from .config import PROFILE, RuntimeContractError
from .packs import VerifiedPack
from .normalization import normalize
from .query_unicode import contains_alias, word_terms
from .temporal import iso_date


@dataclass(frozen=True)
class Query:
    raw: str
    as_of: str
    jurisdiction: str | None = None
    current_law: bool = False

    def __post_init__(self):
        if type(self.raw) is not str or any(0xD800 <= ord(char) <= 0xDFFF for char in self.raw):
            raise RuntimeContractError("INVALID_QUERY_TEXT")
        if type(self.as_of) is not str:
            raise RuntimeContractError("INVALID_QUERY_DATE")
        try:
            iso_date(self.as_of)
        except ValueError as error:
            raise RuntimeContractError("INVALID_QUERY_DATE") from error
        if self.jurisdiction is not None and (type(self.jurisdiction) is not str or not re.fullmatch(r"[A-Z]{2}(?:-[A-Z0-9]{1,3})?", self.jurisdiction)):
            raise RuntimeContractError("INVALID_QUERY_JURISDICTION")
        if type(self.current_law) is not bool:
            raise RuntimeContractError("INVALID_QUERY_CURRENT_LAW")
        if not self.normalized:
            raise RuntimeContractError("EMPTY_QUESTION")

    @property
    def normalized(self):
        return normalize(self.raw)


@dataclass(frozen=True)
class Candidate:
    pack: VerifiedPack
    chunk: dict
    exact: bool
    sparse_rank: int | None
    dense_rank: int | None
    dense_cosine: float
    rrf: float
    relevant: bool = False
    origins: tuple[tuple[str, str, str], ...] = ()

    @property
    def key(self):
        return (0 if self.exact else 1, -self.rrf, -int(self.exact),
                -self.dense_cosine, self.pack.identity[0], self.chunk["chunk_id"])


def eligible(row: dict, query: Query) -> bool:
    if query.jurisdiction is not None and row["jurisdiction"] != query.jurisdiction:
        return False
    starts = [row[key] for key in ("effective_from", "source_from") if row[key]]
    ends = [row[key] for key in ("effective_until_excl", "source_until") if row[key]]
    start, end = max(starts, default=None), min(ends, default=None)
    if start and query.as_of < start or end and query.as_of >= end:
        return False
    return not (query.current_law and row["legal_status"] in ("repealed", "superseded"))


def exact_alias_matches(pack: VerifiedPack, query: Query, allowed: set[str]) -> dict[str, set[str]]:
    text = query.normalized
    matches: dict[str, set[str]] = {}
    for alias in pack.aliases:
        value = normalize(alias["normalized_alias"])
        if contains_alias(text, value):
            targets = {alias["target_id"]} if alias["target_type"] == "chunk" else {
                row["chunk_id"] for row in pack.chunks if row["source_id"] == alias["target_id"]
            }
            matches.setdefault(value, set()).update(targets & allowed)
    return matches


def exact_ids(pack: VerifiedPack, query: Query, allowed: set[str]) -> tuple[set[str], bool]:
    matches = exact_alias_matches(pack, query, allowed)
    # Canonical original-byte identity survives different local source IDs.
    ambiguous = any(len({pack.by_id[key]["sha256_original"] for key in keys}) > 1
                    for keys in matches.values())
    return set().union(*matches.values()) if matches else set(), ambiguous


def retrieve_pack(pack: VerifiedPack, query: Query, vector: np.ndarray) -> tuple[list[Candidate], bool]:
    rows = [row for row in pack.chunks if eligible(row, query)]
    allowed = {row["chunk_id"] for row in rows}
    exact, ambiguous = exact_ids(pack, query, allowed)
    terms = word_terms(query.normalized)
    sparse = []
    if terms:
        expression = " OR ".join('"' + word + '"' for word in terms)
        # Filter eligibility before retaining the top 24, not after a SQL LIMIT.
        hits = pack.db.execute(
            "SELECT c.chunk_id,bm25(chunks_fts) AS score FROM chunks_fts "
            "JOIN chunks c ON c.rowid=chunks_fts.rowid WHERE chunks_fts MATCH ? "
            "ORDER BY score ASC,c.chunk_id ASC", (expression,),
        ).fetchall()
        sparse = [row["chunk_id"] for row in hits if row["chunk_id"] in allowed][:PROFILE["sparse_candidate_k"]]
    dense_scores = {row["chunk_id"]: float(np.dot(pack.vectors[row["dense_row"]], vector)) for row in rows}
    dense = sorted(dense_scores, key=lambda key: (-dense_scores[key], key))[:PROFILE["dense_candidate_k"]]
    sr = {key: rank for rank, key in enumerate(sparse, 1)}
    dr = {key: rank for rank, key in enumerate(dense, 1)}
    candidates = []
    for key in set(sparse) | set(dense) | exact:
        rrf = sum(1 / (PROFILE["rrf_k"] + rank) for rank in (sr.get(key), dr.get(key)) if rank is not None)
        candidates.append(Candidate(pack, pack.by_id[key], key in exact, sr.get(key), dr.get(key),
                                    dense_scores[key], rrf, origins=(pack.identity,)))
    candidates.sort(key=lambda item: item.key)
    candidates = candidates[:PROFILE["per_pack_fused_cap"]]
    calibration = pack.manifest["calibration"]
    top = candidates[0] if candidates else None
    output = []
    for candidate in candidates:
        relevant = candidate.exact
        if candidate is top and not relevant and calibration["status"] != "UNCALIBRATED":
            relevant = bool(
                candidate.sparse_rank and candidate.dense_rank
                and candidate.dense_cosine >= calibration["min_agreed_dense_cosine"]
                or candidate.dense_rank == 1
                and candidate.dense_cosine >= calibration["min_dense_only_cosine"]
            )
        output.append(Candidate(**{**candidate.__dict__, "relevant": relevant}))
    return output, ambiguous


def retrieve(packs: tuple[VerifiedPack, ...], query: Query, vector: np.ndarray) -> tuple[list[Candidate], bool]:
    if vector.shape != (384,) or not np.isfinite(vector).all() or abs(float(np.linalg.norm(vector)) - 1) > .01:
        raise RuntimeContractError("Invalid query embedding")
    all_candidates = []
    ambiguous = False
    interpretations: dict[str, set[str]] = {}
    for pack in packs:
        allowed = {row["chunk_id"] for row in pack.chunks if eligible(row, query)}
        for alias, keys in exact_alias_matches(pack, query, allowed).items():
            interpretations.setdefault(alias, set()).update(pack.by_id[key]["sha256_original"] for key in keys)
        candidates, local_ambiguity = retrieve_pack(pack, query, vector)
        all_candidates.extend(candidates)
        ambiguous |= local_ambiguity
    ambiguous |= any(len(values) > 1 for values in interpretations.values())
    all_candidates.sort(key=lambda item: item.key)
    dedup: dict[tuple[str, str], Candidate] = {}
    for candidate in all_candidates:
        identity = candidate.chunk["sha256_original"], candidate.chunk["text_sha256"]
        if identity in dedup:
            previous = dedup[identity]
            dedup[identity] = Candidate(**{**previous.__dict__,
                                          "relevant": previous.relevant or candidate.relevant,
                                          "origins": tuple(dict.fromkeys(previous.origins + candidate.origins))})
        else:
            dedup[identity] = candidate
    return list(dedup.values())[:PROFILE["cross_pack_pool_limit"]], ambiguous
