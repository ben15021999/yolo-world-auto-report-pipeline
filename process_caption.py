from qwen_vl_utils import process_vision_info
from transformers import Qwen2VLForConditionalGeneration, AutoTokenizer, AutoProcessor
from PIL import Image
import requests
import torch
from transformers import LlavaOnevisionProcessor, LlavaOnevisionForConditionalGeneration

# model = LlavaOnevisionForConditionalGeneration.from_pretrained(
#     "llava-hf/llava-onevision-qwen2-7b-ov-hf", device_map="cpu")
# processor = LlavaOnevisionProcessor.from_pretrained(
#     "llava-hf/llava-onevision-qwen2-7b-ov-hf")

# conversation = [
#     {
#         "role": "user",
#         "content": [
#             {"type": "text", "text": '''Create detailed captions describing the contents of the given image as detailed as
#              possible. Include the object types, textures and colors, parts of the objects, object actions,
#              precise object locations, texts, doublechecking relative positions between objects, etc.
#              Instead of describing the imaginary content, only describing the content one can
#              determine confidently from the image. Do not describe the contents by itemizing them in
#              list form. Minimize aesthetic descriptions as much as possible.'''},
#             {"type": "image"},
#         ],
#     },
# ]
# prompt = processor.apply_chat_template(
#     conversation, add_generation_prompt=True)

# image_file = "frame/Argentina_v_Saudi_Arabia_1stHalf/frame_0001.jpg"
# raw_image = Image.open(image_file)
# inputs = processor(text=prompt, images=raw_image,
#                    return_tensors='pt')

# output = model.generate(**inputs, max_new_tokens=20, do_sample=False)
# print(processor.batch_decode(output, skip_special_tokens=True)[0])


# default: Load the model on the available device(s)
model = Qwen2VLForConditionalGeneration.from_pretrained(
    "Qwen/Qwen2-VL-2B-Instruct", torch_dtype="auto", device_map="cpu"
)

# We recommend enabling flash_attention_2 for better acceleration and memory saving, especially in multi-image and video scenarios.
# model = Qwen2VLForConditionalGeneration.from_pretrained(
#     "Qwen/Qwen2-VL-2B-Instruct",
#     torch_dtype=torch.bfloat16,
#     attn_implementation="flash_attention_2",
#     device_map="auto",
# )

# default processer
processor = AutoProcessor.from_pretrained("Qwen/Qwen2-VL-2B-Instruct")

# The default range for the number of visual tokens per image in the model is 4-16384. You can set min_pixels and max_pixels according to your needs, such as a token count range of 256-1280, to balance speed and memory usage.
# min_pixels = 256*28*28
# max_pixels = 1280*28*28
# processor = AutoProcessor.from_pretrained("Qwen/Qwen2-VL-2B-Instruct", min_pixels=min_pixels, max_pixels=max_pixels)

messages = [
    {
        "role": "user",
        "content": [
            {
                "type": "image",
                "image": "./frame/Argentina_v_Saudi_Arabia_1stHalf/frame_0001.jpg",
            },
            {"type": "text", "text": '''Create detailed captions describing the contents of the given image as detailed as
             possible. Include the object types, textures and colors, parts of the objects, object actions,
             precise object locations, texts, doublechecking relative positions between objects, etc.
             Instead of describing the imaginary content, only describing the content one can
             determine confidently from the image. Do not describe the contents by itemizing them in
             list form. Minimize aesthetic descriptions as much as possible.'''},
        ],
    }
]

# Preparation for inference
text = processor.apply_chat_template(
    messages, tokenize=False, add_generation_prompt=True
)
image_inputs, video_inputs = process_vision_info(messages)
inputs = processor(
    text=[text],
    images=image_inputs,
    videos=video_inputs,
    padding=True,
    return_tensors="pt",
)
inputs = inputs.to("cpu")

# Inference: Generation of the output
generated_ids = model.generate(**inputs, max_new_tokens=128)
generated_ids_trimmed = [
    out_ids[len(in_ids):] for in_ids, out_ids in zip(inputs.input_ids, generated_ids)
]
output_text = processor.batch_decode(
    generated_ids_trimmed, skip_special_tokens=True, clean_up_tokenization_spaces=False
)
print(output_text)
