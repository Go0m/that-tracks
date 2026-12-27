# that-tracks

This project is 100% vibe coded. It's been working for me for about a year now, but I wanted to be able to pull the image without building it or needing creds, so OS it is. gl. gg.

A Discord bot that spots tracking parameters in the links people post and replies with the clean URL.

## What it strips

`utm_source`, `utm_medium`, `utm_campaign`, `utm_term`, `utm_content`, `gclid`, `fbclid`, `mc_cid`, `mc_eid`, `igshid` and `si`, on every link.

It replies under the original message, so the original link stays available. The reply is one short line, picked at random from `OPENERS` in `links.py`, and the clean links. It has no link previews and pings nobody. It ignores other bots and direct messages, and replies at most once per channel every 10 seconds.

## Run it

The image is `ghcr.io/go0m/that-tracks`. It runs as uid 10001 and needs no ports or volumes, only the bot token. Put `DISCORD_TOKEN=<your bot token>` in a file such as `that-tracks.env`, readable only by you, then:

```
docker run -d --restart unless-stopped --env-file that-tracks.env ghcr.io/go0m/that-tracks:v0.2.0
```

It exits with a message if `DISCORD_TOKEN` is not set, and exits with status 1 after 5 minutes without a connection to Discord, so run it under something that restarts it.

For a health check, set `READY_FILE` to a path the bot can write, such as `/tmp/ready`: the file exists while the bot is connected to Discord.

## Discord setup

1. Create an application at https://discord.com/developers/applications and add a bot. Under Bot, turn on Message Content Intent, and turn off Public Bot so only you can add it to servers.
2. Copy the bot token into `DISCORD_TOKEN`.
3. Invite it with `https://discord.com/oauth2/authorize?client_id=<client_id>&scope=bot&permissions=68608` (view channels, send messages, and read message history, which replying needs).

## Development

- `requirements.in` lists the direct dependencies. `requirements.txt` is its hash-locked output from [uv](https://docs.astral.sh/uv/), with the command in its header; the image installs it with `--require-hashes`. `.mise.toml` pins uv and the Python the tests run on.
- `links.py` finds and cleans the links and builds the reply; `watchdog.py` gives up on a connection that stays down and keeps `READY_FILE`; `bot.py` connects them to Discord. `mise run test` runs the `test_*.py` files.
- The base image is pinned by digest. Renovate keeps the base image, the lock and the workflow's actions current.

## Releases

Pull requests run the tests and build the image without pushing it. Merging one that changes the image publishes it as `ghcr.io/go0m/that-tracks:vX.Y.Z` and `:sha-<short sha>`, with a signed provenance attestation. `X.Y` comes from the highest git tag and `Z` is the workflow's run number, so these versions skip numbers and have no git tag. Pushing a tag `vX.Y.0` publishes that version and moves later merges to `X.Y`. To check an image came from this repo's workflow:

```
gh attestation verify oci://ghcr.io/go0m/that-tracks:vX.Y.Z -R Go0m/that-tracks
```

## License

[MIT](LICENSE)
