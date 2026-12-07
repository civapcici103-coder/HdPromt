import os
import time
import base64
import uuid
import requests
from rich.console import Console
from rich.progress import Progress, SpinnerColumn, TextColumn, BarColumn, TimeElapsedColumn
from rich.panel import Panel

console = Console()

BRAND = "SkaytexImage"
TG = "tgk: @anlakv"

def translate_to_english(text):
    try:
        url = "https://translate.googleapis.com/translate_a/single"
        params = {"client": "gtx", "sl": "auto", "tl": "en", "dt": "t", "q": text}
        res = requests.get(url, params=params, timeout=10)
        if res.status_code == 200:
            data = res.json()
            return "".join([sentence[0] for sentence in data[0] if sentence[0]])
    except Exception:
        pass
    return text

def build_prompts(user_prompt):
    en = translate_to_english(user_prompt)
    pos = (
        f"{en}, masterpiece, best quality, ultra-detailed, sharp focus, "
        "8k resolution, photorealistic, intricate details, perfect lighting, "
        "high dynamic range, professional photography, cinematic composition"
    )
    neg = (
        "ugly, blurry, low quality, deformed, mutated, extra limbs, bad anatomy, "
        "watermark, text, signature, worst quality, jpeg artifacts, disfigured, "
        "lowres, bad hands, missing fingers, cropped"
    )
    return pos, neg

