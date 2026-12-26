"""Score the 31 draft pairs with three open models, as used for the `scorers` field of data/pairs.json. Runs on a CPU.

    python scorers.py <mythos checkout>/blender/decks/draft3

Needs torch, transformers, pillow and huggingface_hub; we used torch 2.16.0 and transformers 5.27.1. Prints one line per draft.
The original run used the smaller copies shown on the vote page, so scores from the full files can differ a little."""
import json
import sys
from pathlib import Path

import torch
from huggingface_hub import hf_hub_download
from PIL import Image
from transformers import CLIPModel, CLIPProcessor

folder = Path(sys.argv[1]); pairs = json.loads((Path(__file__).parent / 'data/pairs.json').read_text())
names = [f"{p['monster']}_{d}" for p in pairs for d in p['drafts']]


def picture(name):
    i = Image.open(folder / f'{name}.webp').convert('RGBA'); i = i.crop(i.getbbox()); s = max(i.size); c = Image.new('RGB', (s, s), (147, 155, 168))
    c.paste(i, ((s - i.width) // 2, (s - i.height) // 2), i); return c.resize((448, 448), Image.LANCZOS)


def features(model, processor, texts):
    m, p = CLIPModel.from_pretrained(model).eval(), CLIPProcessor.from_pretrained(processor); plain = lambda x: x if torch.is_tensor(x) else x.pooler_output
    with torch.no_grad():
        t = plain(m.get_text_features(**p(text=texts, return_tensors='pt', padding=True)))
        f = torch.cat([plain(m.get_image_features(**p(images=[picture(n) for n in names[k:k + 8]], return_tensors='pt'))) for k in range(0, len(names), 8)])
    return f / f.norm(dim=-1, keepdim=True), t / t.norm(dim=-1, keepdim=True)


f, t = features('yuvalkirstain/PickScore_v1', 'laion/CLIP-ViT-H-14-laion2B-s32B-b79K', ['a cool 3D monster for a trading card game']); pick = (f @ t.T)[:, 0]
f, t = features('openai/clip-vit-large-patch14', 'openai/clip-vit-large-patch14', ['a cool 3D monster', 'a boring 3D monster']); d = f @ t.T; clip = d[:, 0] - d[:, 1]
w = torch.load(hf_hub_download('camenduru/improved-aesthetic-predictor', 'sac+logos+ava1-l14-linearMSE.pth'), weights_only=True, map_location='cpu'); x = f
for k in (0, 2, 4, 6, 7): x = x @ w[f'layers.{k}.weight'].T + w[f'layers.{k}.bias']
for n, a, b, c in zip(names, pick.tolist(), clip.tolist(), x[:, 0].tolist()): print(f'{n:16} pickscore {a:.5f}  clip {b:.5f}  laion {c:.5f}')
