import hashlib
import html
import re
import shutil
import time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from tempfile import TemporaryDirectory
from urllib.error import URLError
from urllib.parse import unquote, urljoin, urlsplit
from urllib.request import Request, urlopen

from demo_services import adapt_services
from site_assets import asset_paths

PROJECT = Path(__file__).resolve().parents[1]
ORIGIN = "https://why.zero.university/"
PAGES_URL = "https://serj20001.github.io/why-zero-university/"
SCRIPT = "assets/main-BYq3OzcY.js"
HAND_TEXTURE = "assets/textures/matcap-hand.webp"
STYLESHEET = "assets/main-yeWZtezw.css"
BUNDLE_SHA256 = "8139b9f4b69b5379b6799f7092c315c81ff85a06d0f7c14df7c673ae62d3db51"
FONT_FAMILIES = ("caveat", "googlesanscode", "googlesansflex", "inter", "newsreader")
BROWSER = (
    "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 "
    "(KHTML, like Gecko) Chrome/132.0.0.0 Safari/537.36"
)
POLICY = (
    "default-src 'self'; script-src 'self' blob: 'unsafe-eval'; "
    "style-src 'self' 'unsafe-inline'; font-src 'self' data:; "
    "img-src 'self' data: blob:; media-src 'self' data: blob:; "
    "connect-src 'self' blob: data:; worker-src 'self' blob:; "
    "base-uri 'self'; form-action 'none'; object-src 'none'"
)


def download(url: str) -> bytes:
    cached = PROJECT / ".cache" / hashlib.sha256(url.encode()).hexdigest()
    if cached.is_file():
        return cached.read_bytes()
    request = Request(url, headers={"User-Agent": BROWSER})
    for attempt in range(3):
        try:
            with urlopen(request, timeout=60) as response:
                data = response.read()
                if response.status != 200 or not data:
                    raise ValueError(f"Incomplete download: {url}")
                if url != ORIGIN and data.lstrip().lower().startswith(
                    (b"<!doctype html", b"<html")
                ):
                    raise ValueError(
                        f"Received an HTML page instead of an asset: {url}"
                    )
            break
        except (URLError, TimeoutError):
            if attempt == 2:
                raise
            time.sleep(2**attempt)
    cached.parent.mkdir(exist_ok=True)
    partial = cached.with_suffix(".part")
    partial.write_bytes(data)
    partial.replace(cached)
    return data


def write_text(directory: Path, name: str, content: str) -> None:
    path = directory / name
    path.parent.mkdir(exist_ok=True, parents=True)
    path.write_text(content, encoding="utf-8")


def copy_asset(directory: Path, name: str, url: str) -> None:
    path = directory / unquote(name)
    path.parent.mkdir(exist_ok=True, parents=True)
    path.write_bytes(download(url))


def local_fonts(directory: Path, stylesheet_url: str) -> None:
    css = download(stylesheet_url).decode()
    urls = sorted(set(re.findall(r"url\((https://fonts\.gstatic\.com/[^)]+)\)", css)))
    if not urls:
        raise ValueError("Google Fonts returned no font files")
    sources = {}
    for url in urls:
        parts = urlsplit(url).path.split("/")
        relative = f"{parts[2]}/{parts[-1]}"
        css = css.replace(url, relative)
        sources[f"assets/fonts/google/{relative}"] = url
    for family in FONT_FAMILIES:
        sources[f"assets/fonts/google/{family}/OFL.txt"] = (
            f"https://raw.githubusercontent.com/google/fonts/main/ofl/{family}/OFL.txt"
        )
    with ThreadPoolExecutor(max_workers=8) as pool:
        list(pool.map(lambda item: copy_asset(directory, *item), sources.items()))
    write_text(directory, "assets/fonts/google/fonts.css", css)


