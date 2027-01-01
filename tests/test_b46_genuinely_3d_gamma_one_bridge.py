from __future__ import annotations

from fractions import Fraction
from functools import cache
from hashlib import sha256
from itertools import pairwise
from pathlib import Path
from typing import Annotated, Self

import pytest
import test_b46_genuinely_3d_sign_reversal_neighborhood as b53
import test_b46_hgamma_sign_reversal_bracket as b52
from pydantic import BaseModel, ConfigDict, Field, ValidationError, model_validator

type Rational = Fraction
type PositiveRational = Annotated[Fraction, Field(gt=0)]
type PositiveInteger = Annotated[int, Field(gt=0)]
type NonnegativeInteger = Annotated[int, Field(ge=0)]
type Interval = tuple[Rational, Rational]

PROOF_PATH = Path(__file__).resolve().parents[1] / "proofs" / "b46-genuinely-3d-gamma-one-bridge.md"
BRIDGE: Interval = (b53.POSITIVE_TIME, b52.NEGATIVE_SLAB[0])
BRIDGE_SLAB_COUNT = 1
STATE_EXPONENT = b53.PROMOTED_STATE_EXPONENT
BASE_ENSTROPHY_FLOOR = Fraction(3 * 10**19)
BASE_STRETCHING_QUOTIENT_FLOOR = Fraction(4 * 10**26)
ENSTROPHY_ERROR_CEILING = Fraction(1, 10**19)
STRETCHING_ERROR_CEILING = Fraction(1, 500)
TRANSFERRED_ENSTROPHY_FLOOR = BASE_ENSTROPHY_FLOOR - ENSTROPHY_ERROR_CEILING
TRANSFERRED_STRETCHING_FLOOR = Fraction(49_999_999_999, 500)
EXPECTED_MARGIN_DIGESTS = (
    "8ef2c98182c34a80097bd9bb25da8688fd96f42276c08a9bbbfeff7297595899",
    "c5bcb9b011514c3f5b63d084853ccede72b6d9e2dd3c0ef2ed334cf4ec7c77e7",
    "d51d8fc965a62cd2a990a0d48e6cf6ecdc436be18b9e349731c0713573d954ac",
    "2b072140955332f9ae2df8679c8af8fe1c5f26fcbb8ba642d51f3f2702ddeb8a",
)


class BridgeSlabCertificate(BaseModel):
    model_config = ConfigDict(extra="forbid", frozen=True)

    index: NonnegativeInteger
    slab_count: PositiveInteger
    domain: Interval
    enclosure: b52.DiagnosticEnclosure
    primitive: b53.PrimitiveErrors
    base_enstrophy_lower: PositiveRational
    base_stretching_quotient_lower: PositiveRational
    transferred_enstrophy_lower: PositiveRational
    transferred_stretching_lower: PositiveRational

    @model_validator(mode="after")
    def exact_source_ledger(self) -> Self:
        if self.slab_count != BRIDGE_SLAB_COUNT or self.index >= self.slab_count:
            raise ValueError("bridge slab index and count must retain the promoted partition")
        expected_domain = _bridge_domains(self.slab_count)[self.index]
        if self.domain != expected_domain:
            raise ValueError("bridge slab domain must be recomputed from the promoted partition")
        expected_enclosure = b52._enclose_slab(expected_domain)
        expected_primitive = b53._primitive_errors(STATE_EXPONENT)
        if self.enclosure != expected_enclosure or self.primitive != expected_primitive:
            raise ValueError("bridge slab must retain the recomputed B52 and B53 source packets")
        expected_base_enstrophy = expected_enclosure.enstrophy_lower
        expected_base_stretching_quotient = expected_enclosure.stretching_lower
        expected_transferred_enstrophy = expected_base_enstrophy - expected_primitive.enstrophy
        expected_transferred_stretching = (
            expected_domain[0] ** 2 * expected_base_stretching_quotient
            - expected_primitive.stretching
        )
        if (
            self.base_enstrophy_lower != expected_base_enstrophy
            or self.base_stretching_quotient_lower != expected_base_stretching_quotient
            or self.transferred_enstrophy_lower != expected_transferred_enstrophy
            or self.transferred_stretching_lower != expected_transferred_stretching
        ):
            raise ValueError("bridge slab bounds must be recomputed from the exact source ledger")
        if self.base_enstrophy_lower <= BASE_ENSTROPHY_FLOOR:
            raise ValueError("base enstrophy lower bound lost its promoted rational floor")
        if self.base_stretching_quotient_lower <= BASE_STRETCHING_QUOTIENT_FLOOR:
            raise ValueError("base stretching quotient lost its promoted rational floor")
        if self.primitive.enstrophy >= ENSTROPHY_ERROR_CEILING:
            raise ValueError("transferred enstrophy error exceeds its promoted rational ceiling")
        if self.primitive.stretching >= STRETCHING_ERROR_CEILING:
            raise ValueError("transferred stretching error exceeds its promoted rational ceiling")
        if self.transferred_enstrophy_lower <= TRANSFERRED_ENSTROPHY_FLOOR:
            raise ValueError("transferred enstrophy lower bound is not strictly positive")
        if self.transferred_stretching_lower <= TRANSFERRED_STRETCHING_FLOOR:
            raise ValueError("transferred stretching lower bound is not strictly positive")
        return self


