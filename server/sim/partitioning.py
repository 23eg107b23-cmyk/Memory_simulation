# server/sim/partitioning.py
from typing import List, Optional, Dict

class Block:
    def __init__(self, size:int):
        self.size = size
        self.free = True
        self.pid = None

class PartitioningSim:
    def __init__(self, blocks:List[int]):
        self.blocks = [Block(s) for s in blocks]
        self.process_sizes: Dict[str,int] = {}

    def allocate(self, pid:str, size:int, strategy:str='first') -> Optional[int]:
        self.process_sizes[pid]=size
        idx = None
        if strategy == 'first':
            for i,b in enumerate(self.blocks):
                if b.free and b.size >= size:
                    idx = i; break
        elif strategy == 'best':
            best=None
            for i,b in enumerate(self.blocks):
                if b.free and b.size >= size:
                    if best is None or b.size < self.blocks[best].size:
                        best = i
            idx = best
        elif strategy == 'worst':
            worst=None
            for i,b in enumerate(self.blocks):
                if b.free and b.size >= size:
                    if worst is None or b.size > self.blocks[worst].size:
                        worst = i
            idx = worst

        if idx is not None:
            self.blocks[idx].free=False
            self.blocks[idx].pid=pid
            return idx
        return None

    def deallocate(self, pid:str):
        for b in self.blocks:
            if not b.free and b.pid==pid:
                b.free=True
                b.pid=None

    def internal_fragmentation(self) -> int:
        total=0
        for b in self.blocks:
            if not b.free:
                total += (b.size - self.process_sizes.get(b.pid,0))
        return total

    def external_fragmentation(self, req_size:int) -> int:
        free_blocks = [b.size for b in self.blocks if b.free]
        if not free_blocks: return 0
        total_free = sum(free_blocks)
        if total_free >= req_size and max(free_blocks) < req_size:
            return total_free
        return 0

    def snapshot(self):
        return [{'size':b.size, 'free':b.free, 'pid':b.pid} for b in self.blocks]