def get_providers(pos, neg):
    providers = []

    pol_top = ["flux-pro", "gptimage-large", "seedream-pro", "ideogram", "imagen", "qwen-image", "grok-imagine", "nanobanana-pro", "flux-realism", "flux"]
    pol_res_top = [(1440, 1440), (1280, 720), (1024, 1024), (768, 1024), (1024, 768), (1280, 1280), (1600, 900), (900, 1600)]
    for m in pol_top:
        for w, h in pol_res_top:
            e = requests.utils.quote(pos)
            n = requests.utils.quote(neg)
            url = (
                f"https://image.pollinations.ai/prompt/{e}"
                f"?model={m}&width={w}&height={h}&enhance=true&nologo=true"
                f"&negative_prompt={n}&safe=false"
            )
            providers.append((f"Pollinations/{m}/{w}x{h}", url, "GET", {}, {}))

    pol_mid = ["flux-anime", "flux-3d", "turbo", "stable-diffusion", "kontext", "sdxl", "playground-v2", "dreamshaper", "realistic-vision", "anime", "pixel-art", "cyberpunk", "fantasy", "portrait", "landscape", "3d-render", "zimage", "any-dark", "gptimage", "nanobanana", "seedream", "klein"]
    pol_res_mid = [(1024, 1024), (768, 768), (512, 512), (1024, 768), (768, 1024), (1280, 720), (720, 1280)]
    for m in pol_mid:
        for w, h in pol_res_mid:
            e = requests.utils.quote(pos)
            n = requests.utils.quote(neg)
            url = (
                f"https://image.pollinations.ai/prompt/{e}"
                f"?model={m}&width={w}&height={h}&nologo=true&negative_prompt={n}"
            )
            providers.append((f"Pollinations/{m}/{w}x{h}", url, "GET", {}, {}))

    hf_models = [
        "black-forest-labs/FLUX.1-pro", "black-forest-labs/FLUX.1-dev",
        "black-forest-labs/FLUX.1-schnell", "stabilityai/stable-diffusion-xl-base-1.0",
        "stabilityai/stable-diffusion-3.5-large", "stabilityai/stable-diffusion-3.5-medium",
        "Qwen/Qwen-Image", "Qwen/Qwen-Image-Edit", "Kwai-Kolors/Kolors",
        "Tencent-Hunyuan/HunyuanDiT", "amused/amused-512", "frankjoshua/flux",
        "SG161222/Realistic_Vision_V6.0_B1_noVAE", "digiplay/AbsoluteReality_v1.8.1",
        "Lykon/dreamshaper-xl-1-0", "RunDiffusion/Juggernaut-XL-v9",
        "Corcelio/mobius", "ehristoforu/dalle-3-xl-v2"
    ]
    for m in hf_models:
        url = f"https://api-inference.huggingface.co/models/{m}"
        headers = {"Content-Type": "application/json"}
        data = {"inputs": pos, "parameters": {"negative_prompt": neg}}
        providers.append((f"HuggingFace/{m.split('/')[-1]}", url, "POST", headers, data))

    cf_models = [
        "@cf/black-forest-labs/flux-1-schnell",
        "@cf/stabilityai/stable-diffusion-xl-base-1.0",
        "@cf/bytedance/stable-diffusion-xl-lightning",
        "@cf/lykon/dreamshaper-8-lcm",
        "@cf/leonardo/lucid-origin",
        "@cf/leonardo/phoenix-1.0",
        "@cf/black-forest-labs/flux-2-klein-4b",
        "@cf/black-forest-labs/flux-2-klein-9b",
        "@cf/black-forest-labs/flux-2-dev"
    ]
    for m in cf_models:
        url = f"https://api.cloudflare.com/client/v4/accounts/public/ai/run/{m}"
        headers = {"Content-Type": "application/json"}
        data = {"prompt": pos}
        providers.append((f"Cloudflare/{m.split('/')[-1]}", url, "POST", headers, data))

    horde_models = [
        "Flux.1-Schnell fp8 (Compact)", "Flux.1-Dev", "stable_diffusion", "SDXL 1.0",
        "DreamShaper", "Realistic Vision", "Deliberate", "Juggernaut XL", "Anything V5",
        "CyberRealistic", "epiCPhotoGasm", "AbsoluteReality", "majicMIX realistic",
        "ICBINP", "Experience", "Pixel Art", "Anime Pastel Dream", "Dungeons and Diffusion",
        "Sana", "Playground v2.5", "PixArt-Sigma", "Kolors", "HunyuanDiT"
    ]
    for m in horde_models:
        for w, h in [(1024, 1024), (768, 768), (512, 512)]:
            url = "https://aihorde.net/api/v2/generate/async"
            headers = {"apikey": "0000000000", "Content-Type": "application/json"}
            data = {
                "prompt": pos,
                "params": {"width": w, "height": h, "steps": 30, "cfg_scale": 7.5, "negative_prompt": neg},
                "models": [m],
                "nsfw": False
            }
            providers.append((f"AIHorde/{m}/{w}x{h}", url, "POST", headers, data))

    hf_spaces = [
        "black-forest-labs/FLUX.1-dev",
        "black-forest-labs/FLUX.1-Kontext-Dev",
        "stabilityai/stable-diffusion-3-5-large",
        "voodoohop/flux-1-schnell",
        "diffusers/unofficial-SDXL-Turbo-i2i-t2i",
        "gokaygokay/kolorsplusplus",
        "artgan/diffusion-api",
        "GlyphByT5/Glyph-SDXL-v2",
        "baxin/image-gen-mcp",
        "shukdevdatta123/ImageGenerator",
        "OpenImageGen/OpenImageGen"
    ]
    for space in hf_spaces:
        url = f"https://{space.replace('/', '-')}.hf.space/gradio_api/call/predict"
        headers = {"Content-Type": "application/json"}
        data = {"data": [pos, neg, 1024, 1024, 30, 7.5]}
        providers.append((f"HF-Space/{space.split('/')[-1]}", url, "POST", headers, data))

    for ar in ["1:1", "16:9", "9:16", "4:3", "3:4"]:
        anon = f"anon-{uuid.uuid4().hex}"
        providers.append((
            f"Veida/Anon-{ar}",
            "https://api.veida.ai/v1/generate",
            "POST",
            {"Content-Type": "application/json", "x-anon-id": anon},
            {"prompt": pos, "aspect_ratio": ar, "quality": "hd"}
        ))

    for ar in ["1:1", "16:9", "9:16", "4:3"]:
        anon = f"anon-{uuid.uuid4().hex}"
        providers.append((
            f"Kavel/Anon-{ar}",
            "https://www.kavel.ai/api/ai/generate",
            "POST",
            {"Content-Type": "application/json", "x-anon-id": anon},
            {"provider": "kie", "mediaType": "image", "model": "kavel-image-v1",
             "scene": "text-to-image", "prompt": pos, "options": {"aspect_ratio": ar}}
        ))

    for m in ["magic", "flux", "sdxl"]:
        providers.append((
            f"SubNP/{m}",
            "https://t2i.mcpcore.xyz/generate",
            "POST",
            {"Content-Type": "application/json"},
            {"prompt": pos, "model": m, "negative_prompt": neg}
        ))

    ip_models = ["flux", "sdxl", "gpt-image", "seedream", "qwen-image", "zimage"]
    for m in ip_models:
        providers.append((
            f"InferencePort/{m}",
            "https://inferenceport.ai/v1/images/generations",
            "POST",
            {"Content-Type": "application/json", "Authorization": "Bearer free"},
            {"model": m, "prompt": pos, "negative_prompt": neg, "n": 1, "size": "1024x1024"}
        ))

    providers.append((
        "Puter/Flux-Dev",
        "https://api.puter.com/v1/ai/image",
        "POST",
        {"Content-Type": "application/json"},
        {"prompt": pos, "model": "flux-2-dev:free", "negative_prompt": neg}
    ))

    providers.append((
        "Pixazo/Flux-Schnell",
        "https://api.pixazo.ai/v1/text2img",
        "POST",
        {"Content-Type": "application/json"},
        {"prompt": pos, "model": "flux-schnell"}
    ))

    providers.append((
        "Perchance/Anon",
        "https://image-generation.perchance.org/generate",
        "POST",
        {"Content-Type": "application/json"},
        {"prompt": pos, "negative_prompt": neg, "shape": "square"}
    ))

    providers.append((
        "Perchance/HF-Proxy",
        "https://samantha-cl-gimmy-lab.hf.space/v1/images/generations",
        "POST",
        {"Content-Type": "application/json", "Authorization": "Bearer lab-test-2026"},
        {"prompt": pos, "n": 1, "size": "1024x1024"}
    ))

    providers.append((
        "OVHcloud/SDXL",
        "https://stable-diffusion-xl.endpoints.ovh.com/v1/images/generations",
        "POST",
        {"Content-Type": "application/json"},
        {"prompt": pos, "n": 1, "size": "1024x1024"}
    ))

    providers.append((
        "OVHcloud/SDXL-Anon",
        "https://sdxl.endpoints.ovh.com/v1/images/generations",
        "POST",
        {"Content-Type": "application/json"},
        {"prompt": pos, "n": 1, "size": "1024x1024"}
    ))

    providers.append((
        "NagaAI/SDXL-Free",
        "https://api.naga.ac/v1/images/generations",
        "POST",
        {"Content-Type": "application/json"},
        {"model": "sdxl:free", "prompt": pos, "size": "1024x1024", "n": 1}
    ))

    together_models = ["FLUX.1-schnell-Free", "FLUX.1-schnell", "SDXL"]
    for m in together_models:
        providers.append((
            f"TogetherAI/{m}",
            "https://api.together.xyz/v1/images/generations",
            "POST",
            {"Content-Type": "application/json", "Authorization": "Bearer free"},
            {"model": m, "prompt": pos, "n": 1, "size": "1024x1024"}
        ))

    deepinfra_models = ["bria/fibo_edit", "stabilityai/sdxl-turbo", "black-forest-labs/FLUX.1-schnell"]
    for m in deepinfra_models:
        providers.append((
            f"DeepInfra/{m.split('/')[-1]}",
            "https://api.deepinfra.com/v1/inference",
            "POST",
            {"Content-Type": "application/json"},
            {"model": m, "prompt": pos}
        ))

    prodia_models = ["v1", "v2", "v3", "sd_xl_base_1.0.safetensors", "dreamshaper_8.safetensors"]
    for m in prodia_models:
        providers.append((
            f"Prodia/{m}",
            "https://api.prodia.com/v1/job",
            "POST",
            {"Content-Type": "application/json"},
            {"prompt": pos, "model": m, "negative_prompt": neg}
        ))

    return providers

