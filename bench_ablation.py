import time, json
import numpy as np
import torch
from transformers import CLIPModel

MODEL_PATH = "/virtiofs/work/bambang/deepfake/models/clip-b32"
device = "cuda"
torch.backends.cudnn.benchmark = True
model = CLIPModel.from_pretrained(MODEL_PATH, torch_dtype=torch.float16).to(device).eval()

@torch.inference_mode()
def forward_batch(n):
    x = torch.randn(n, 3, 224, 224, dtype=torch.float16, device=device)
    torch.cuda.synchronize()
    t0 = time.perf_counter()
    _ = model.get_image_features(pixel_values=x)
    torch.cuda.synchronize()
    t1 = time.perf_counter()
    return (t1 - t0) * 1000.0

print("GPU:", torch.cuda.get_device_name(0), flush=True)

# ---- Part 1: extended service-time curve ----
batch_sizes = [1,2,4,8,12,16,20,24,28,32,40,48,56,64,80,96,112,128]
N_REPS = 500
table1 = {}
for n in batch_sizes:
    for _ in range(5):
        forward_batch(n)
    lat = np.array([forward_batch(n) for _ in range(N_REPS)])
    table1[n] = dict(mean=float(lat.mean()), p50=float(np.percentile(lat,50)),
                      p95=float(np.percentile(lat,95)), p99=float(np.percentile(lat,99)),
                      max=float(lat.max()))
    print(f"n={n:4d} mean={lat.mean():.3f} p99={np.percentile(lat,99):.3f}", flush=True)
json.dump(table1, open("table1_extended.json","w"), indent=2)
print("PART1_DONE", flush=True)

# ---- Part 2: discrete-slot queue serviced by real GPU forward passes ----
rng = np.random.default_rng(12345)
SLOT_MS = 4.0
BURNIN = 500
N_SLOTS = 5000

def run_queue(B_max, T_flush_ms, lam_n, lam_p, drop_cap=None):
    q = []
    sojourns = []
    n_dropped = 0
    n_arrived = 0
    for slot in range(N_SLOTS):
        arrivals = int(rng.binomial(lam_n, lam_p))
        n_arrived += arrivals
        for _ in range(arrivals):
            if drop_cap is not None and len(q) >= drop_cap:
                n_dropped += 1
            else:
                q.append(slot)
        backlog = len(q)
        trigger = backlog >= B_max or (backlog > 0 and T_flush_ms > 0 and (slot - q[0]) * SLOT_MS >= T_flush_ms)
        if trigger and backlog > 0:
            b = min(backlog, B_max)
            svc_ms = forward_batch(b)
            dispatched = q[:b]
            q = q[b:]
            for a_slot in dispatched:
                wait_ms = (slot - a_slot) * SLOT_MS
                if slot >= BURNIN:
                    sojourns.append(wait_ms + svc_ms)
    return np.array(sojourns), n_arrived, n_dropped

def summarize(soj):
    if len(soj) == 0:
        return dict(n=0)
    return dict(n=len(soj), mean=float(soj.mean()), p50=float(np.percentile(soj,50)),
                p95=float(np.percentile(soj,95)), p99=float(np.percentile(soj,99)),
                p999=float(np.percentile(soj,99.9)), max=float(soj.max()))

ablation = {}
B_MAX_GRID = [16, 32, 48, 64]
TFLUSH_MS_GRID = [0, 4, 8, 16]
for B_max in B_MAX_GRID:
    lam_n = int(np.ceil(B_max * 1.25))
    lam_p = 0.75
    for Tf in TFLUSH_MS_GRID:
        t0 = time.time()
        soj, n_arr, n_drop = run_queue(B_max, Tf, lam_n, lam_p, drop_cap=None)
        key = f"Bmax{B_max}_Tflush{Tf}"
        ablation[key] = dict(B_max=B_max, T_flush_ms=Tf, lam_n=lam_n, lam_p=lam_p,
                              wall_s=time.time()-t0, n_arrived=n_arr, n_dropped=n_drop,
                              **summarize(soj))
        print(key, ablation[key], flush=True)
json.dump(ablation, open("ablation_grid.json","w"), indent=2)
print("PART2_DONE", flush=True)

# ---- Part 3: baselines (no-batching; drop-tail fixed buffer) ----
baselines = {}
# (a) No-batching: B_max=1, immediate dispatch, unbounded queue -> watch backlog grow
B_max, Tf = 1, 0
lam_n, lam_p = int(np.ceil(32 * 1.25)), 0.75  # same offered load as the Bmax=32 point
soj_nb, n_arr_nb, n_drop_nb = run_queue(B_max, Tf, lam_n, lam_p, drop_cap=2000)
baselines["no_batching_Bmax1"] = dict(B_max=B_max, T_flush_ms=Tf, lam_n=lam_n, lam_p=lam_p,
                                       buffer_cap=2000, n_arrived=n_arr_nb, n_dropped=n_drop_nb,
                                       drop_rate=n_drop_nb/max(n_arr_nb,1), **summarize(soj_nb))
print("no_batching_Bmax1", baselines["no_batching_Bmax1"], flush=True)

# (b) Drop-tail heuristic: same B_max=32 as our validated point, but finite buffer cap (2x B_max)
B_max, Tf = 32, 0
lam_n, lam_p = int(np.ceil(32 * 1.25)), 0.75
cap = 2 * B_max
soj_dt, n_arr_dt, n_drop_dt = run_queue(B_max, Tf, lam_n, lam_p, drop_cap=cap)
baselines["drop_tail_Bmax32_cap64"] = dict(B_max=B_max, T_flush_ms=Tf, lam_n=lam_n, lam_p=lam_p,
                                            buffer_cap=cap, n_arrived=n_arr_dt, n_dropped=n_drop_dt,
                                            drop_rate=n_drop_dt/max(n_arr_dt,1), **summarize(soj_dt))
print("drop_tail_Bmax32_cap64", baselines["drop_tail_Bmax32_cap64"], flush=True)

json.dump(baselines, open("baselines.json","w"), indent=2)
print("PART3_DONE ALL_DONE", flush=True)
