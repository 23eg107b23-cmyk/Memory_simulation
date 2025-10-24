from flask import Flask, jsonify, request
from flask_cors import CORS  # <-- Import CORS
from sim.partitioning import PartitioningSim
from sim.segmentation import Memory, Segment
from sim.paging import PagingSim

app = Flask(__name__)
CORS(app)  # <-- Enable CORS for all routes

# -----------------------------
# Initialize Simulation Objects
# -----------------------------
# Partitioning simulation with fixed-size blocks
partition_sim = PartitioningSim([256, 128, 512, 64, 64])  # Total: 1024

# Segmentation simulation with total memory
seg_sim = Memory(1024)

# Paging simulation (will be initialized per request)
paging_sim = None

# -----------------------------
# Partition Routes
# -----------------------------
@app.route("/api/partition/snapshot", methods=["GET"])
def snapshot_partition():
    snapshot = partition_sim.snapshot()
    return jsonify({"partitions": snapshot})

@app.route("/api/partition/allocate", methods=["POST"])
def allocate_partition():
    data = request.get_json()
    pid = data.get("pid")
    size = data.get("size")
    strategy = data.get("strategy", "first_fit")
    
    # Map frontend strategy names to backend names
    strategy_map = {
        "first_fit": "first",
        "best_fit": "best", 
        "worst_fit": "worst"
    }
    backend_strategy = strategy_map.get(strategy, "first")
    
    # Use actual simulation
    result = partition_sim.allocate(pid, size, backend_strategy)
    
    if result is not None:
        snapshot = partition_sim.snapshot()
        return jsonify({"success": True, "partitions": snapshot, "allocated_block": result})
    else:
        return jsonify({"success": False, "error": "Allocation failed - no suitable block found"})

@app.route("/api/partition/deallocate", methods=["POST"])
def deallocate_partition():
    data = request.get_json()
    pid = data.get("pid")
    
    # Use actual simulation
    partition_sim.deallocate(pid)
    snapshot = partition_sim.snapshot()
    return jsonify({"partitions": snapshot})

# -----------------------------
# Segmentation Routes
# -----------------------------
@app.route("/api/seg/snapshot", methods=["GET"])
def snapshot_seg():
    snapshot = seg_sim.snapshot()
    return jsonify({"segmentation": snapshot})

@app.route("/api/seg/allocate", methods=["POST"])
def allocate_seg():
    data = request.get_json()
    pid = data.get("pid")
    segments = data.get("segments", [])
    
    # Use actual simulation
    success_count = 0
    for i, seg_data in enumerate(segments):
        seg = Segment(pid, i, seg_data["size"])
        if seg_sim.allocate_segment(seg, "first"):  # Using first fit for now
            success_count += 1
    
    snapshot = seg_sim.snapshot()
    if success_count == len(segments):
        return jsonify({"success": True, "segmentation": snapshot})
    else:
        return jsonify({"success": False, "error": f"Only {success_count}/{len(segments)} segments allocated"})

@app.route("/api/seg/deallocate", methods=["POST"])
def deallocate_seg():
    data = request.get_json()
    pid = data.get("pid")
    
    # Use actual simulation - deallocate all segments for this process
    # We need to find all segments for this PID and deallocate them
    blocks_to_free = []
    for i, block in enumerate(seg_sim.blocks):
        if not block['free'] and block['seg'] and block['seg'].pid == pid:
            blocks_to_free.append((i, block['seg'].seg_id))
    
    for block_idx, seg_id in blocks_to_free:
        seg_sim.free_segment(pid, seg_id)
    
    snapshot = seg_sim.snapshot()
    return jsonify({"segmentation": snapshot})

@app.route("/api/seg/compact", methods=["POST"])
def compact_seg():
    # Use actual simulation
    seg_sim.compact()
    snapshot = seg_sim.snapshot()
    return jsonify({"segmentation": snapshot})

# -----------------------------
# Paging Route
# -----------------------------
@app.route("/api/paging/simulate", methods=["POST"])
def paging_simulate():
    data = request.get_json()
    frames = int(data.get("frames", 3))  # Ensure frames is an integer
    sequence = data.get("page_sequence", [])
    strategy = data.get("strategy", "fifo")
    
    # Map frontend strategy names to backend names
    strategy_map = {
        "fifo": "FIFO",
        "lru": "LRU"
    }
    backend_strategy = strategy_map.get(strategy.lower(), "FIFO")
    
    # Use actual simulation
    global paging_sim
    paging_sim = PagingSim(frames)
    result = paging_sim.access_sequence(sequence, backend_strategy)
    
    return jsonify({
        "trace": result["trace"],
        "page_faults": result["page_faults"],
        "final_memory": result["trace"][-1]["frames"] if result["trace"] else []
    })

# -----------------------------
if __name__ == "__main__":
    app.run(debug=True, port=5001)