class GammaOneBridgeCertificate(BaseModel):
    model_config = ConfigDict(extra="forbid", frozen=True)

    bridge: Interval
    slab_count: PositiveInteger
    slabs: tuple[BridgeSlabCertificate, ...]
    endpoint_transfer: b53.TransferMargins
    minimum_transferred_enstrophy: PositiveRational
    minimum_transferred_stretching: PositiveRational
    positive_hgamma_margin: PositiveRational
    negative_hgamma_margin: PositiveRational

    @model_validator(mode="after")
    def exact_source_ledger(self) -> Self:
        if self.bridge != BRIDGE or self.slab_count != BRIDGE_SLAB_COUNT:
            raise ValueError("Gamma-one bridge must retain the promoted interval and slab count")
        expected_slabs = tuple(
            _bridge_slab(index, self.slab_count) for index in range(self.slab_count)
        )
        if self.slabs != expected_slabs:
            raise ValueError("Gamma-one bridge slabs must be reconstructed exactly")
        if (
            self.slabs[0].domain[0] != self.bridge[0]
            or self.slabs[-1].domain[1] != self.bridge[1]
            or any(left.domain[1] != right.domain[0] for left, right in pairwise(self.slabs))
        ):
            raise ValueError("Gamma-one bridge slabs must form a gap-free exact cover")
        expected_endpoint_transfer = b53._transfer_margins(STATE_EXPONENT)
        if self.endpoint_transfer != expected_endpoint_transfer:
            raise ValueError("endpoint orientations must be recomputed from the B53 certificate")
        expected_minimum_enstrophy = min(
            slab.transferred_enstrophy_lower for slab in expected_slabs
        )
        expected_minimum_stretching = min(
            slab.transferred_stretching_lower for slab in expected_slabs
        )
        expected_positive_hgamma = expected_endpoint_transfer.positive_margins[4]
        expected_negative_hgamma = expected_endpoint_transfer.negative_margins[4]
        if (
            self.minimum_transferred_enstrophy != expected_minimum_enstrophy
            or self.minimum_transferred_stretching != expected_minimum_stretching
            or self.positive_hgamma_margin != expected_positive_hgamma
            or self.negative_hgamma_margin != expected_negative_hgamma
        ):
            raise ValueError("bridge minima and endpoint margins must be recomputed exactly")
        if expected_endpoint_transfer.failed_constraints:
            raise ValueError("B53 endpoint transfer must retain every promoted strict sign")
        if (
            self.minimum_transferred_enstrophy <= TRANSFERRED_ENSTROPHY_FLOOR
            or self.minimum_transferred_stretching <= TRANSFERRED_STRETCHING_FLOOR
            or min(self.positive_hgamma_margin, self.negative_hgamma_margin) <= 0
        ):
            raise ValueError("Gamma-one bridge must retain denominator and endpoint orientations")
        return self


