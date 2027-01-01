from dataclasses import dataclass
from typing import Dict


@dataclass(frozen=True)
class DeviceProfile:
    key: str
    name: str
    filename_name: str
    width: float
    height: float
    resolution: str
    dpi: int


DEVICE_PROFILES: Dict[str, DeviceProfile] = {
    "manta": DeviceProfile(
        "manta", "Supernote Manta (A5 X2)", "Supernote_Manta_A5X2",
        460.8, 614.4, "1920 x 2560 px", 300,
    ),
    "nomad": DeviceProfile(
        "nomad", "Supernote Nomad (A6 X2) & A6 X", "Supernote_Nomad_A6X2",
        336.96, 449.28, "1404 x 1872 px", 300,
    ),
    "a5x": DeviceProfile(
        "a5x", "Supernote A5 X (and legacy A5 / A6)", "Supernote_A5X",
        447.3, 596.4, "1404 x 1872 px", 226,
    ),
}

