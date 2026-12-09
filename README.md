# NQOBILE LUSITO SERVICES

Responsive business website and installable PWA for PPE & safety supply, laundry and textile care.

## Business contact
- Phone / WhatsApp: 063 659 3136
- Address: Tukakgomu Village, Stand 357
- Website identity: NQOBILE LUSITO SERVICES

## Website features
- Responsive navigation and service information
- PPE product catalogue with search and category filters
- Indicative prices for six listed products
- Quotation list that prepares a WhatsApp request
- General enquiry form that prepares a WhatsApp message
- Laundry booking request form with preferred date, frequency, estimated volume and location
- PWA manifest, app icons, install prompt and offline fallback
- Accessible skip link, keyboard focus styling and reduced-motion support

## Important service limitations
- WhatsApp forms prepare a message; the customer must press Send in WhatsApp.
- A laundry form is a request, not a confirmed booking. Availability and pricing must be confirmed by the business.
- Product prices are indicative and must be confirmed in a written quotation.
- The public website does not currently process online payments.
- The optional FastAPI backend in `backend/` must be deployed separately before enquiry storage, admin dashboards or PayFast checkout can operate. GitHub Pages hosts static files only.

## Publish with GitHub Pages
1. Open repository Settings → Pages.
2. Select Deploy from a branch.
3. Select `main` and `/(root)`, then save.
4. Wait for the Pages deployment to complete and use the URL shown in Settings → Pages.
5. Use the exact published HTTPS URL in PWABuilder.

## Expanded PPE catalogue
The catalogue now includes additional head protection, thermal workwear, freezer socks, reflective rainwear, helmet mesh shade, working-at-heights kit options and Dromex D59 workwear. New items are listed as quote-on-request; prices and stock are not represented as confirmed by NQOBILE LUSITO SERVICES. Supplier detail links are provided where a relevant product page was identified.

## PPE product gallery
Nine customer-supplied product photos have been cropped and optimised into `assets/nls-product-sprite.webp` and mapped to the matching catalogue listings. New items remain quote-on-request; the site does not claim supplier stock or prices are confirmed.

## PWA files
- `manifest.webmanifest` — app name, display mode, icons and shortcuts.
- `service-worker.js` — app-shell cache and offline fallback.
- `offline.html` — offline information page.
- `assets/` — business logo and PWA icons.

After changing PWA assets, refresh the site and allow the new service worker to activate. If an older version remains cached, clear the site's stored data in the browser and reload.

## Backend production checklist
See `backend/README.md`. Before enabling customer data storage or payments:
- Deploy the API over HTTPS.
- Configure a persistent PostgreSQL database.
- Set a strong JWT secret and restrict CORS to the real website origin.
- Create an administrator on the server.
- Configure and sandbox-test PayFast merchant credentials.
- Add rate limiting, monitoring, backups and a published privacy notice.

Never commit passwords, API secrets, merchant keys or a production `.env` file.
