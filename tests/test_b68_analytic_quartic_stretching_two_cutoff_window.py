from __future__ import annotations

import hashlib
import sys
from fractions import Fraction
from functools import cache
from itertools import pairwise
from pathlib import Path
from typing import Annotated, Literal, Self, cast

import b57_two_scale_p4_diagnostics_generator as diagnostics
import pytest
import test_b59_adaptive_two_cutoff_window as b59
import test_b65_vertex_h_gamma_two_cutoff_window as b65
import test_b67_cubic_stretching_two_cutoff_window as b67
from pydantic import BaseModel, ConfigDict, Field, ValidationError, model_validator

type Rational = Fraction
type PositiveRational = Annotated[Fraction, Field(gt=0)]
type PositiveInteger = Annotated[int, Field(gt=0)]
type Digest = Annotated[str, Field(pattern=r"^[0-9a-f]{64}$")]
type ScopeStatement = Annotated[str, Field(min_length=1)]
type Interval = tuple[Rational, Rational]
type PrimitiveIntervals = diagnostics.PrimitiveIntervals
type ErrorQuintet = diagnostics.ErrorQuintet
type ChartName = Literal["high", "low"]
type VertexBits = tuple[Literal[0, 1], Literal[0, 1], Literal[0, 1], Literal[0, 1], Literal[0, 1]]

