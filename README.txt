NQOBILE LUSITO SERVICES — PWA FILES

Copy the contents of this folder into the ROOT of the existing website repository.
Keep the assets/ folder and its three PNG icons.

Then:
1. Open index.html.
2. Add the contents of index-integration-snippet.html in the indicated locations.
3. Commit and push to the branch used for deployment.
4. Serve the site over HTTPS (GitHub Pages does this automatically).
5. Test in Chrome DevTools > Application > Manifest and Service Workers.
6. Test offline mode after loading the site once while online.

Important:
- The service worker intentionally does not cache API, admin, checkout, payment,
  POST, or cross-origin requests.
- Online checkout, payment, WhatsApp and booking submission need connectivity.
- The included icon is a newly drawn NLS-style placeholder, not a copy of the
  supplied original logo. Replace it with approved brand artwork if available.
