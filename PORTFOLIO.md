# Interactive portfolio

The static website lives in `docs/`. Open `docs/index.html` in a browser to preview it locally. The site uses plain HTML, CSS and JavaScript and has no external dependencies.

The published site is at https://sasmxtha.github.io/Sasmxtha/.

For a local HTTP preview, run this command from the profile folder.

```powershell
python -m http.server 8765 --directory docs
```

Then open `http://localhost:8765`.

The central canvas visual rotates and changes shape as the visitor scrolls. The motion control in the navigation pauses the animation. The site also respects the operating system's reduced-motion preference.

The original silent video is stored at `docs/media/motion-reel-original.mp4`. To regenerate it, install Pillow and PyAV, then run `python tools/render_reel.py`.

To host the site using GitHub Pages, select the `main` branch and `/docs` folder in the repository's Pages settings.
