import logging

logger = logging.getLogger(__name__)

try:
    import torch
    from transformers import AutoModelForCausalLM, AutoTokenizer
    HAS_LOCAL_MODELS = True
except ImportError:
    HAS_LOCAL_MODELS = False
    logger.warning("Local transformers/torch not installed. Phi-3 will mock.")

model = None
tokenizer = None

def init_phi():
    global model, tokenizer
    if not HAS_LOCAL_MODELS:
        return
        
    model_name = "microsoft/phi-3-mini-4k-instruct"
    logger.info(f"Loading local model: {model_name} onto GPU...")
    
    tokenizer = AutoTokenizer.from_pretrained(model_name)
    model = AutoModelForCausalLM.from_pretrained(
        model_name,
        torch_dtype=torch.float16,
        device_map="auto" # Automatically uses GPU if available
    )
    logger.info("Local Phi-3 loaded successfully.")

async def phi_generate(prompt: str) -> str:
    """
    Ultra-cheap local response generation for simple queries.
    """
    if not HAS_LOCAL_MODELS or model is None:
        return "This is a mock Phi-3 local response."
        
    try:
        # Move inputs to CUDA to match device_map="auto"
        inputs = tokenizer(prompt, return_tensors="pt").to("cuda")
        
        # Generate with low token count for speed
        outputs = model.generate(**inputs, max_new_tokens=50)
        
        response = tokenizer.decode(outputs[0], skip_special_tokens=True)
        # Extract just the generated portion (removing the prompt if it echoed)
        return response.replace(prompt, "").strip()
    except Exception as e:
        logger.error(f"Local Phi-3 execution failed: {e}")
        return "I can help with that."