sys.set_int_max_str_digits(0)
REPOSITORY_ROOT = Path(__file__).resolve().parents[1]
SOURCE_B67_PROOF_PATH = REPOSITORY_ROOT / "proofs/b67-cubic-stretching-two-cutoff-window.md"
SOURCE_B67_TEST_PATH = REPOSITORY_ROOT / "tests/test_b67_cubic_stretching_two_cutoff_window.py"
PROOF_PATH = REPOSITORY_ROOT / "proofs/b68-analytic-quartic-stretching-two-cutoff-window.md"
SOURCE_B67_PROOF_DIGEST: Digest = "8c8b48831c5f637bb61d0cc9b54716d32c1ad6bf14c193bc2657b0714f1ba862"
SOURCE_B67_TEST_DIGEST: Digest = "1ded1d4883bee82423070f863da9bdae186c40701b3c0b76b8e15add56dfdae4"
CHART_NAMES: tuple[ChartName, ChartName] = ("high", "low")
PICOSECOND = Fraction(1, 1_000_000_000_000)
EXTENSION_SLABS: tuple[Interval, ...] = tuple(
    (Fraction(left, denominator), Fraction(right, denominator))
    for denominator, rows in (
        (
            10**12,
            (
                (3_637_404, 3_637_465),
                (3_637_465, 3_637_478),
                (3_637_478, 3_637_480),
                (3_637_480, 3_637_481),
            ),
        ),
        (
            10**18,
            (
                (3_637_481_000_000, 3_637_481_209_581),
                (3_637_481_209_581, 3_637_481_251_482),
                (3_637_481_251_482, 3_637_481_259_860),
                (3_637_481_259_860, 3_637_481_261_535),
                (3_637_481_261_535, 3_637_481_261_870),
                (3_637_481_261_870, 3_637_481_261_937),
                (3_637_481_261_937, 3_637_481_261_950),
                (3_637_481_261_950, 3_637_481_261_953),
            ),
        ),
        (
            10**21,
            (
                (3_637_481_261_953_000, 3_637_481_262_282_696),
                (3_637_481_262_282_696, 3_637_481_262_348_613),
                (3_637_481_262_348_613, 3_637_481_262_361_792),
                (3_637_481_262_361_792, 3_637_481_262_364_426),
                (3_637_481_262_364_426, 3_637_481_262_364_953),
                (3_637_481_262_364_953, 3_637_481_262_365_058),
                (3_637_481_262_365_058, 3_637_481_262_365_079),
                (3_637_481_262_365_079, 3_637_481_262_365_084),
                (3_637_481_262_365_084, 3_637_481_262_365_085),
            ),
        ),
    )
    for left, right in rows
)
EXTENSION_WINDOW: Interval = (EXTENSION_SLABS[0][0], EXTENSION_SLABS[-1][1])
COMMON_WINDOW: Interval = (2_000 * PICOSECOND, EXTENSION_WINDOW[1])
ENDPOINT_DOMAIN: Interval = (EXTENSION_WINDOW[1], EXTENSION_WINDOW[1])
REJECTED_DOMAIN: Interval = (EXTENSION_WINDOW[1], EXTENSION_WINDOW[1] + Fraction(1, 10**21))
REJECTED_RIGHT_POINT: Interval = (REJECTED_DOMAIN[1], REJECTED_DOMAIN[1])
Q4_PLAIN_DIGEST: Digest = "277c41e743289eaeb4a9608a7c71b4158fe41c57beb2ad32457d8c2c8c32687d"
Q4_TRI_DIGEST: Digest = "c2b47af81002d9d17d9216bbdae3bafec3bf0e4b599fae5a1e35ca3dadb1ac44"
K4_BAR_DIGEST: Digest = "20001f3c9002bd48f411b7aaad8c980fac3fc89d6d5811548036f890f68fc9e6"
THRESHOLD_DIGEST: Digest = "6f8cfbce58fe562639babee83512702e3d17757a1c3cdfc0144e50c07f0f4b61"
EXPECTED_MINIMUM_DIGESTS: tuple[tuple[Digest, Digest], ...] = (
    (
        "fdf994f9158ce634b7abeaf32cd8b5be0baf292b7b14243f04f3aa72fdb7e531",
        "fe36bd689e993edabb3bef7654c525e4d67af5330d1793b73e936fab1793abc9",
    ),
    (
        "7897a1ac60eff58a492020bc8d7eaedde64fb66a89744d9d6781c55e0e5219d3",
        "a8a05b8ce51bd8681d6fa3d0f70e4d4c390ae0f9a393e85648a51bddd45b3591",
    ),
    (
        "dd7338696defb15f80854dafcf83f520e2142e7cc53e7176407e38075f25f9fa",
        "6de2ef9f991eadb454cca637eaa1d455ee42eea7ced2cd9da9535101e04b3979",
    ),
    (
        "9eefe28bb36050ee1e7c9c154c2c38543bf3257102390a82a0c7f6d3580bbb0c",
        "7357c9e9c5ccca25ffacdc277046faf0e9b70fcb07418d2fa338d147ff35b20e",
    ),
    (
        "c0a837454a4f7b0d8e57b9ea59c8f2156d5eca8085dced8ab88e5504cd012584",
        "af7dfc6945a4c2980103bbba598dab51888b5ff85182fdc32940cc1b4c33b412",
    ),
    (
        "7f2acc69d70f6df4805fa31fffd0c88431ed9cca5eba3fc7ca645e734d90dbe7",
        "5ac5c0d8cd0e2b781c2b4b3c03c39df3d2242d1f14919072515ef91a6b161283",
    ),
    (
        "6a7f1f4e94a86c9b09a28173affe56f7ba367304ac7887aada5e91a8671136f3",
        "761f22dcb28f1a6f5ebea86b93376b9ea45e2147d875309ce25569190e4d3e76",
    ),
    (
        "2da72a270763d3e07c628bf512f517970fbdad91fdd1b4ccbf1faa3c8bc4b2bd",
        "b75ba3821381b62506f1ee9150ddc733f0fe02837765ea6e7c092422027db622",
    ),
    (
        "e558d6a7ac8c34f4bc339137b32ee0c0071d04bfbe0e884fe6ed7a391485281f",
        "e0efcffaccfe7f7b95ff205ef811f0787833c34cd777174092ed7846da205b2c",
    ),
    (
        "ba09ab44eeda41aba82276bdaa9480eac671683e5dfb436cb1bfa25b683a727d",
        "c630e3dd7f0b027498dd6686831000fb49eedbe3986133748a95ac6c2b13b0a4",
    ),
    (
        "970e6881ee3fece534729b85f15ab5e5561bcfa9ff9f971c5b66309d79e94552",
        "c51e777f51219e1b7c73a105a044f0e109baa1712eb472a02a8588e61be02102",
    ),
    (
        "5408595f5bf8137b133efc5195eda09afaed2196ccf0828125c117fc535a4ef8",
        "9f967f179c4c6b7c4d81a92452f715471a116ad7218165f758dba08120d81a93",
    ),
    (
        "bfb628183851610527571d7db53b3594dea248bd01cc0996e085bf56a4688589",
        "baf22cf80914681bd559c56925d2db30afeae3a9e065de80d66bbe9af5163df9",
    ),
    (
        "0ec63590aab31a928300687fb1c98a16f1730ebb778f338c98cffc8e8c84d9fe",
        "51454882a38d5f37135a4d4cd5886c09272175ced4f0d3d5bf9c4e3b9975c996",
    ),
    (
        "4d5321f9b0c93bc4c477f851f9b0c628976e608e2de3fc2dd1b8726c303b95db",
        "4e9b304ee761630f2e7858215a0fd2415c6574d38e47c88463bfb8d1d104dd1c",
    ),
    (
        "1ee10b62eb0e63b03d820e8bb6c6a1b94e62cedd648ada87a908ce095c656e21",
        "a9af24191c1fede1cdf85acea37a99e598152305d52536045a72cfaeefbbb0e9",
    ),
    (
        "32d133da47b58d8f388511b860233a395373f21d1ce6b9d9abae28c2703fddba",
        "200853185cf9fb15970861378f443f2b6f17c4bffb8667f2c2c9645eba1cc812",
    ),
    (
        "14506a20c407d0de70848ea52da4b10d234d70e2136969c13df871b8e3a29c7e",
        "c9b77453ccdedf07133dbb23779fb4c30878d7c1e1d37aab735ec571f92e052c",
    ),
    (
        "cd6a73e7af6a5657bbd6d6674e104108d86c5f98c42d1206d61fa87681c7453c",
        "85ab56728a20156f85d0b6a114866b39ad170f9789588f4f2d6e2e3e8a6246c3",
    ),
    (
        "21e0f3599e229f1ec4695be4b76a2a28d18ac7b7af0f38b2dbd729b0c2446fda",
        "4e3de8db841edb79f815d515d5c6fee7092dac41ef1d9eb009c8270477022e6f",
    ),
    (
        "2425e181835737c3286afbf01af13cf37d0e761468528065d2b0cacdded1d3c5",
        "e95bff65700166923d7c29fa0fdcef487639a116646393046168a6b1bf309942",
    ),
)
EXPECTED_CORNER_DIGESTS: tuple[tuple[Digest, Digest], ...] = (
    (
        "96f9b21212703ce5a62ca17fb76b1e08c592cf6f2437a171dc59630fafc2e5bb",
        "eb0f50a2add43f5ac2564e4690a9272780792dacf4b99eeddcc50c58f4c9074c",
    ),
    (
        "2206635b1fa82835f0fe445bce0d803f6b1df1c0dce5dd09f6dbc8c2e6dda7d0",
        "47291b1da9c3014266badc8fa3bc6341d4836c4b545ffb9d28c44faf19c57b85",
    ),
    (
        "b0bb13b0f501ca11abead57a3863b4ca08f39d5d217dfcdbd7eec63134850979",
        "cdcbddd2d6847fa5c96055ebb41b68ae4f5ac5db9dc6fed69bbad88ed0f2c121",
    ),
    (
        "4e477095861f2bd151a87e7a257ee9f85a6399542e5fd3965d44097c5a660ac6",
        "d3780af8206bbaaef6dfd6197c24467a4d4492889fbd68b98edfe73147638f22",
    ),
    (
        "d8b18147aa6b65a718af720f9069dcb5c2df8ec4a6825edc880c519851ee9f5d",
        "a9112f227b41fbb83acac8ef208850796f4ad003e6baf2d8baaaf24a7d51ec5b",
    ),
    (
        "ac6474450754a7f1bba0cf0d9cf6afbac5d14b1233550665b465cdc3c0d1782d",
        "e70a9845ba862071fa048dfb046a29ba0b82541150732bc2c8690dd7205fa9d0",
    ),
    (
        "056d958d7a64ac1f2655ed5c3890ddbc836ef5022d9e5b7d984a9e63c0ee5120",
        "634b5f27f62a3c6c8a983b27ecf3c95df13a01670f984b6b2718ccef9c30be98",
    ),
    (
        "bd915fee6d7245d072d8fa8ceb31d3073445b1050b99ea7a333a01cc946d742e",
        "bfc8cf512b0818bdf8e0a08dcd5de0ca4e802199a7806953088753359cfc594f",
    ),
    (
        "d39ca51d4602fe2fa16d2b39fa7b2aba282c42fda32dc6fb43154011e06d99dc",
        "e307ba2c48a3abfff23806593ee5d34944fcb9577b15c86504430e2e4316fcb2",
    ),
    (
        "1f64a4d35af23c851aaa7bc80dc77bc9845c18eddd21c31516e16ccd0d686bf5",
        "58fc6041c9cf64912585df17bf560475c2db9307b018f849a5b42f3134fc9d0d",
    ),
    (
        "d750696a7eb707be8272c08ab366312920e7184bd1107451c3696f9f288bdd79",
        "88c39ba12bd40766a38a24416f6a9ed6ab899f9eb5fcc0f05bac945fb1e97db5",
    ),
    (
        "bb18244b08bd36380e7cfbc5520ee95397ab95f5f7878c00c69dfe0e06ed36f3",
        "d94a9e44e0af8e7104dd38a8b159bdb6cdcebf5044d51abb40812b6f98787d37",
    ),
    (
        "cf1a3b117c737c8b083e84b871026c41c9e919b66f01de05f43d77d0fbf63a1b",
        "1a33f73db848a62603f34de1b6256e7220714d4a3b5c67382fc2fcb04fc848a7",
    ),
    (
        "cc2bd249b813776e7da484f4a31a8975cb21a99d94cd77021c410379bb8a7716",
        "595eae3b38532ed5f7e559ff71b833cddd643101ee1e1e1763c9cef3b6acc7c7",
    ),
    (
        "2bc78995ba44f64708875a64a2bb5803a7bb5252f4666a59a545d3ea56b1e91d",
        "dcd1f5a672dcefc224c8e693ea4c7522e0ea5d485800d31a9fd6ff80b4404e0e",
    ),
    (
        "d2bcf9aeb0b15f0da6974aa2f316b0c23fd6336ff04b6ebf2cca46a416d5b525",
        "39b5a28b06f2e0d3dd23ed29034b9153458d45510d3299ff1b2ad15b87365831",
    ),
    (
        "2426c436ee006f6812b9ae8066690d41511e6b59eea5b5d13c864d0bee917c3d",
        "58bc8ffaa24af1895f7574cffc468c5fa4efdfc73e233db3ecd6b4dc4775eec7",
    ),
    (
        "fb279b92ab6ada39c879c45064eae52a2f314e5798bf88d9aba1d18e0aff82fc",
        "98736ad94fc2fef51e18bb44ded51e18c8e56bc54f0c822d644d7010c59df774",
    ),
    (
        "82158a5d7203c1ca7052db2dfa32482ad446ced9b39fad79b525144e9338388f",
        "e6fb8c47652af36ac0fa32ae95104145867cff59f2acde3ce3d0636b456af483",
    ),
    (
        "6ec1cf2701f278b2700157aef81ab5bdd0a20ee397ca695642f61a0f2c3ee56b",
        "d664803a7ff0ffabeec0df3d410301a858c93f760e217854fc73f88c7a22018c",
    ),
    (
        "bef00e047715ae23ca7b6615c2b4929535a8261c652517da692dd5687b36a091",
        "a24e1756f7658ef6c9fab3be2ba8f803b0b90ae4458fce896187dba5f07d72db",
    ),
)
EXPECTED_MARGIN_DIGESTS: tuple[tuple[Digest, Digest], ...] = (
    (
        "b3dbebaa008b65c28e3881a799b81346053887c8d4da4d9a7ccfcb03b47644ed",
        "4916bc20760d7cc29fc5cadaf433dedc01371b2cfa45bfdc19d58a73ab56f973",
    ),
    (
        "988982147774392518f81d02b4f8c51781c77b0ed5522d7864bb8a3c4b55e4a6",
        "6a7cadf529c2986332c9da0ff4bbd79c3e62eb1bfb09e1b29f75d62904d875a5",
    ),
    (
        "2a2a05eca15795fd19e1ccd037187f528674cec9779950a3243b088a915b55b3",
        "01607bfd517e67f25a6fc7eca7a325b526e7098dc847fb2387eafaa7f713f7cd",
    ),
    (
        "86cca7cf0b44b6791dc5d878f904c9dfb41ccb2060952c348f56e1280691f86c",
        "9aba5249b7b37176dd1c1f5135d180d89810c8e43e1f6dadbbd3ab6ccf6a7093",
    ),
    (
        "897fe277ea4e24ba0a0522f322c3fcae03e2cbfbe78148f7d448b233e7c704da",
        "96c43e5057833ca9c91d035d95bfad2c7a74e664137cf6306a5f6d5d6921cfb8",
    ),
    (
        "692c523abbc1be9fd64c97b6fd3aac034f361ef2dbc3f8463d5ac1688339ff5a",
        "eae3edfa0e9dfb0ed5cf80bd1036d2a0d5d8a38a54c0f67d9f126267e5dd943b",
    ),
    (
        "2f6432f7b148e890a169726b1dd11cd44d03b3f5cda411c6c7a5a65d80e4fa14",
        "e59adb03faae51d8dfbf85a7ea227ac87ff4ee4eca297fbf0ddd121d53c3829f",
    ),
    (
        "ca841d44554aed623492f07171c7dfeb2996fccd855cd99196d3acad8f2a833a",
        "4da3d0e6122e1883393ff85476e49252be472c29957902bb7333cdf1e2ac6e75",
    ),
    (
        "8654de700ee98f1f55353e3e107bd4058efbf943fb1bc34e04b4001d3b1b2a4d",
        "a5ed31fc43b7d05e9b6ea98c5fbf88c082baf1594281cfb17e6e0fdb08597ee5",
    ),
    (
        "2adff3854d7ec674ab898ac39e48b260b6b96b3467bb22c767132ce2290ae9fc",
        "79d0956a1d6e68cfcd40216cd6bae61c82b44e26ab172d8efa147ee020cfa57b",
    ),
    (
        "7115f364449bffec263edc06f119c7479d7a8ccbfe971955d066926731ff4017",
        "96eea6fbac9369adfeb1ff7884dd772d775ec312708cd7b2c2b5a9e152344035",
    ),
    (
        "6a13fa8c39f9cc29421ade31aba574a2601d01468aa1e3de24a22f079e19ff0d",
        "67bb2b5a77852f6566849f97226a5bfc9e05a01e80f6bfe1e3451b611c65e0de",
    ),
    (
        "2aa75eb544d9082d2b12b7b7e48299d45174ffa98ac6fd60d5f2b6f3cea586d7",
        "ca33e878d66aeae13bbb161afaa1d56a417e0038ebcac5b50c7340a41e954642",
    ),
    (
        "3ec0fcde1426fe1dd3f7a671b6b7567c78d156072da9d61cdb38c798e090c336",
        "36a6519e48c986fa37d93c0c4489fd61eeb7a555333e68f7515245e8466392c5",
    ),
    (
        "29127b626b74c648f8a90bfe3bd15db51e38b8af7fefdeb5a4a923e0bd1ca4be",
        "54744210af475d160a119dedc5202339ee5fb6cb9c12955defde9fb6b4e72b61",
    ),
    (
        "8c7b90ed7af133dd29dff84acbf8fe68eab80579cdfd01b6a9c33bbacc223b9d",
        "211891abcdc131b7a12729a2b2d2ddd77220bab2bc9182a0a5e897f31593edc6",
    ),
    (
        "d713f8b13118b8c099f06fbfafb736263461a6debc35d08c6a1d2fa26ccc7bee",
        "4a5acd4ffcc73b96908d831f20b78df5bd0f0cf3452517a201dd1cf4b3c94b27",
    ),
    (
        "276534e488c8cd2f8769fbeda1d63c0aac7a48c4db96d3ebb12a8e9db704bf79",
        "5e3cc290c4c1975d7d400c84c72a60d8ccb6daca8d3fc103ab20bf348b57e5ba",
    ),
    (
        "7cb650c7b8669ce7fc9959f15f996988aaae52639102be8c4c00a44cc95c92ad",
        "0d86d4107111ec8f24383562af35baa452c788277634eb67f574730c4837134e",
    ),
    (
        "0f4e3d4002cd3724bb9fe0c2be8ebd170f9c3a48feff9e1cf8229df246742f7d",
        "dc33b00f0ebe704a1dfd6dc882da87d19a829e2db05239c1beb5ab9dfe23395a",
    ),
    (
        "bbd8a5dd4e177ee648f6cf58984e2d6247d4c2f79c9a5b0003efff90d66f2559",
        "a5473c80b6d3a4f9ed56934f5f40aa1cda2ef66442b8f7d62a830e8551b6cf26",
    ),
)
EXPECTED_POINT_MINIMUM_DIGESTS: tuple[Digest, Digest] = (
    "b40ccd510d71613c252f960616b79966afc84e51ae1919d07949d46cd8bb534e",
    "fc3b8ee238b9f8ec46efbe258ca69fa901139a00b8d9d93f9354e11c6e598d5c",
)
EXPECTED_POINT_CORNER_DIGESTS: tuple[Digest, Digest] = (
    "74f7e26a27633d3929c6f62ad0f7386be752ec9853211e584ce182d2e8a6ac32",
    "178d882c5c6540b7acb2967dc6fd5b5b888b54901ab15118a5adef6f2f7d47df",
)
EXPECTED_POINT_MARGIN_DIGESTS: tuple[Digest, Digest] = (
    "99f851d726ff672d6bf38c145f17864bcb16f68358eec3768a7762d6bcde174b",
    "78c7b2d52122bd83e1a3b8c941adab5efd448ef194a36348502346e0f7890582",
)
EXPECTED_REJECTED_T_DIGESTS: tuple[Digest, Digest] = (
    "20df0bacd7878c11952b6d0f1cf51c42d841e98e2639f7df0f8fedf06b6e1370",
    "20df0bacd7878c11952b6d0f1cf51c42d841e98e2639f7df0f8fedf06b6e1370",
)
EXPECTED_REJECTED_POINT_T_DIGESTS: tuple[Digest, Digest] = (
    "61132fd4457c4072dfb04a076a37e7a97921fedd7390bad64e63d2937e7f3716",
    "61132fd4457c4072dfb04a076a37e7a97921fedd7390bad64e63d2937e7f3716",
)
NONCLAIMS: tuple[ScopeStatement, ...] = (
    "no exact full g4 covector or adapted norm is claimed or needed",
    "no crossing, recurrence, open-ball, or P1 conclusion is proved",
    "no arbitrary-data continuation or blowup exclusion is proved",
    "no global regularity theorem is claimed",
    "no Clay Millennium problem solution is claimed",
)


