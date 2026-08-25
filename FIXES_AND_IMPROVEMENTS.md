# Round 3: Dark Mode Fix + Professional Feature Additions

## The dark mode bug — root cause and fix

**Symptom:** Some text disappeared when dark mode was turned on.

**Root cause:** Bootstrap's built-in components (dropdown menus, list items,
the FAQ accordion, pagination) ship with hardcoded dark text colors meant for
light backgrounds. Our custom dark-mode CSS covered cards, forms, and the
navbar — but not these specific Bootstrap components. So when the page
background turned dark, that particular text stayed dark-on-dark:

- The navbar's **Notifications** and **Account** dropdown menus (Dashboard,
  Profile, Favorites, Logout, etc.) — the most commonly hit case, since it's
  used on every page.
- The **FAQ accordion** panels.
- **Pagination** controls on list pages.
- **List items** on Notifications / Favorites / Download History pages.

**How it was found and verified:** rather than guessing, I wrote an automated
contrast-checking script that opens every page in dark mode with a real
browser and calculates the actual color-contrast ratio between each piece of
text and its background (the same method accessibility tools use). It found
34 genuinely unreadable elements before the fix — all in the categories
above — and 0 after. Screenshots confirm the dropdowns, accordion, and lists
are now fully readable.

**Fix:** added explicit dark-mode color rules for `.dropdown-item`,
`.dropdown-header`, `.list-group-item`, `.accordion-button`, `.accordion-body`,
`.page-link`, `.badge`, `.modal-content`, and the close-button (×) icon.
Also added `color-scheme: dark` so native browser widgets (dropdown popups,
scrollbars) pick up a matching dark theme automatically.

## New features added

1. **Real toast notifications** — success/error messages now appear as a
   floating, auto-dismissing card in the top-right corner with a progress
   bar, instead of a static banner pushed into the page. Matches the
   original spec's "Toast Notifications" requirement.
2. **CSV Export (Admin Dashboard → Export Data)** — one-click export of
   Subjects, Materials, or Students to CSV, useful for reports/backups.
   Matches the original spec's "Export Data" requirement.

## Verified working end-to-end (this round)
- Dark mode contrast: 0 issues across Home, Login, Register, FAQ, Feedback,
  Materials, Subjects, Branches, both Dashboards, Profile, Favorites,
  Downloads, Notifications, and the Material Upload form.
- CSV exports (Subjects/Materials/Students) download correctly with real data.
- Toast notifications trigger correctly on form success/error actions.

## How to run
```bash
pip install -r requirements.txt --break-system-packages
python manage.py migrate
python manage.py seed_demo_data
python manage.py runserver
```
Visit http://127.0.0.1:8000/

## Login details
- **Admin:** `admin` / `Admin@12345`
- **Student:** `student_demo` / `Student@12345`
