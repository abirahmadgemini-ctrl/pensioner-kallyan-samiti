# Local WordPress Demo Architecture (v2.0)

Native WordPress block theme (`pensioner-kallyan`) and companion plugin (`pks-demo`) built for `pensionerkallyansamiti.org`, styled after `https://www.federalretirees.ca/` with refined red and green accents inspired by the association's circular emblem.

1. **Header & Mega-Menu:** Two-tier institutional header, social icons, `EN | বাংলা` switcher, live `Accessibility (A+)` toggle, pill CTAs (`Join`, `Members`, `Contact`), rounded search bar, and a deep-navy `#00253A` primary navigation bar with 2-column dropdown panels.
2. **Homepage & Multi-Slide Hero:** 3-slide interactive native `wp:cover` hero slider (`01`, `02`, `03`), rounded photo-overlay promo card, 2-column `#D2E5EB` Featured News cards, full-bleed Membership highlight banner, deep-navy `#00253A` FAQ accordion, 3-column quick action cards, official notices list, and two-tier `#00253A` + `#96D8EB` footer.
3. **Subpage Covers & Rich Content:** Every menu item, subpage, demand (`pks_demand`), news post, notice, and profile (`pks_profile`) renders a dedicated photo cover banner and verified leaflet facts.
4. **Membership Form & Approval Workflow:** Three-step interactive form (`[pks_membership]`) with optional photo upload saves submissions as `Pending` profiles (`Pending Requests` admin screen); approving a request automatically publishes the public profile to `/members/` while keeping phone and email private.