class _SourceLockValues(BaseModel):
    model_config = ConfigDict(extra="forbid", frozen=True)

    b67_proof_digest: Digest
    b67_test_digest: Digest
    b66_proof_digest: Digest
    b66_test_digest: Digest


class SourceLocks(_SourceLockValues):
    @model_validator(mode="after")
    def matches_sealed_sources(self) -> Self:
        if self.model_dump() != _source_lock_values().model_dump():
            raise ValueError("the sealed B67 source bytes changed")
        return self


class Q4Ledger(BaseModel):
    model_config = ConfigDict(extra="forbid", frozen=True)

    dilation: PositiveInteger
    lattice_constant: PositiveInteger
    moments: tuple[
        PositiveRational, PositiveRational, PositiveRational, PositiveRational, PositiveRational
    ]
    q4_plain: PositiveRational
    q4_tri: PositiveRational
    q4_plain_digest: Digest
    q4_tri_digest: Digest
    k4_bar: PositiveRational
    k4_bar_digest: Digest
    threshold: PositiveRational
    threshold_digest: Digest
    tri_is_three_plain: Literal[True]
    lattice_exceeds_nine: Literal[True]
    pair_bound_constant: Literal[1]
    threshold_to_k4: Literal[9_886_326]

    @model_validator(mode="after")
    def reconstructs_quartic_bound(self) -> Self:
        if self != _q4_values():
            raise ValueError("the analytic Q4/K4 ledger changed")
        return self