def _bridge_domains(slab_count: int) -> tuple[Interval, ...]:
    if slab_count <= 0:
        raise ValueError("bridge slab count must be positive")
    step = (BRIDGE[1] - BRIDGE[0]) / slab_count
    return tuple(
        (BRIDGE[0] + index * step, BRIDGE[0] + (index + 1) * step) for index in range(slab_count)
    )


def _fraction_digest(value: Rational) -> str:
    return sha256(str(value).encode()).hexdigest()


@cache
def _bridge_slab(index: int, slab_count: int) -> BridgeSlabCertificate:
    domain = _bridge_domains(slab_count)[index]
    enclosure = b52._enclose_slab(domain)
    primitive = b53._primitive_errors(STATE_EXPONENT)
    base_enstrophy = enclosure.enstrophy_lower
    base_stretching_quotient = enclosure.stretching_lower
    return BridgeSlabCertificate(
        index=index,
        slab_count=slab_count,
        domain=domain,
        enclosure=enclosure,
        primitive=primitive,
        base_enstrophy_lower=base_enstrophy,
        base_stretching_quotient_lower=base_stretching_quotient,
        transferred_enstrophy_lower=base_enstrophy - primitive.enstrophy,
        transferred_stretching_lower=(
            domain[0] ** 2 * base_stretching_quotient - primitive.stretching
        ),
    )


@cache
def _bridge_certificate() -> GammaOneBridgeCertificate:
    slabs = tuple(_bridge_slab(index, BRIDGE_SLAB_COUNT) for index in range(BRIDGE_SLAB_COUNT))
    endpoint_transfer = b53._transfer_margins(STATE_EXPONENT)
    return GammaOneBridgeCertificate(
        bridge=BRIDGE,
        slab_count=BRIDGE_SLAB_COUNT,
        slabs=slabs,
        endpoint_transfer=endpoint_transfer,
        minimum_transferred_enstrophy=min(slab.transferred_enstrophy_lower for slab in slabs),
        minimum_transferred_stretching=min(slab.transferred_stretching_lower for slab in slabs),
        positive_hgamma_margin=endpoint_transfer.positive_margins[4],
        negative_hgamma_margin=endpoint_transfer.negative_margins[4],
    )


def test_single_exact_bridge_slab_has_large_transferred_denominator_margins() -> None:
    certificate = _bridge_certificate()
    slab = certificate.slabs[0]
    assert slab.base_enstrophy_lower > BASE_ENSTROPHY_FLOOR
    assert slab.base_stretching_quotient_lower > BASE_STRETCHING_QUOTIENT_FLOOR
    assert slab.primitive.enstrophy < ENSTROPHY_ERROR_CEILING
    assert slab.primitive.stretching < STRETCHING_ERROR_CEILING
    assert certificate.minimum_transferred_enstrophy > (TRANSFERRED_ENSTROPHY_FLOOR)
    assert certificate.minimum_transferred_stretching > TRANSFERRED_STRETCHING_FLOOR
    assert (
        tuple(
            _fraction_digest(value)
            for value in (
                slab.base_enstrophy_lower,
                slab.base_stretching_quotient_lower,
                slab.transferred_enstrophy_lower,
                slab.transferred_stretching_lower,
            )
        )
        == EXPECTED_MARGIN_DIGESTS
    )


