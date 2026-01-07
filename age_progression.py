import torch
from diffusers import StableDiffusionControlNetPipeline, ControlNetModel, UniPCMultistepScheduler
from controlnet_aux import OpenposeDetector
from PIL import Image
import cv2
import os


openpose = OpenposeDetector.from_pretrained("lllyasviel/ControlNet")


controlnet = ControlNetModel.from_pretrained(
    "lllyasviel/sd-controlnet-openpose",
    torch_dtype=torch.float16
)


pipe = StableDiffusionControlNetPipeline.from_pretrained(
    "SG161222/Realistic_Vision_V5.1_noVAE",
    controlnet=controlnet,
    torch_dtype=torch.float16,
    safety_checker=None
)


pipe.scheduler = UniPCMultistepScheduler.from_config(pipe.scheduler.config)
pipe.to("cuda" if torch.cuda.is_available() else "cpu")


prompt = (
    "A photorealistic portrait of the same Indian child aged into a young adult (18–20), realistic skin tone, sharp eyes, defined jawline, culturally accurate hair, DSLR lighting, centered face, clean background, no artifacts, full color, same gender."
)

negative_prompt = (
    "cartoon, anime, drawing, 3d render, cgi, illustration, blurry, low res, deformed, distorted face, doll-like, exaggerated, AI artifacts, text, watermark, grayscale, monochrome, vintage, makeup, surreal, oversaturated, unrealistic skin"
)

def age_progress_image(input_image_path, output_image_path="static/uploads/aged_output.png"):
    
    image = Image.open(input_image_path).convert("RGB")

    
    image = image.resize((512, 512))
    image_cv2 = cv2.cvtColor(cv2.imread(input_image_path), cv2.COLOR_BGR2RGB)
    image_cv2 = cv2.resize(image_cv2, (512, 512))

    
    pose_image = openpose(image)

    
    result = pipe(
        prompt=prompt,
        negative_prompt=negative_prompt,
        image=pose_image,
        num_inference_steps=30,
        guidance_scale=9.0
    )

    
    os.makedirs(os.path.dirname(output_image_path), exist_ok=True)
    result.images[0].save(output_image_path)

    return output_image_path