class QuarticTransferLedger(BaseModel):
    model_config = ConfigDict(extra="forbid", frozen=True)

    horizon: PositiveRational
    a0: PositiveRational
    z1: PositiveRational
    z2: PositiveRational
    z3: PositiveRational
    z4: PositiveRational
    z: PositiveRational
    z_ge3: PositiveRational
    y: PositiveRational
    r4: PositiveRational
    r4_from_r3: PositiveRational
    g0_linear: PositiveRational
    g1_linear: PositiveRational
    g2_linear: PositiveRational
    g3_linear: PositiveRational
    g4_analytic: PositiveRational
    nonlinear: PositiveRational
    total_stretching_transfer: PositiveRational
    total_from_cubic_identity: PositiveRational
    cubic_stretching_transfer: PositiveRational
    improvement: PositiveRational

    @model_validator(mode="after")
    def reconstructs_quartic_transfer(self) -> Self:
        if self != _quartic_transfer(self.horizon):
            raise ValueError("the direct R4 or quartic transfer changed")
        return self


class AnalyticOneTailTransferLedger(BaseModel):
    model_config = ConfigDict(extra="forbid", frozen=True)

    horizon: PositiveRational
    center_radius: PositiveRational
    q_gt3_plain: PositiveRational
    one_tail: PositiveRational
    two_and_three_tail: PositiveRational
    g0_linear: PositiveRational
    g1_linear: PositiveRational
    g2_linear: PositiveRational
    g3_linear: PositiveRational
    nonlinear: PositiveRational
    total_stretching_transfer: PositiveRational
    cubic_stretching_transfer: PositiveRational
    quartic_stretching_transfer: PositiveRational
    improvement_from_cubic: PositiveRational
    improvement_beyond_quartic: PositiveRational

    @model_validator(mode="after")
    def reconstructs_one_tail_transfer(self) -> Self:
        if self != _analytic_one_tail_transfer(self.horizon):
            raise ValueError("the analytic one-tail transfer changed")
        return self


class GateMargins(BaseModel):
    model_config = ConfigDict(extra="forbid", frozen=True)

    source_name: ChartName
    domain: Interval
    x: PositiveRational
    p: PositiveRational
    t: PositiveRational
    g: PositiveRational
    h_gamma: PositiveRational
    p2: PositiveRational
    digest: Digest

    @model_validator(mode="after")
    def reconstructs_gate_margins(self) -> Self:
        if self != _margin_values(self.source_name, self.domain):
            raise ValueError("the exact B68 sign margins changed")
        return self


class VertexLedger(BaseModel):
    model_config = ConfigDict(extra="forbid", frozen=True)

    source_name: ChartName
    domain: Interval
    primitive_box: PrimitiveIntervals
    corner_values: tuple[Rational, ...]
    minimum: PositiveRational
    minimum_digest: Digest
    corner_digest: Digest
    minimizing_index: Annotated[int, Field(ge=0, lt=32)]
    minimizing_vertex: VertexBits

    @model_validator(mode="after")
    def reconstructs_vertex_minimum(self) -> Self:
        if self != _vertex_values(self.source_name, self.domain):
            raise ValueError("the accepted B68 vertex minimum changed")
        return self


