# Updating Jay’s profile

The public overview is generated from the files in this directory. The SVGs include their own images and fonts so GitHub can display them directly.

## Add a project

1. Save a screenshot of the public interface in `profile/media/` as a WebP image.
2. Add an entry to `profile/projects.json`. Include the destination visitors can open, a short summary, project notes, the tools used, and three steps a visitor can take.
3. Run `python -B profile/render.py` from the repository root with Python 3.10 or newer.
4. Review the README and the corresponding mobile and desktop artwork in `assets/studio/`. Commit the catalogue entry, screenshot, README, and generated graphics together.

The catalogue order controls the gallery and jump index. The Repositories button opens the current public repository list.

## Refresh the activity panel

Run `python -B profile/render.py --refresh-activity` to retrieve the public calendar from GitHub. The panel shows the date of the snapshot. A failed or incomplete calendar response preserves the previous snapshot.

The artwork uses Instrument Serif. Its license is included with the font files in `profile/media/`.
