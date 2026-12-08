# v0.2.16
# { "Depends": "py-genlayer:1jb45aa8ynh2a9c9xn3b7qqh8sm5q93hwfp7jqmwsfhh8jpz09h6" }
"""FeeCounter — minimal Studionet probe for GASPROOF fee-distribution contrast.

Deployed 2026-12-08 for the Validator Track GASPROOF package. The contract
holds one counter. `increment` is a plain deterministic write with no
value transfer and no LLM call, so the only variable between the two
contrast transactions is whether a fees distribution is attached.
"""
from genlayer import *


class FeeCounter(gl.Contract):
    count: u256
    last_caller: Address

    def __init__(self):
        self.count = u256(0)
        self.last_caller = gl.message.sender_address

    @gl.public.write
    def increment(self) -> None:
        self.count = u256(int(self.count) + 1)
        self.last_caller = gl.message.sender_address

    @gl.public.view
    def get_count(self) -> int:
        return int(self.count)