class QuarticSlab(BaseModel):
    model_config = ConfigDict(extra="forbid", frozen=True)

    source_name: ChartName
    domain: Interval
    stretching_transfer: AnalyticOneTailTransferLedger
    enclosure: diagnostics.DiagnosticSlab
    vertices: VertexLedger
    margins: GateMargins

    @model_validator(mode="after")
    def reconstructs_accepted_slab(self) -> Self:
        if self != _quartic_slab(self.source_name, self.domain) or not _accepted_slab(self):
            raise ValueError("the B68 analytic slab is not exactly certified")
        return self


class AdaptiveChart(BaseModel):
    model_config = ConfigDict(extra="forbid", frozen=True)

    source_name: ChartName
    cutoff: PositiveInteger
    slabs: tuple[QuarticSlab, ...]
    endpoint: QuarticSlab


class TruthBoundary(BaseModel):
    model_config = ConfigDict(extra="forbid", frozen=True)

    rejected_domain: Interval
    rejected: tuple[diagnostics.DiagnosticSlab, diagnostics.DiagnosticSlab]
    t_lower_digests: tuple[Digest, Digest]
    right_point_domain: Interval
    right_point_boxes: tuple[diagnostics.DiagnosticSlab, diagnostics.DiagnosticSlab]
    right_point_t_lower_digests: tuple[Digest, Digest]
    other_required_signs_positive: Literal[True]
    t_prerequisite_fails: Literal[True]
    right_point_t_lower_negative: Literal[True]
    h_gamma_assessed: Literal[False]

    @model_validator(mode="after")
    def reconstructs_truth_boundary(self) -> Self:
        if self != _truth_boundary_values():
            raise ValueError("the B68 exact truth boundary changed")
        return self


class AnalyticQuarticTwoCutoffCertificate(BaseModel):
    model_config = ConfigDict(extra="forbid", frozen=True)

    source_locks: SourceLocks
    q4: Q4Ledger
    previous_window: Interval
    extension_slabs: tuple[Interval, ...]
    extension_window: Interval
    common_window: Interval
    charts: tuple[AdaptiveChart, AdaptiveChart]
    truth_boundary: TruthBoundary
    nonclaims: tuple[ScopeStatement, ...]

    @model_validator(mode="after")
    def reconstructs_analytic_quartic_window(self) -> Self:
        source = _source_b67_certificate()
        expected_charts = tuple(_adaptive_chart(name) for name in CHART_NAMES)
        if self.source_locks.model_dump() != _source_lock_values().model_dump():
            raise ValueError("the B68 source locks changed")
        if self.q4 != _q4_values():
            raise ValueError("the analytic quartic constant changed")
        if (
            self.previous_window,
            self.extension_slabs,
            self.extension_window,
            self.common_window,
        ) != (source.common_window, EXTENSION_SLABS, EXTENSION_WINDOW, COMMON_WINDOW):
            raise ValueError("the B68 schedule or theorem boundary changed")
        if any(left[1] != right[0] for left, right in pairwise(EXTENSION_SLABS)):
            raise ValueError("the B68 schedule stopped being contiguous")
        if source.common_window[1] != EXTENSION_WINDOW[0] or self.charts != expected_charts:
            raise ValueError("the B67/B68 join or two-cutoff charts changed")
        if self.truth_boundary != _truth_boundary_values():
            raise ValueError("the B68 endpoint classification changed")
        if self.nonclaims != NONCLAIMS:
            raise ValueError("the B68 nonclaims changed")
        return self


def _sha256(path: Path) -> Digest:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def _fraction_digest(value: Rational) -> Digest:
    return hashlib.sha256(f"{value.numerator}/{value.denominator}".encode()).hexdigest()


def _fractions_digest(values: tuple[Rational, ...]) -> Digest:
    payload = "".join(f"{value.numerator}/{value.denominator}\n" for value in values)
    return hashlib.sha256(payload.encode()).hexdigest()


@cache
def _source_lock_values() -> _SourceLockValues:
    proof_digest = _sha256(SOURCE_B67_PROOF_PATH)
    test_digest = _sha256(SOURCE_B67_TEST_PATH)
    if (proof_digest, test_digest) != (SOURCE_B67_PROOF_DIGEST, SOURCE_B67_TEST_DIGEST):
        raise ValueError("the sealed B67 source bytes changed")
    source = b67._certificate()
    return _SourceLockValues(
        b67_proof_digest=proof_digest,
        b67_test_digest=test_digest,
        b66_proof_digest=source.source_locks.b66_proof_digest,
        b66_test_digest=source.source_locks.b66_test_digest,
    )


@cache
def _source_b67_certificate() -> b67.CubicStretchingTwoCutoffCertificate:
    _source_lock_values()
    return b67._certificate()


@cache
def _q4_values() -> Q4Ledger:
    source = diagnostics._tail_certificate()
    moments = cast(
        tuple[
            PositiveRational,
            PositiveRational,
            PositiveRational,
            PositiveRational,
            PositiveRational,
        ],
        source.wiener[2],
    )
    m0, m1, m2, m3, m4 = moments
    q4_plain = sum(
        (moments[left] * moments[4 - left] for left in range(5)),
        start=Fraction(),
    )
    q4_tri = 6 * m0 * m4 + 6 * m1 * m3 + 3 * m2**2
    dilation = source.common_dilation
    k4_bar = Fraction(1, 2) * dilation**3 * q4_plain
    threshold = dilation**3 * source.lattice_constant * q4_tri
    if q4_tri != 3 * q4_plain or source.lattice_constant <= 9:
        raise ValueError("the Q4 identity or lattice threshold failed")
    ledger = Q4Ledger.model_construct(
        dilation=dilation,
        lattice_constant=source.lattice_constant,
        moments=moments,
        q4_plain=q4_plain,
        q4_tri=q4_tri,
        q4_plain_digest=_fraction_digest(q4_plain),
        q4_tri_digest=_fraction_digest(q4_tri),
        k4_bar=k4_bar,
        k4_bar_digest=_fraction_digest(k4_bar),
        threshold=threshold,
        threshold_digest=_fraction_digest(threshold),
        tri_is_three_plain=True,
        lattice_exceeds_nine=True,
        pair_bound_constant=1,
        threshold_to_k4=9_886_326,
    )
    if (
        ledger.q4_plain_digest,
        ledger.q4_tri_digest,
        ledger.k4_bar_digest,
        ledger.threshold_digest,
    ) != (Q4_PLAIN_DIGEST, Q4_TRI_DIGEST, K4_BAR_DIGEST, THRESHOLD_DIGEST):
        raise ValueError("the frozen analytic quartic constants changed")
    if k4_bar != Fraction(1, 2) * dilation**3 * q4_plain:
        raise ValueError("the Q4_tri versus Q4_plain factor-three guard failed")
    if not (q4_tri == 3 * q4_plain and k4_bar < threshold and threshold / k4_bar == 9_886_326):
        raise ValueError("the analytic quartic threshold did not close")
    return ledger


