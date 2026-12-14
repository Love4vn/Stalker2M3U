# Enhanced IPTV engine

The original Stalker generator and sports matching scripts are retained. The enhanced branch adds Xtream and HTTPS M3U adapters, an approved-source manifest, private output and a single-run orchestrator.

## Setup

Use Python 3.11 and install requirements.txt plus curl_cffi, pycountry and pyyaml.

Create a local manifest using only sources you own or are authorized to use:

```text
m3u,https://example.invalid/list.m3u
xtream,https://example.invalid,MY_XTREAM
stalker,https://example.invalid,MY_STALKER
```

Replace the illustrative URLs with approved endpoints. Configure MY_XTREAM_USERNAME, MY_XTREAM_PASSWORD and MY_STALKER_MAC privately in the environment. Never commit credentials or generated playlists.

Run:

```sh
python run_enhanced.py sources.txt output
python run_enhanced.py sources.txt output --sports
```

Discovery is optional and review-only: python engine_cli.py discover DIRECTORY report.json. After independently verifying authorization, create an approved manifest and activate it with python engine_cli.py sync approved.txt sources.txt.

## Live acceptance

1. Run each authorized provider independently.
2. Verify the resulting channel count and playback of representative authorized streams in a local player.
3. Run the combined manifest and check the output for missing channels and playback directives.
4. Run sports matching and verify event mappings against current fixtures.
5. Confirm a failed source does not replace the existing combined playlist.

Offline CI does not establish provider connectivity, actual playback or sports matching accuracy. No scheduled enhanced execution is active. The default production branch remains unchanged. For recurring runs, use a private host scheduler after live acceptance, with restricted access to credentials and output.

The original public source lists are not used by the enhanced runner. Generated playlists can contain authentication material and must remain private.
