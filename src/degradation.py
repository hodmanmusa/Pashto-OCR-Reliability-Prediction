"""
Image degradation module.

Simulates real-world document quality problems for the
Pashto OCR Reliability Prediction and Human-Review
Triage System.

Supports three degradation levels:
mild, moderate and severe.
"""

import hashlib
import numpy as np

from PIL import Image, ImageFilter
from io import BytesIO

RANDOM_SEED = 42


def apply_blur(image, radius):

    return image.filter(
        ImageFilter.GaussianBlur(radius=radius)
    )

def apply_noise(image, sigma, rng):

    pixels = np.array(image).astype(np.float32)

    noise = rng.normal(
        loc=0,
        scale=sigma,
        size=pixels.shape
    )

    noisy_pixels = pixels + noise

    noisy_pixels = np.clip(
        noisy_pixels, 0, 255
    ).astype(np.uint8)

    return Image.fromarray(noisy_pixels)


def apply_rotation(image, angle):

    return image.rotate(
        angle,
        resample=Image.Resampling.BICUBIC,
        expand=True,
        fillcolor=255
    )

def apply_shadow(image, strength, direction):

    pixels = np.array(image).astype(np.float32)

    height, width = pixels.shape

    gradient = np.linspace(
        1 - strength,
        1,
        width
    )

    if direction == "right":
        gradient = gradient[::-1]

    shadow = np.tile(
        gradient,
        (height, 1)
    )

    result = pixels * shadow

    result = np.clip(
        result, 0, 255
    ).astype(np.uint8)

    return Image.fromarray(result)


def apply_resolution_reduction(image, scale):

    width, height = image.size

    new_width = max(1, int(width * scale))
    new_height = max(1, int(height * scale))

    return image.resize(
        (new_width, new_height),
        Image.Resampling.LANCZOS
    )


def apply_compression(image, quality):

    buffer = BytesIO()

    image.save(
        buffer,
        format="JPEG",
        quality=quality
    )

    buffer.seek(0)

    with Image.open(buffer) as compressed:
        return compressed.copy()

DEGRADATION_CONFIG = {
    "mild": {
        "blur": (0.3, 0.8),
        "noise": (2, 5),
        "rotation": 2,
        "shadow": (0.05, 0.15),
        "resolution": (0.85, 1.0),
        "compression": (80, 95),
        "num_operations": 2
    },

    "moderate": {
        "blur": (0.8, 1.8),
        "noise": (5, 12),
        "rotation": 5,
        "shadow": (0.15, 0.35),
        "resolution": (0.60, 0.85),
        "compression": (45, 80),
        "num_operations": 3
    },

    "severe": {
        "blur": (1.8, 3.5),
        "noise": (12, 25),
        "rotation": 10,
        "shadow": (0.35, 0.60),
        "resolution": (0.35, 0.60),
        "compression": (15, 45),
        "num_operations": 4
    }
}

def degrade_image(image, severity, page_id):

    config = DEGRADATION_CONFIG[severity]

    # Reproducible random seed for each page variant
    seed_text = f"{RANDOM_SEED}_{page_id}_{severity}"

    seed = int.from_bytes(
        hashlib.sha256(seed_text.encode()).digest()[:8],
        byteorder="big"
    )

    rng = np.random.default_rng(seed)

    image = image.convert("L")

    operations = [
        "rotation",
        "shadow",
        "blur",
        "resolution",
        "noise",
        "compression"
    ]

    selected_operations = rng.choice(
        operations,
        size=config["num_operations"],
        replace=False
    )

    parameters = {}

    # Apply selected operations in a consistent order
    for operation in operations:

        if operation not in selected_operations:
            continue

        if operation == "rotation":

            angle = float(rng.uniform(
                -config["rotation"],
                config["rotation"]
            ))

            image = apply_rotation(image, angle)
            parameters["rotation"] = angle

        elif operation == "shadow":

            strength = float(
                rng.uniform(*config["shadow"])
            )

            direction = str(
                rng.choice(["left", "right"])
            )

            image = apply_shadow(
                image, strength, direction
            )

            parameters["shadow"] = {
                "strength": strength,
                "direction": direction
            }

        elif operation == "blur":

            radius = float(
                rng.uniform(*config["blur"])
            )

            image = apply_blur(image, radius)
            parameters["blur"] = radius

        elif operation == "resolution":

            scale = float(
                rng.uniform(*config["resolution"])
            )

            image = apply_resolution_reduction(
                image, scale
            )

            parameters["resolution"] = scale

        elif operation == "noise":

            sigma = float(
                rng.uniform(*config["noise"])
            )

            image = apply_noise(image, sigma, rng)
            parameters["noise"] = sigma

        elif operation == "compression":

            quality = int(rng.integers(
                config["compression"][0],
                config["compression"][1] + 1
            ))

            image = apply_compression(image, quality)
            parameters["compression"] = quality

    return image, parameters