@cache
def _quartic_transfer(horizon: PositiveRational) -> QuarticTransferLedger:
    source = diagnostics._tail_certificate()
    q4 = _q4_values()
    cubic = b67._stretching_transfer(horizon)
    m0, m1, m2, m3, m4 = q4.moments
    z1, z2, z3, z4 = tuple(
        moment * horizon**degree for degree, moment in enumerate((m1, m2, m3, m4), start=1)
    )
    z = z1 + z2 + z3 + z4
    z_ge3 = z3 + z4
    y = b59._dynamic_tail(horizon).normalized_tail
    r4 = 6 * z1 * z4 * y + 6 * z2 * z_ge3 * y + 3 * z_ge3**2 * y + 3 * (m0 + z) * y**2 + y**3
    r4_from_r3 = cubic.remainder - q4.q4_tri * horizon**4 * y
    g4_analytic = source.common_dilation**3 * horizon**4 * q4.k4_bar * y
    nonlinear = source.common_dilation**6 * source.lattice_constant * r4
    total = sum(
        (
            cubic.g0_linear,
            cubic.g1_linear,
            cubic.g2_linear,
            cubic.g3_linear,
            g4_analytic,
            nonlinear,
        ),
        start=Fraction(),
    )
    total_from_cubic_identity = (
        cubic.total_stretching_transfer
        - source.common_dilation**6
        * (source.lattice_constant - Fraction(1, 6))
        * q4.q4_tri
        * horizon**4
        * y
    )
    if r4 != r4_from_r3 or total != total_from_cubic_identity:
        raise ValueError("the direct R4 and independent epsilon4 identities disagree")
    return QuarticTransferLedger.model_construct(
        horizon=horizon,
        a0=m0,
        z1=z1,
        z2=z2,
        z3=z3,
        z4=z4,
        z=z,
        z_ge3=z_ge3,
        y=y,
        r4=r4,
        r4_from_r3=r4_from_r3,
        g0_linear=cubic.g0_linear,
        g1_linear=cubic.g1_linear,
        g2_linear=cubic.g2_linear,
        g3_linear=cubic.g3_linear,
        g4_analytic=g4_analytic,
        nonlinear=nonlinear,
        total_stretching_transfer=total,
        total_from_cubic_identity=total_from_cubic_identity,
        cubic_stretching_transfer=cubic.total_stretching_transfer,
        improvement=cubic.total_stretching_transfer - total,
    )


def _q_gt3_plain(horizon: PositiveRational) -> PositiveRational:
    moments = _q4_values().moments
    return sum(
        (
            left_moment * right_moment * horizon ** (left_degree + right_degree)
            for left_degree, left_moment in enumerate(moments)
            for right_degree, right_moment in enumerate(moments)
            if left_degree + right_degree > 3
        ),
        start=Fraction(),
    )


@cache
def _analytic_one_tail_transfer(horizon: PositiveRational) -> AnalyticOneTailTransferLedger:
    source = diagnostics._tail_certificate()
    cubic = b67._stretching_transfer(horizon)
    quartic = _quartic_transfer(horizon)
    moments = _q4_values().moments
    center_radius = sum(
        (moment * horizon**degree for degree, moment in enumerate(moments)),
        start=Fraction(),
    )
    q_gt3_plain = _q_gt3_plain(horizon)
    y = quartic.y
    one_tail = Fraction(1, 2) * q_gt3_plain * y
    two_and_three_tail = 3 * center_radius * y**2 + y**3
    nonlinear = source.common_dilation**6 * (
        one_tail + source.lattice_constant * two_and_three_tail
    )
    total = sum(
        (
            cubic.g0_linear,
            cubic.g1_linear,
            cubic.g2_linear,
            cubic.g3_linear,
            nonlinear,
        ),
        start=Fraction(),
    )
    cubic_improvement = (
        3 * source.common_dilation**6 * (source.lattice_constant - Fraction(1, 6)) * q_gt3_plain * y
    )
    if cubic.remainder != 3 * q_gt3_plain * y + two_and_three_tail:
        raise ValueError("the direct R3 one-/two-/three-tail split changed")
    if total != cubic.total_stretching_transfer - cubic_improvement:
        raise ValueError("the analytic one-tail identity changed")
    if Fraction(1, 2) * _q4_values().q4_plain != Fraction(1, 6) * _q4_values().q4_tri:
        raise ValueError("the degree-four specialization stopped recovering K4_bar")
    return AnalyticOneTailTransferLedger.model_construct(
        horizon=horizon,
        center_radius=center_radius,
        q_gt3_plain=q_gt3_plain,
        one_tail=one_tail,
        two_and_three_tail=two_and_three_tail,
        g0_linear=cubic.g0_linear,
        g1_linear=cubic.g1_linear,
        g2_linear=cubic.g2_linear,
        g3_linear=cubic.g3_linear,
        nonlinear=nonlinear,
        total_stretching_transfer=total,
        cubic_stretching_transfer=cubic.total_stretching_transfer,
        quartic_stretching_transfer=quartic.total_stretching_transfer,
        improvement_from_cubic=cubic.total_stretching_transfer - total,
        improvement_beyond_quartic=quartic.total_stretching_transfer - total,
    )


def _transfer_errors(name: ChartName, horizon: PositiveRational) -> ErrorQuintet:
    previous = b67._transfer_errors(name, horizon)
    return (
        previous[0],
        previous[1],
        previous[2],
        _analytic_one_tail_transfer(horizon).total_stretching_transfer,
        previous[4],
    )


@cache
def _primitive_intervals(name: ChartName, domain: Interval) -> PrimitiveIntervals:
    source = b59._source_chart(name)
    series = b59._physical_primitive_series(source.normalized_primitives)
    high = b59._high_remainders(domain[1])
    transfer = _transfer_errors(name, domain[1])
    return cast(
        PrimitiveIntervals,
        tuple(
            b59._add_intervals(
                b59._add_intervals(
                    b59._polynomial_interval(row, domain),
                    (-high_error, high_error),
                ),
                (-transfer_error, transfer_error),
            )
            for row, high_error, transfer_error in zip(series, high, transfer, strict=True)
        ),
    )


@cache
def _diagnostic_slab(name: ChartName, domain: Interval) -> diagnostics.DiagnosticSlab:
    source = b59._source_chart(name)
    primitives = _primitive_intervals(name, domain)
    signal, gamma = b59._diagnostic_intervals(primitives)
    return diagnostics.DiagnosticSlab(
        name="bridge",
        cutoff=source.cutoff,
        domain=domain,
        high_remainders=b59._high_remainders(domain[1]),
        transfer_errors=_transfer_errors(name, domain[1]),
        primitives=primitives,
        signal=signal,
        gamma=gamma,
        p2=b59._p2_interval(primitives, source.cutoff),
    )


