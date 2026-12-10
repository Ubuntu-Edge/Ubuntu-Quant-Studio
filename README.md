# Quant Studio

**Status: in development.** Early version, Windows only.

Quant Studio makes a smaller copy of an AI model so it can run on an ordinary
computer. It runs fully offline on the CPU: no GPU, no cloud, no account.
Smaller copies lose a little quality. Your original file is never changed.

## What you need (nothing else)
1. A Windows computer with enough free disk space and RAM (a model needs
   roughly its own size in free RAM while it is being shrunk).
2. **Python 3.9 or newer.** Check by opening a terminal and running
   `python --version`. If it is missing, install it from https://www.python.org/downloads/
3. **llama.cpp** (free, does the real work).
   - Go to https://github.com/ggml-org/llama.cpp/releases
   - Open the latest release and download the zip with **win** and **cpu** in
     its name (skip CUDA, Vulkan and HIP unless you have that GPU).
   - Extract it to `C:\llama.cpp` so that `llama-quantize.exe` sits directly in it.
4. **A model file.** This is the AI you want to shrink. It must be a `.gguf` file
   in full precision (F16, BF16 or Q8_0). Do not start from an already-shrunk file.
   - For a first try, use a small one: Qwen2.5-1.5B-Instruct, file
     `qwen2.5-1.5b-instruct-fp16.gguf` (about 3.4 GB, Apache-2.0 licence), from
     https://huggingface.co/Qwen/Qwen2.5-1.5B-Instruct-GGUF/tree/main
   - Create the folder `C:\llama.cpp\models` and save the file there.

## Run it
    python app.py
Then open http://localhost:8765 in your browser, pick a model and a level, and
press Quantize. If you are not sure which level, keep Q4_K_M. The new file is
saved next to the original in `C:\llama.cpp\models`.

## What the levels mean
Smaller number = smaller file and lower quality. Q8_0 is largest and closest
to the original. Q4_K_M is the usual balance. Q2_K is smallest with the most loss.

## Not working yet
- Live progress while shrinking (the page just waits).
- Measuring how much quality was lost.
- Mac and Linux.
