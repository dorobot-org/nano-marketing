"""Choose a local Cycles device in the current Blender process."""
import os
import bpy

def configure(scene):
    threads = int(os.environ.get("NANO_THREADS", "0"))
    if threads:
        if not 1 <= threads <= 1024:
            raise ValueError("NANO_THREADS must be positive and at most 1024.")
        scene.render.threads_mode = 'FIXED'
        scene.render.threads = threads
    choice = os.environ.get("NANO_DEVICE", "AUTO").upper()
    backends = ("METAL", "OPTIX", "CUDA", "HIP", "ONEAPI")
    if choice not in (*backends, "AUTO", "CPU"):
        raise ValueError("Unknown NANO_DEVICE value " + choice)
    prefs = bpy.context.preferences.addons["cycles"].preferences
    candidates = backends if choice == "AUTO" else (() if choice == "CPU" else (choice,))
    for backend in candidates:
        try:
            prefs.compute_device_type = backend
            prefs.refresh_devices()
        except (TypeError, RuntimeError):
            continue
        selected = [d for d in prefs.devices if d.type == backend]
        if selected:
            for dev in prefs.devices:
                dev.use = dev.type == backend
            scene.cycles.device = "GPU"
            print("Cycles", backend, [d.name for d in selected])
            return
    if choice not in ("AUTO", "CPU"):
        raise RuntimeError(f"Cycles backend {choice} unavailable. Try NANO_DEVICE=CPU.")
    scene.cycles.device = "CPU"
    scene.cycles.denoising_use_gpu = False
    print("Cycles CPU", scene.render.threads, "threads")
