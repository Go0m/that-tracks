# that-tracks

This project is 100% vibe coded. It's been working for me for about a year now, but I wanted to be able to pull the image without building it or needing creds, so OS it is. gl. gg.

A Discord bot that spots tracking parameters in the links people post and replies with the clean URL.

## What it strips

- On every link: `utm_source`, `utm_medium`, `utm_campaign`, `utm_term`, `utm_content`, `gclid`, `fbclid`, `mc_cid`, `mc_eid`, `igshid`.
- `si` on `youtube.com`, `youtu.be` and `spotify.com` and their subdomains only, since elsewhere it can be a real parameter.

It ignores other bots and replies at most once per channel every 10 seconds.

## Run it

The image is `ghcr.io/go0m/that-tracks`. It runs as uid 10001 and needs no ports or volumes, only the bot token. Put `DISCORD_TOKEN=<your bot token>` in a file such as `that-tracks.env`, readable only by you, then:

```
docker run -d --restart unless-stopped --env-file that-tracks.env ghcr.io/go0m/that-tracks:v0.2.0
```

It exits with a message if `DISCORD_TOKEN` is not set.

## Discord setup

1. Create an application at https://discord.com/developers/applications and add a bot. Under Bot, turn on Message Content Intent, and turn off Public Bot so only you can add it to servers.
2. Copy the bot token into `DISCORD_TOKEN`.
3. Invite it with `https://discord.com/oauth2/authorize?client_id=<client_id>&scope=bot&permissions=3072` (view channels and send messages).

## Development

- `requirements.in` lists the direct dependencies. `requirements.txt` is its hash-locked output from [uv](https://docs.astral.sh/uv/), with the command in its header; the image installs it with `--require-hashes`. `.mise.toml` pins the uv version.
- The base image is pinned by digest. Renovate keeps the base image, the lock and the workflow's actions current.

## Releases

Pull requests build the image without pushing it. Pushing a tag `vX.Y.Z` builds it and pushes `ghcr.io/go0m/that-tracks:vX.Y.Z` and `:sha-<short sha>`.

## License

[MIT](LICENSE)