def local_html(source: str) -> str:
    source = re.sub(
        r"<script\b(?![^>]*type=\"module\")[^>]*>.*?</script>",
        "",
        source,
        flags=re.DOTALL,
    )
    source = re.sub(
        r'\s*<link\b[^>]*rel="(?:preconnect|dns-prefetch)"[^>]*>', "", source
    )
    source = re.sub(
        r'href="https://fonts\.googleapis\.com/css2[^"]+"',
        'href="./assets/fonts/google/fonts.css"',
        source,
    )
    source = source.replace('="/assets/', '="./assets/')
    source = source.replace(f'content="{ORIGIN}', f'content="{PAGES_URL}')
    source = source.replace(
        '<meta name="theme-color"',
        '<meta name="robots" content="noindex" />\n    <meta name="theme-color"',
    )
    source = source.replace(
        '<meta charset="UTF-8" />',
        f'<meta charset="UTF-8" />\n    <meta http-equiv="Content-Security-Policy" content="{POLICY}" />',
    )
    return source


def local_script(source: str) -> str:
    source = source.replace(
        "gl_FragColor.rgb += vec3(0.773, 1.0, 0.796) * pulse * uRippleIntensity;",
        "gl_FragColor.rgb += vec3(0.64, 0.79, 1.0) * pulse * uRippleIntensity;",
    )
    for name in ("Sb", "Sg", "Lw"):
        source = source.replace(name + "=`/`", name + "=`./`")
    for name in ("Dv", "LO"):
        source = source.replace(name + "(`/`)", name + "(`./`)")
    source = source.replace("return`/`+e", "return`./`+e")
    source = re.sub(r'([`"])/(assets|vendor)/', r"\1./\2/", source)
    source = source.replace(f"href:`{ORIGIN}`", "href:`./`")
    source = source.replace(
        "pe.get(e).currentProgram.isReady()&&r.delete(e)",
        "const program=pe.get(e).currentProgram;"
        "if(!program?.program||program.isReady())r.delete(e)",
    )
    return adapt_services(source)


def version_modules(directory: Path, page: str) -> str:
    modules = sorted((directory / "assets").glob("*.js"))
    fingerprint = hashlib.sha256()
    for module in modules:
        fingerprint.update(module.read_bytes())
    version = "?v=" + fingerprint.hexdigest()[:12]
    for module in modules:
        source = module.read_text(encoding="utf-8")
        for dependency in modules:
            for quote in ('"', "'", "`"):
                path = f"./{dependency.name}"
                source = source.replace(
                    quote + path + quote, quote + path + version + quote
                )
        module.write_text(source, encoding="utf-8")
    return page.replace(f'./{SCRIPT}"', f'./{SCRIPT}{version}"')


def build() -> None:
    page = download(ORIGIN).decode()
    bundle = download(urljoin(ORIGIN, SCRIPT))
    if SCRIPT not in page or hashlib.sha256(bundle).hexdigest() != BUNDLE_SHA256:
        raise ValueError(
            "The upstream release has changed. Review the snapshot adapter before updating."
        )
    script = bundle.decode()
    css = download(urljoin(ORIGIN, STYLESHEET)).decode()
    fonts = re.search(r'href="(https://fonts\.googleapis\.com/css2[^"]+)"', page)
    if not fonts:
        raise ValueError("The upstream font stylesheet is missing")
    files = sorted(asset_paths(script, css, page) - {SCRIPT, STYLESHEET, HAND_TEXTURE})
    with TemporaryDirectory(dir=PROJECT) as staging:
        directory = Path(staging)
        with ThreadPoolExecutor(max_workers=8) as pool:
            list(
                pool.map(
                    lambda name: copy_asset(directory, name, urljoin(ORIGIN, name)),
                    files,
                )
            )
        local_fonts(directory, html.unescape(fonts[1]))
        hand = (PROJECT / "art" / "blue-hand.webp").read_bytes()
        texture = directory / HAND_TEXTURE
        texture.write_bytes(hand)
        texture_version = hashlib.sha256(hand).hexdigest()[:12]
        script = local_script(script).replace(
            HAND_TEXTURE, f"{HAND_TEXTURE}?v={texture_version}"
        )
        write_text(directory, SCRIPT, script)
        write_text(directory, STYLESHEET, css.replace("url(/assets/", "url(./"))
        write_text(
            directory, "index.html", version_modules(directory, local_html(page))
        )
        (directory / ".nojekyll").touch()
        shutil.copytree(directory, PROJECT / "docs", dirs_exist_ok=True)
    print(f"Built {PROJECT / 'docs'}")


if __name__ == "__main__":
    build()
