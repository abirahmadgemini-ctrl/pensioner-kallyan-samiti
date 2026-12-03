# Pensioners Welfare Association, Bangladesh (পেনশনার কল্যাণ সমিতি, বাংলাদেশ)

Custom WordPress block theme (`pensioner-kallyan`) and companion plugin (`pks-demo`) built for `pensionerkallyansamiti.org`, modeled on institutional retiree-association architecture with subtle red and green accents from the association emblem.

## Key Features (v2.0)

- **Reference-Matched Header & Mega-Menu:** Two-tier header with social links, `EN | বাংলা` switcher, live `Accessibility (A+)` toggle, pill CTAs (`Join`, `Members`, `Contact`), rounded search bar, and a deep-navy `#00253A` primary navigation bar with multi-column dropdown panels.
- **Multi-Slide Hero Cover & Subpage Covers:** Interactive 3-slide native `wp:cover` hero carousel on the homepage (`01`, `02`, `03` controls) plus topic-matched photo cover banners on every page, menu route, demand, news post, notice, and member profile.
- **Membership Application & Admin Approval Workflow:** Three-step interactive form (`[pks_membership]`) with optional photo upload. Submissions save in WordPress as `Pending` profiles (`Member Profiles → Pending Requests`); one-click **Approve & Publish** automatically publishes the public member card to `/members/` while keeping phone and email private in the backend.
- **Editable Everything in WordPress:** Navigation menu, header, footer, Global Styles (`theme.json`), Block Patterns (`Hero Slider`, `Subpage Cover`, `Promo Banner`, `CTA Trio`, `FAQ Band`), 10 Demands (`pks_demand`), News & Notices (`post`), Committee & Members (`pks_profile` + `pks_member_group` taxonomy), and Membership Form Labels (`Settings → Membership form`).

## Install on WordPress / Hostinger Staging

1. Upload and activate `packages/pensioner-kallyan.zip` under **Appearance → Themes → Add New → Upload Theme**.
2. Upload and activate `packages/pks-demo.zip` under **Plugins → Add New → Upload Plugin**.
3. Open **Tools → Pensioners Welfare Demo** and click **Install Demo Content** (or **Re-install / Refresh Demo Content**).
4. Review submitted applications under **Committee profiles / সদস্য পরিচিতি → Pending Requests** and click **Approve & Publish** to add members to `/members/`.

## Local Preview (WordPress Playground)

Run from the `Website` folder:

```powershell
./start-local.ps1 -Port 9414
```

Then run `python verify-local.py http://127.0.0.1:9414/` to verify ZIP integrity, rendered routes, images, and admin endpoints.
