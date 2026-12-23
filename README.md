# Bhavi Cakes

A static portfolio and custom-order site for Bhavi Cakes, a homemade cake business. It is built with [Vite](https://vitejs.dev/) so it can be hosted on GitHub Pages with no server.

Put original cake photos in category folders at the project root. JPG, JPEG, PNG, and WebP files are compressed into `public/photos`; those folders provide gallery filters and the moving category strip. Originals stay on your computer and are listed in `.gitignore`.

The root `categories/` folder is for one cover image per category. These images automatically become the horizontally scrollable category carousel; add or remove image files there to update it. Cover images in this folder are included when the site is deployed.
Cover categories without matching gallery photos also appear in the gallery using their cover image.

## Preview on your computer

You need Node.js 20 or newer.

```bash
npm install
npm run dev
```

Open the address Vite prints, usually `http://localhost:5173`.

## Before you publish

Almost every business detail lives in one file: `src/site.js`.

| What to change | Where |
| --- | --- |
| WhatsApp number, phone, email, hours | `src/site.js` |
| Instagram and Facebook links | `src/site.js` |
| Map pin | `mapQuery` in `src/site.js`, for example `"Andheri West, Mumbai"` |
| Logo | Put `logo.png` in `public/`, then set `logo: "logo.png"` |
| Reviews | `src/content.js` — the quotes there are samples |
| About story, journey, category wording | `index.html` |
| Tagline already used on the site | Made with love, shared with joy. |

WhatsApp number format is country code plus the number, digits only: `9198XXXXXXXX`. Until that field is filled in, the WhatsApp buttons stay visible and explain that the number still needs to be added.

The sample reviews in `src/content.js` should be swapped for real customer words before the site goes live. A review can include a photo by setting `photo` to a path such as `"photos/lg/your-file.jpg"`.

## Show approved customer reviews

1. Create a Firebase project, register a web app, and create a Cloud Firestore database.
2. Deploy `firestore.rules` and `firestore.indexes.json` from this project. With the Firebase CLI installed and the project selected, run `firebase deploy --only firestore:rules,firestore:indexes`.
3. Copy `.env.example` to `.env.local` and fill in the web app's API key and project ID.
4. For GitHub Pages, add those same values as repository Actions variables named `VITE_FIREBASE_API_KEY` and `VITE_FIREBASE_PROJECT_ID` under **Settings → Secrets and variables → Actions → Variables**.
5. Add approved testimonials in Firestore with `status` set to `approved`; only approved reviews appear publicly. The feedback form opens a prefilled WhatsApp message, which the customer can review and send directly to the bakery.

## Add or refresh cake photos

1. Put new JPG, JPEG, PNG, or WebP photos in the matching category folder at the project root.
2. Optionally add an entry to `META` inside `scripts/optimize_photos.py` to give a photo a descriptive title and alt text. Its folder determines its category.
3. Run:

```bash
npm run photos
```

That rewrites the web-sized images and `src/gallery.js`.

## Build

```bash
npm run build
npm run preview
```

The finished site is the `dist` folder.

`vite.config.js` uses `base: "./"`, so asset paths stay relative. That works for a project site (`https://username.github.io/repository-name/`) and for a user site (`https://username.github.io/`).

## Deploy on GitHub Pages

The workflow in `.github/workflows/deploy.yml` builds the site and publishes it with GitHub Actions.

1. Create a GitHub repository and push this project to `main` (or `master`).
2. In the repository, open **Settings → Pages**.
3. Under **Build and deployment**, set **Source** to **GitHub Actions**.
4. Push to `main`. The **Deploy to GitHub Pages** action runs on its own.
5. When it finishes, the site URL appears in the action summary and under **Settings → Pages**.

Do not upload the original phone photos. They are large, and `.gitignore` already keeps them out of Git. The compressed copies in `public/photos` are the ones the website needs.

If the repository name changes and you would rather pin an absolute base path, set `base` in `vite.config.js` to `"/your-repository-name/"` and build again.
