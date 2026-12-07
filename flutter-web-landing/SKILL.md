---
name: flutter-web-landing
description: Build and host a small static website for a mobile app on GitHub Pages, with a landing page with store badges and screenshots, the privacy policy and support pages at stable URLs, and the /.well-known/assetlinks.json and apple-app-site-association files for deep links, on a custom domain with HTTPS. Use when the user needs a public privacy policy URL, a support URL for the stores, an app website or landing page, or somewhere to host deep-link verification files.
---

# App website on GitHub Pages

Both stores require a public privacy policy URL, and the App Store also requires a support URL. App Links and Universal Links need files at `https://<domain>/.well-known/`. One small static site covers all of these. It's plain HTML and CSS with no framework or build step, so it stays easy to maintain.

## 1. Decide where it lives

Check the current state:
```bash
ls docs site web 2>/dev/null; ls store_listing/*.html 2>/dev/null
git remote -v | head -1
```
Note: `web/` in a Flutter project is the Flutter web build target, so don't put the site there.

Options. Ask the user which one:
- **A `docs/` folder in the app repository**, published with Pages from `main` + `/docs`. It's simplest, and the policy is updated in the same PR as the code. The repository must be **public**, unless the user has a paid plan that allows Pages on private repositories.
- **A separate public repository** (for example `<app>-site`). Use this if the app repository is private. It can also host several apps.

The URL is `https://<user>.github.io/<repo>/`, or a custom domain. Deep link files need to be at the **domain root**, so use either a custom domain or the `<user>.github.io` repository.

## 2. Layout

```
docs/
  index.html                 landing page
  privacy/index.html         → /privacy/  (stable URL for the stores)
  support/index.html         → /support/
  assets/ icon.png, screenshots, badges
  .well-known/assetlinks.json
  .well-known/apple-app-site-association
  .nojekyll                  empty: Jekyll would otherwise skip .well-known
  CNAME                      only with a custom domain: one line, e.g. metersplit.app
  404.html
```

## 3. Content

- **Landing**: app icon, name, a one-line benefit, store badges linking to the real listings (Play: `https://play.google.com/store/apps/details?id=<applicationId>`; App Store: ask for the numeric ID), 3–4 screenshots (reuse the store ones), a short feature list in the same words as the store listing, and a footer with Privacy, Support and contact links. Use the app's colours and fonts and support light and dark mode. Keep it to a single page with no tracking scripts, so the "no tracking" claim stays true.
- Use the official store badges from Google and Apple's marketing pages and follow their usage rules. Don't redraw them.
- **Privacy**: move or copy the existing policy (for example `store_listing/privacy-policy.html`) to `privacy/index.html`, so there's only **one** source. If the policy lives elsewhere, set up a redirect or copy step instead of two copies that drift. Check it against the code first (`flutter-privacy-policy`).
- **Support**: a contact email (from the user; never invent one), a short FAQ (backup and restore, deleting data, moving to a new phone), and the app version range it covers.
- Add basic meta tags: `<title>`, `description`, `og:title`, `og:image` (the feature graphic works), `viewport`, and a favicon from the app icon.

## 4. Deep link files (if needed)

See `flutter-deep-links` for the content. Hosting rules:
- Serve them over HTTPS with **no redirects**. GitHub Pages redirects `http`→`https` and the apex↔`www`, so use the exact host in the app config.
- `apple-app-site-association` has no extension. Pages serves it as `application/octet-stream`. Apple's CDN accepts that, but test it (step 6).
- `.nojekyll` is required, or the `.well-known` folder isn't published.

## 5. Publish: steps for the user

1. Commit the site on a branch, and push only when the user asks.
2. Repository → Settings → Pages: Source "Deploy from a branch", `main` / `/docs`.
3. Custom domain (optional): add DNS records at the registrar. For an apex domain, use A records for GitHub's Pages IPs (look up the current list in GitHub's docs). For `www`, use a CNAME to `<user>.github.io`. Then enter the domain in Pages settings, verify it under the account's Pages settings to prevent takeover, and tick **Enforce HTTPS** once the certificate is issued.
4. Update the URLs in Play Console (privacy policy), App Store Connect (privacy policy and support URLs), the in-app settings links, and the store listing file in the repository.

## 6. Verify

```bash
curl -sI https://<host>/privacy/ | head -3                                # 200, no redirect chain
curl -sI https://<host>/.well-known/assetlinks.json | grep -i 'HTTP\|content-type'
curl -s  https://<host>/.well-known/apple-app-site-association | python3 -m json.tool >/dev/null && echo AASA ok
```
Open the pages on a phone in both themes. Check that all links work, the badges go to the right listings, and the policy's "Last updated" date is correct.