def _expected_digests(name: ChartName, domain: Interval) -> tuple[Digest, Digest, Digest]:
    chart_index = CHART_NAMES.index(name)
    if domain == ENDPOINT_DOMAIN:
        return (
            EXPECTED_POINT_MINIMUM_DIGESTS[chart_index],
            EXPECTED_POINT_CORNER_DIGESTS[chart_index],
            EXPECTED_POINT_MARGIN_DIGESTS[chart_index],
        )
    try:
        domain_index = EXTENSION_SLABS.index(domain)
    except ValueError as error:
        raise ValueError("the B68 vertex domain is outside the frozen schedule") from error
    return (
        EXPECTED_MINIMUM_DIGESTS[domain_index][chart_index],
        EXPECTED_CORNER_DIGESTS[domain_index][chart_index],
        EXPECTED_MARGIN_DIGESTS[domain_index][chart_index],
    )


@cache
def _vertex_values(name: ChartName, domain: Interval) -> VertexLedger:
    primitives = _primitive_intervals(name, domain)
    if primitives[3][0] <= 0:
        raise ValueError("the B65 vertex lemma requires a positive T lower bound")
    corners = b65._corner_values(primitives)
    minimum = min(corners)
    index = corners.index(minimum)
    ledger = VertexLedger.model_construct(
        source_name=name,
        domain=domain,
        primitive_box=primitives,
        corner_values=corners,
        minimum=minimum,
        minimum_digest=_fraction_digest(minimum),
        corner_digest=b65._corner_digest(corners),
        minimizing_index=index,
        minimizing_vertex=b65.VERTEX_BITS[index],
    )
    expected_minimum, expected_corners, _ = _expected_digests(name, domain)
    if len(corners) != 32 or (
        ledger.minimum_digest,
        ledger.corner_digest,
    ) != (expected_minimum, expected_corners):
        raise ValueError("the frozen B68 vertex fingerprint changed")
    return ledger


@cache
def _margin_values(name: ChartName, domain: Interval) -> GateMargins:
    slab = _diagnostic_slab(name, domain)
    corners = b65._corner_values(slab.primitives)
    values = (
        slab.primitives[1][0],
        slab.primitives[2][0],
        slab.primitives[3][0],
        slab.signal[0],
        min(corners),
        slab.p2[0],
    )
    ledger = GateMargins.model_construct(
        source_name=name,
        domain=domain,
        x=values[0],
        p=values[1],
        t=values[2],
        g=values[3],
        h_gamma=values[4],
        p2=values[5],
        digest=_fractions_digest(values),
    )
    if ledger.digest != _expected_digests(name, domain)[2]:
        raise ValueError("the frozen exact B68 margins changed")
    return ledger


@cache
def _quartic_slab(name: ChartName, domain: Interval) -> QuarticSlab:
    return QuarticSlab.model_construct(
        source_name=name,
        domain=domain,
        stretching_transfer=_analytic_one_tail_transfer(domain[1]),
        enclosure=_diagnostic_slab(name, domain),
        vertices=_vertex_values(name, domain),
        margins=_margin_values(name, domain),
    )


def _accepted_slab(slab: QuarticSlab) -> bool:
    return all(
        value > 0
        for value in (
            slab.enclosure.primitives[1][0],
            slab.enclosure.primitives[2][0],
            slab.enclosure.primitives[3][0],
            slab.enclosure.signal[0],
            slab.vertices.minimum,
            slab.enclosure.p2[0],
        )
    )


@cache
def _adaptive_chart(name: ChartName) -> AdaptiveChart:
    return AdaptiveChart(
        source_name=name,
        cutoff=b59._source_chart(name).cutoff,
        slabs=tuple(_quartic_slab(name, domain) for domain in EXTENSION_SLABS),
        endpoint=_quartic_slab(name, ENDPOINT_DOMAIN),
    )


def _other_required_signs_positive(slab: diagnostics.DiagnosticSlab) -> bool:
    return all(
        value > 0
        for value in (
            slab.primitives[1][0],
            slab.primitives[2][0],
            slab.signal[0],
            slab.p2[0],
        )
    )


@cache
def _truth_boundary_values() -> TruthBoundary:
    rejected = cast(
        tuple[diagnostics.DiagnosticSlab, diagnostics.DiagnosticSlab],
        tuple(_diagnostic_slab(name, REJECTED_DOMAIN) for name in CHART_NAMES),
    )
    digests = cast(
        tuple[Digest, Digest],
        tuple(_fraction_digest(slab.primitives[3][0]) for slab in rejected),
    )
    right_points = cast(
        tuple[diagnostics.DiagnosticSlab, diagnostics.DiagnosticSlab],
        tuple(_diagnostic_slab(name, REJECTED_RIGHT_POINT) for name in CHART_NAMES),
    )
    right_point_digests = cast(
        tuple[Digest, Digest],
        tuple(_fraction_digest(slab.primitives[3][0]) for slab in right_points),
    )
    other_positive = all(_other_required_signs_positive(slab) for slab in rejected)
    t_fails = all(slab.primitives[3][0] < 0 < slab.primitives[3][1] for slab in rejected)
    right_point_lower_negative = all(slab.primitives[3][0] < 0 for slab in right_points)
    if (
        digests != EXPECTED_REJECTED_T_DIGESTS
        or right_point_digests != EXPECTED_REJECTED_POINT_T_DIGESTS
        or not (other_positive and t_fails and right_point_lower_negative)
    ):
        raise ValueError("the frozen B68 rejected-slab classification changed")
    return TruthBoundary.model_construct(
        rejected_domain=REJECTED_DOMAIN,
        rejected=rejected,
        t_lower_digests=digests,
        right_point_domain=REJECTED_RIGHT_POINT,
        right_point_boxes=right_points,
        right_point_t_lower_digests=right_point_digests,
        other_required_signs_positive=True,
        t_prerequisite_fails=True,
        right_point_t_lower_negative=True,
        h_gamma_assessed=False,
    )


@cache
def _certificate() -> AnalyticQuarticTwoCutoffCertificate:
    source = _source_b67_certificate()
    return AnalyticQuarticTwoCutoffCertificate(
        source_locks=SourceLocks.model_validate(_source_lock_values().model_dump()),
        q4=Q4Ledger.model_validate(_q4_values().model_dump()),
        previous_window=source.common_window,
        extension_slabs=EXTENSION_SLABS,
        extension_window=EXTENSION_WINDOW,
        common_window=COMMON_WINDOW,
        charts=cast(
            tuple[AdaptiveChart, AdaptiveChart],
            tuple(_adaptive_chart(name) for name in CHART_NAMES),
        ),
        truth_boundary=TruthBoundary.model_validate(_truth_boundary_values().model_dump()),
        nonclaims=NONCLAIMS,
    )


