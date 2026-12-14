"""Microsoft cloud endpoint profiles.

Keeping endpoints in data avoids commercial-cloud assumptions inside collectors.
"""

from dataclasses import dataclass


@dataclass(frozen=True, slots=True)
class CloudProfile:
    name: str
    authority: str
    graph: str
    exchange: str


CLOUDS: dict[str, CloudProfile] = {
    "commercial": CloudProfile(
        name="commercial",
        authority="https://login.microsoftonline.com",
        graph="https://graph.microsoft.com",
        exchange="https://outlook.office365.com",
    ),
    "gcc": CloudProfile(
        name="gcc",
        authority="https://login.microsoftonline.com",
        graph="https://graph.microsoft.com",
        exchange="https://outlook.office365.com",
    ),
    "gcch": CloudProfile(
        name="gcch",
        authority="https://login.microsoftonline.us",
        graph="https://graph.microsoft.us",
        exchange="https://outlook.office365.us",
    ),
}


def get_cloud(name: str) -> CloudProfile:
    try:
        return CLOUDS[name.casefold()]
    except KeyError as exc:
        raise ValueError(f"Unsupported Microsoft cloud: {name}") from exc