def generate_image():
    console.print(Panel.fit(
        f"[bold cyan]{BRAND}[/bold cyan]\n"
        f"[dim]{TG}[/dim]\n\n"
        "[white]Введи промпт или 'exit' для выхода[/white]",
        border_style="cyan"
    ))

    user_prompt = console.input("[bold yellow]Промпт: [/bold yellow]").strip()
    if user_prompt.lower() in ("exit", "quit", "выход"):
        return False
    if not user_prompt:
        return True

    with console.status(f"[bold green]{BRAND}: Подготовка промпта...[/bold green]"):
        pos, neg = build_prompts(user_prompt)
        time.sleep(0.3)

    providers = get_providers(pos, neg)
    total = len(providers)

    with Progress(
        SpinnerColumn(),
        TextColumn("[progress.description]{task.description}"),
        BarColumn(),
        TimeElapsedColumn(),
        console=console,
        transient=False,
    ) as progress:
        task = progress.add_task(f"[cyan]{BRAND}: Перебор {total} конфигураций...", total=total)

        for i, (name, url, method, headers, data) in enumerate(providers, 1):
            progress.update(task, description=f"[bold magenta]{BRAND} | {i}/{total}: {name}[/bold magenta]")

            try:
                if method == "GET":
                    r = requests.get(url, headers=headers, params=data, timeout=45)
                else:
                    r = requests.post(url, headers=headers, json=data, timeout=45)

                if r.status_code == 200:
                    img_bytes = None
                    ct = r.headers.get("Content-Type", "")

                    if "application/json" in ct:
                        j = r.json()

                        if "id" in j and name.startswith("AIHorde"):
                            jid = j["id"]
                            for _ in range(3):
                                time.sleep(2)
                                c = requests.get(f"https://aihorde.net/api/v2/generate/check/{jid}", timeout=10).json()
                                if c.get("done"):
                                    res = requests.get(f"https://aihorde.net/api/v2/generate/status/{jid}", timeout=10).json()
                                    img_url = res["generations"][0]["img"]
                                    img_bytes = requests.get(img_url, timeout=30).content
                                    break
                            if not img_bytes:
                                raise Exception("queue")

                        if not img_bytes:
                            img_data = j.get("image") or j.get("url") or j.get("data")
                            if isinstance(img_data, str):
                                if img_data.startswith("http"):
                                    img_bytes = requests.get(img_data, timeout=30).content
                                elif len(img_data) > 1000:
                                    img_bytes = base64.b64decode(img_data)
                            elif isinstance(img_data, list) and len(img_data) > 0:
                                it = img_data[0]
                                if isinstance(it, dict):
                                    u = it.get("url") or it.get("b64_json")
                                    if u:
                                        if u.startswith("http"):
                                            img_bytes = requests.get(u, timeout=30).content
                                        else:
                                            img_bytes = base64.b64decode(u)
                    else:
                        if len(r.content) > 1000:
                            img_bytes = r.content

                    if img_bytes and len(img_bytes) > 5000:
                        os.makedirs("image", exist_ok=True)
                        ts = time.strftime("%Y%m%d_%H%M%S")
                        fn = f"image/{BRAND}_{ts}.png"
                        with open(fn, "wb") as f:
                            f.write(img_bytes)

                        progress.update(task, completed=total)
                        console.print(Panel(
                            f"[bold green]{BRAND}: Успешно сгенерировано[/bold green]\n\n"
                            f"[white]Промпт:[/white] [italic]{user_prompt}[/italic]\n"
                            f"[white]Сервис:[/white] [bold cyan]{name}[/bold cyan]\n"
                            f"[white]Файл:[/white] [bold cyan]{fn}[/bold cyan]\n\n"
                            f"[dim]{TG}[/dim]",
                            border_style="green"
                        ))
                        return True
                else:
                    raise Exception(f"HTTP {r.status_code}")

            except Exception:
                pass

            progress.advance(task)

        console.print(Panel(
            f"[bold red]{BRAND}: Все {total} конфигураций недоступны[/bold red]\n"
            f"[yellow]Серверы перегружены или исчерпаны лимиты. Повтори запрос позже.[/yellow]\n\n"
            f"[dim]{TG}[/dim]",
            border_style="red"
        ))
    return True

if __name__ == "__main__":
    while True:
        if not generate_image():
            break
        console.print(f"\n[dim]Нажми Enter для нового промпта или введи 'exit' для выхода[/dim]")
        if console.input().strip().lower() in ("exit", "quit", "выход"):
            break
