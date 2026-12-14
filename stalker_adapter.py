"""Thin adapter for the existing Stalker generator."""
import asyncio
import os
import re

def export_stalker(source, env=None, generator_factory=None):
    env = os.environ if env is None else env
    mac = env.get(source.credential_ref + "_MAC", "")
    if not re.fullmatch(r"(?:[0-9A-Fa-f]{2}:){5}[0-9A-Fa-f]{2}", mac):
        raise ValueError("Configured account identifier required")
    async def run():
        factory = generator_factory
        if factory is None:
            from generate_playlist import M3UGenerator
            factory = M3UGenerator
        generator = factory(use_proxy=False, concurrency=1)
        return await generator.process_portal(source.url, mac)
    result = asyncio.run(run())
    if not result or not result.get("channels"):
        raise RuntimeError("No channels returned")
    def clean(value):
        return str(value or "").replace("\r", " ").replace("\n", " ").replace('"', "'")
    lines = ["#EXTM3U"]
    for channel in result["channels"]:
        lines.append(f'#EXTINF:-1 tvg-logo="{clean(channel.get("logo"))}" group-title="{clean(channel.get("group"))}",{clean(channel.get("name"))}')
        lines.extend(opt for opt in channel.get("extvlc_opts", []) if opt.startswith("#EXTVLCOPT:") and "\n" not in opt and "\r" not in opt)
        lines.append(clean(channel["stream_url"]))
    return "\n".join(lines) + "\n"