def test_sealed_b67_and_exact_q4_factor_three_are_reconstructed() -> None:
    certificate = _certificate()
    q4 = certificate.q4

    assert certificate.source_locks.model_dump() == _source_lock_values().model_dump()
    assert _source_b67_certificate().common_window == b67.COMMON_WINDOW
    assert q4.q4_tri == 3 * q4.q4_plain
    assert q4.k4_bar == Fraction(1, 2) * q4.dilation**3 * q4.q4_plain
    assert q4.k4_bar == Fraction(1, 6) * q4.dilation**3 * q4.q4_tri
    assert q4.k4_bar != Fraction(1, 2) * q4.dilation**3 * q4.q4_tri
    assert q4.threshold == q4.dilation**3 * q4.lattice_constant * q4.q4_tri
    assert q4.lattice_constant > 9
    assert q4.k4_bar < q4.threshold
    assert q4.threshold / q4.k4_bar == 9_886_326


def test_unsquared_pair_majorant_and_degree_four_specialization() -> None:
    samples = tuple(Fraction(value, 4) for value in range(9))
    for a in samples:
        for b in samples:
            for r in samples:
                if abs(a - b) <= r <= a + b:
                    numerator = a * abs(r**2 - b**2) + b * abs(r**2 - a**2) + r * abs(a**2 - b**2)
                    assert numerator / (1 + r**2) <= (1 + a) ** 2 * (1 + b) ** 2
    q4 = _q4_values()
    assert Fraction(1, 2) * q4.q4_plain == Fraction(1, 6) * q4.q4_tri


def test_direct_r4_identity_and_refined_one_tail_transfer() -> None:
    for domain in (*EXTENSION_SLABS, ENDPOINT_DOMAIN):
        horizon = domain[1]
        quartic = _quartic_transfer(horizon)
        refined = _analytic_one_tail_transfer(horizon)
        previous = b67._stretching_transfer(horizon)

        assert quartic.r4 == quartic.r4_from_r3
        assert quartic.total_stretching_transfer == quartic.total_from_cubic_identity
        assert refined.total_stretching_transfer < quartic.total_stretching_transfer
        assert quartic.total_stretching_transfer < previous.total_stretching_transfer
        assert refined.two_and_three_tail == 3 * refined.center_radius * quartic.y**2 + quartic.y**3
        assert refined.nonlinear == _q4_values().dilation ** 6 * (
            Fraction(1, 2) * refined.q_gt3_plain * quartic.y
            + _q4_values().lattice_constant * refined.two_and_three_tail
        )


def test_schedule_joins_b67_and_every_two_cutoff_gate_is_strict() -> None:
    certificate = _certificate()

    assert certificate.previous_window == _source_b67_certificate().common_window
    assert certificate.previous_window[1] == certificate.extension_window[0]
    assert all(left[1] == right[0] for left, right in pairwise(certificate.extension_slabs))
    assert certificate.common_window == COMMON_WINDOW
    for chart in certificate.charts:
        assert len(chart.slabs) == 21
        for accepted in (*chart.slabs, chart.endpoint):
            assert _accepted_slab(accepted)
            assert (
                accepted.margins.digest == _expected_digests(chart.source_name, accepted.domain)[2]
            )
            previous = b67._transfer_errors(chart.source_name, accepted.domain[1])
            refined = accepted.enclosure.transfer_errors
            assert refined[:3] == previous[:3]
            assert refined[4] == previous[4]
            assert refined[3] == accepted.stretching_transfer.total_stretching_transfer
            assert accepted.enclosure.high_remainders == b59._high_remainders(accepted.domain[1])
    boundary = certificate.truth_boundary
    assert boundary.rejected_domain == REJECTED_DOMAIN
    assert boundary.other_required_signs_positive
    assert boundary.t_prerequisite_fails
    assert boundary.right_point_t_lower_negative
    assert boundary.h_gamma_assessed is False
    for rejected in boundary.rejected:
        assert rejected.primitives[3][0] < 0 < rejected.primitives[3][1]
    for right_point in boundary.right_point_boxes:
        assert right_point.primitives[3][0] < 0


def test_synchronized_source_math_schedule_vertex_and_scope_forgeries_fail_closed() -> None:
    certificate = _certificate()

    source_forgery = certificate.model_dump()
    source_forgery["source_locks"]["b67_test_digest"] = "0" * 64
    with pytest.raises(ValidationError, match="source bytes"):
        AnalyticQuarticTwoCutoffCertificate.model_validate(source_forgery)

    q4_forgery = certificate.q4.model_dump()
    q4_forgery["k4_bar"] = certificate.q4.k4_bar + 1
    with pytest.raises(ValidationError, match="Q4/K4"):
        Q4Ledger.model_validate(q4_forgery)

    transfer = certificate.charts[0].slabs[0].stretching_transfer
    transfer_forgery = transfer.model_dump()
    transfer_forgery["one_tail"] = transfer.one_tail + 1
    with pytest.raises(ValidationError, match="one-tail transfer"):
        AnalyticOneTailTransferLedger.model_validate(transfer_forgery)

    slab = certificate.charts[0].slabs[0]
    slab_forgery = slab.model_dump()
    slab_forgery["vertices"]["minimum"] = slab.vertices.minimum + 1
    with pytest.raises(ValidationError, match="vertex minimum"):
        QuarticSlab.model_validate(slab_forgery)

    schedule_forgery = certificate.model_dump()
    schedule_forgery["extension_slabs"] = certificate.extension_slabs[:-1]
    with pytest.raises(ValidationError, match="schedule or theorem boundary"):
        AnalyticQuarticTwoCutoffCertificate.model_validate(schedule_forgery)

    boundary_forgery = certificate.truth_boundary.model_dump()
    boundary_forgery["h_gamma_assessed"] = True
    with pytest.raises(ValidationError):
        TruthBoundary.model_validate(boundary_forgery)

    scope_forgery = certificate.model_dump()
    scope_forgery["nonclaims"] = certificate.nonclaims[:-1]
    with pytest.raises(ValidationError, match="nonclaims"):
        AnalyticQuarticTwoCutoffCertificate.model_validate(scope_forgery)


def test_proof_records_analytic_bound_scaling_and_truth_boundary() -> None:
    assert PROOF_PATH.exists()
    proof = PROOF_PATH.read_text()
    required_phrases = (
        "a=|p|_2/L_c",
        "b=|q|_2/L_c",
        "r=|p+q|_2/L_c",
        "(1+r^2)^(-1)",
        "Q4_tri=3 Q4_plain",
        "Kbar_4=(1/6) L_c^3 Q4_tri",
        "C_lat>9",
        "diagonal factor `1/2`",
        "C_lat remains on the two-tail and three-tail terms",
        "No exact full `g_4` covector",
        "no global regularity theorem",
        "no Clay Millennium problem solution",
    )
    for phrase in required_phrases:
        assert phrase in proof, phrase
