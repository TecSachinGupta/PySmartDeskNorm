# Hardening pass record

This note replaces the earlier build-out plan with a record of the hardening work completed
in this pass.

- Kept the flat `src/` layout and the existing single `Button` class with variants.
- Made runtime theme changes refresh existing custom-painted buttons, toggles, and tooltips,
  while updating `MainWindow`'s active theme state.
- Kept packaged settings and theme JSON read-only, moved visual typography ownership to
  themes, and made the Bright palette consistently light with readable contrast.
- Included resources in wheels and added wheel-content checks to tests and CI.
- Added focused coverage for the previously untested components, theme switching, resource
  lookup outside the repository, settings persistence, and packaging.
- Isolated every test from the developer's real `QSettings` store, and built the packaging
  test's wheel from a clean copy so a stale `build/` directory cannot hide missing resources.
- Kept Python 3.13 as the minimum and added Python 3.14 to the CI test matrix.
- Corrected the license link, removed an unused empty design image, and retained
  `resources/images/image.png` as a deliberate zero-byte placeholder.

The empty copyright value in `resources/settings/default.json` remains unchanged. The
existing `AppShell` fallback displays `© <year> <app name>`; the project owner can provide
an explicit copyright value if that is the intended text.
