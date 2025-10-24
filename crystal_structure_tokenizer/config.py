from dataclasses import dataclass


@dataclass(frozen=True)
class BinConfig:
    L_bins: int = 256  # length & ratio bins
    A_bins: int = 256  # angle bins
    F_bins: int = 1024  # fractional bins
    a_lo: float = 2.0
    a_hi: float = 30.0
    r_lo: float = 0.2  # for b/a, c/a
    r_hi: float = 5.0
    ang_lo: float = 30.0
    ang_hi: float = 150.0


@dataclass(frozen=True)
class TokenizerConfig:
    symprec: float = 1e-3  # Å
    angle_tolerance: float = 5.0  # degrees
    bins: BinConfig = BinConfig()


DEFAULT_CONFIG = TokenizerConfig()
