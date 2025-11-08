from __future__ import annotations

from pathlib import Path
from typing import Optional

import torch
from diffusers import StableDiffusionPipeline


class SDFrameGenerator:
    """
    Simple Stable Diffusion-based frame generator.

    - Loads the model once.
    - Generates a vertical 9:16 image for each shot.
    """

    def __init__(
        self,
        model_id: str = "runwayml/stable-diffusion-v1-5",
        device: Optional[str] = None,
        output_dir: Path | None = None,
    ) -> None:
        self.model_id = model_id
        self.device = device or ("cuda" if torch.cuda.is_available() else "cpu")
        self.output_dir = output_dir or (Path.cwd() / "outputs" / "frames")
        self.output_dir.mkdir(parents=True, exist_ok=True)

        # Load pipeline once
        self.pipe = StableDiffusionPipeline.from_pretrained(
            self.model_id,
            torch_dtype=torch.float16 if self.device == "cuda" else torch.float32,
        )
        self.pipe = self.pipe.to(self.device)

        # For slightly faster inference, disable safety checker if you want:
        # self.pipe.safety_checker = lambda images, clip_input: (images, [False] * len(images))

    def generate_frame(
        self,
        prompt: str,
        shot_id: str,
        scene_number: int,
        seed: Optional[int] = None,
        width: int = 608,
        height: int = 1080,
        num_inference_steps: int = 25,
        guidance_scale: float = 7.5,
    ) -> Path:
        """
        Generate a single vertical frame for a given shot.
        Returns the path to the saved PNG file.
        """
        if seed is None:
            seed = (hash(f"{scene_number}-{shot_id}-{prompt}") % 2**31)
        generator = torch.Generator(device=self.device).manual_seed(seed)

        full_prompt = (
            f"{prompt}, cinematic lighting, high detail, 9:16 vertical, ultra sharp, "
            f"film still, depth of field"
        )

        image = self.pipe(
            full_prompt,
            height=height,
            width=width,
            num_inference_steps=num_inference_steps,
            guidance_scale=guidance_scale,
            generator=generator,
        ).images[0]

        out_path = self.output_dir / f"scene{scene_number:02d}_{shot_id}.png"
        image.save(out_path)
        return out_path
