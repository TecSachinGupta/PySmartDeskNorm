# Theming

The app's visual tokens live in `src/resources/themes/*.json`. All three themes share the
same nested schema so a palette change cannot silently remove a token.

## Token schema and ownership

- `colors` contains semantic foreground, background, surface, accent, and state colors.
- `spacing` defines the `xs`/`sm`/`md`/`lg`/`xl` scale in pixels.
- `typography` owns visual font family and size tokens.
- `radius` defines the `sm`/`md`/`lg`/`xl` corner-radius scale.
- `controls` defines shared control dimensions.

`resources/settings/default.json` owns application metadata and window layout settings.
Theme typography is the only visual typography configuration; settings JSON does not
duplicate it. The JSON files are packaged read-only defaults. User preferences are stored
through `QSettings` in `SettingsService`, not written back to those packaged files.

The `bright` theme is consistently light: its app background, page, chrome, and card
surfaces are light rather than mixing dark chrome with light content. Its primary and
secondary text meet a 4.5:1 contrast ratio against those surfaces, and its active text
meets that ratio against both accent tokens. The color-contrast test guards these pairs.

## Applying and switching themes

`Themes.apply(app)` builds the application stylesheet from the current token file. On a
runtime selection, `SettingsController` applies the stylesheet and calls the owning
`MainWindow` to update its `theme_name`, `theme`, and merged settings. The shell then
refreshes custom controls and recolors the title bar and sidebar icons; existing
`Tooltip` instances are refreshed with their parent buttons. No restart or global
event bus is needed.

`Button` keeps its single class/variant API: pass `variant="primary"` and
`themeColors=settings["colors"]`. `Button.apply_theme(colors)`,
`AnimatedToggle.apply_theme(colors)`, and `Tooltip.apply_theme(colors)` re-resolve their
painted or inline-styled colors after a theme switch. Explicit per-widget color overrides
remain in effect.

State-dependent QSS styling (such as the active sidebar item) uses a dynamic property and
an attribute selector:

```python
self.setProperty("active", self.active)
self.style().unpolish(self)
self.style().polish(self)
```

```css
QPushButton#sidebarItem[active="true"] {
    background-color: <surfaceColor>;
    border-left: 3px solid <accentColor>;
}
```

## Adding a theme

1. Copy `resources/themes/default.json` to `resources/themes/<name>.json`.
2. Update `theme_name` and the `colors` values. Keep the same keys in every theme file.
3. Preserve adequate foreground/background contrast for text and controls.

`SettingsController.available_themes()` discovers files matching
`resources/themes/*.json`, so the new theme appears in the Settings picker automatically.

`resources/images/image.png` is a deliberate zero-byte placeholder retained for future
image assets; it is packaged, but it is not a renderable image.