def test_slab_rejects_synchronized_stored_margin_forgery() -> None:
    slab = _bridge_certificate().slabs[0]
    forged = slab.model_dump()
    forged["base_enstrophy_lower"] = slab.base_enstrophy_lower + 1
    forged["transferred_enstrophy_lower"] = slab.transferred_enstrophy_lower + 1
    with pytest.raises(ValidationError, match="recomputed"):
        BridgeSlabCertificate.model_validate(forged)


def test_left_endpoint_square_and_promoted_state_exponent_are_mandatory() -> None:
    slab = _bridge_certificate().slabs[0]
    wrong_square = slab.model_dump()
    wrong_square["transferred_stretching_lower"] = (
        slab.domain[1] ** 2 * slab.base_stretching_quotient_lower - slab.primitive.stretching
    )
    with pytest.raises(ValidationError, match="recomputed"):
        BridgeSlabCertificate.model_validate(wrong_square)

    stale_primitive = b53._primitive_errors(STATE_EXPONENT - 1)
    wrong_exponent = slab.model_dump()
    wrong_exponent["primitive"] = stale_primitive
    wrong_exponent["transferred_enstrophy_lower"] = (
        slab.base_enstrophy_lower - stale_primitive.enstrophy
    )
    wrong_exponent["transferred_stretching_lower"] = (
        slab.domain[0] ** 2 * slab.base_stretching_quotient_lower - stale_primitive.stretching
    )
    with pytest.raises(ValidationError, match="source packets"):
        BridgeSlabCertificate.model_validate(wrong_exponent)


def test_bridge_is_an_exact_gap_free_cover_with_opposite_endpoint_orientations() -> None:
    certificate = _bridge_certificate()
    assert certificate.bridge == BRIDGE
    assert certificate.slab_count == len(certificate.slabs) == 1
    assert certificate.slabs[0].domain == BRIDGE
    assert certificate.positive_hgamma_margin > 0
    assert certificate.negative_hgamma_margin > 0
    assert certificate.endpoint_transfer.failed_constraints == ()
    assert certificate.minimum_transferred_enstrophy > 0
    assert certificate.minimum_transferred_stretching > 0


def test_bridge_rejects_partition_minimum_and_endpoint_forgery() -> None:
    certificate = _bridge_certificate()

    wrong_count = certificate.model_dump()
    wrong_count["slab_count"] = 2
    with pytest.raises(ValidationError, match="interval and slab count"):
        GammaOneBridgeCertificate.model_validate(wrong_count)

    wrong_minimum = certificate.model_dump()
    wrong_minimum["minimum_transferred_enstrophy"] = certificate.minimum_transferred_enstrophy + 1
    with pytest.raises(ValidationError, match="recomputed"):
        GammaOneBridgeCertificate.model_validate(wrong_minimum)

    forged_endpoint = certificate.endpoint_transfer.model_copy(
        update={
            "positive_margins": (Fraction(1),) * 6,
            "negative_margins": (Fraction(1),) * 6,
        }
    )
    wrong_endpoint = certificate.model_dump()
    wrong_endpoint["endpoint_transfer"] = forged_endpoint
    wrong_endpoint["positive_hgamma_margin"] = Fraction(1)
    wrong_endpoint["negative_hgamma_margin"] = Fraction(1)
    with pytest.raises(ValidationError, match="recomputed"):
        GammaOneBridgeCertificate.model_validate(wrong_endpoint)


def test_proof_states_the_exact_crossing_and_truth_boundaries() -> None:
    proof = PROOF_PATH.read_text()
    required = (
        "a^2 tau_46^- - dT",
        "49999999999/500",
        "Gamma-1=H_gamma/(X^2T)",
        "for every datum there exists a time",
        "real mean-zero divergence-free datum in the relative `H^2` ball",
        "genuinely three-dimensional open ball",
        "no common crossing time",
        "does not prove P1",
        "does not prove blowup",
        "does not solve the Clay problem",
    )
    for phrase in required:
        assert phrase in proof
