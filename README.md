# CheckDomainRating.com plugin for Dify

Source for the CheckDomainRating.com tool plugin on the Dify Marketplace.

The plugin looks up the CheckDomainRating.com rating (0 to 100) for up to 100 domains in one call, so a Dify agent or workflow can tell well-linked sites from unknown ones. See [checkdomainrating/README.md](checkdomainrating/README.md) for setup and usage, and [checkdomainrating/PRIVACY.md](checkdomainrating/PRIVACY.md) for what it sends.

## Layout

- `checkdomainrating/`: the plugin itself (manifest, provider, tools, assets).
- `tests/`: unit tests, plus live tests that run when `CHECKDOMAINRATING_API_KEY` is set.

## Test

```bash
pip install "dify_plugin>=0.4.0,<0.12.0" requests pytest
pytest tests
```

## Package

```bash
dify plugin package ./checkdomainrating
```

## Licence

MIT. Copyright (c) 2026 Two Phase, LLC.
