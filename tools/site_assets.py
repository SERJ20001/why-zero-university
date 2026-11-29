import re


def asset_paths(bundle: str, stylesheet: str, html: str) -> set[str]:
    static_paths = re.compile(
        r"\bassets/(?:[\w.%+-]+/)*[\w%+-][\w.%+-]*"
        r"\.(?:js|css|glb|gltf|ktx2|webp|png|jpe?g|svg|mp4|mp3|otf|woff2?|wasm)\b"
    )
    paths = set(static_paths.findall(f"{bundle}\n{stylesheet}\n{html}"))
    chunks = re.findall(r"""import\(\s*[`'"]\./([^/`'"]+\.js)[`'"]\s*\)""", bundle)
    paths.update(f"assets/{chunk}" for chunk in chunks)

    for company, clip in re.findall(r"logo:`([\w-]+)`,video:`([^/\s`]+\.mp4)`", bundle):
        paths.add(f"assets/logos/companies/{company}.webp")
        paths.add(f"assets/videos/{clip}")
    for tools in re.findall(r"tools:\[([^\]]+)\]", bundle):
        paths.update(
            f"assets/logos/tools/{tool}.svg"
            for tool in re.findall(r"`([\w-]+)`", tools)
        )

    animal_list = re.search(r"assets/origami/\$\{([\w$]+)\[", bundle)
    if animal_list:
        declaration = rf"{re.escape(animal_list[1])}=\[([^\]]+)\]"
        animals = re.search(declaration, bundle)
        if animals:
            for animal in re.findall(r"`([\w-]+)`", animals[1]):
                paths.add(f"assets/origami/{animal}.glb")
                paths.add(f"assets/origami/ao/{animal}.webp")

    star_resolutions = re.search(
        r"assets/videos/star_animation_\$\{[^}]+\?(\d+):(\d+)\}\.mp4", bundle
    )
    if star_resolutions:
        paths.update(
            f"assets/videos/star_animation_{size}.mp4"
            for size in star_resolutions.groups()
        )

    decoders = re.findall(r"`(draco_[\w.]+\.(?:js|wasm))`", bundle)
    transcoders = re.findall(r"`(basis_[\w.]+\.(?:js|wasm))`", bundle)
    paths.update(f"vendor/draco/{name}" for name in decoders)
    paths.update(f"vendor/basis/{name}" for name in transcoders)
    return paths
