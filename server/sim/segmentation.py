# server/sim/segmentation.py
from typing import List

class Segment:
    def __init__(self, pid:str, seg_id:int, size:int):
        self.pid = pid; self.seg_id = seg_id; self.size = size

class Memory:
    def __init__(self, total:int):
        self.total = total
        self.blocks = [{'start':0, 'size':total, 'free':True, 'seg':None}]

    def allocate_segment(self, seg:Segment, strategy:str='first'):
        best_idx = None
        for i,b in enumerate(self.blocks):
            if b['free'] and b['size'] >= seg.size:
                if strategy == 'first':
                    best_idx = i; break
                elif strategy == 'best':
                    if best_idx is None or b['size'] < self.blocks[best_idx]['size']:
                        best_idx = i
        if best_idx is None:
            return False
        b = self.blocks[best_idx]
        if b['size'] == seg.size:
            b.update({'free':False, 'seg': seg})
        else:
            new_block = {'start': b['start'] + seg.size, 'size': b['size'] - seg.size, 'free':True, 'seg':None}
            b.update({'size': seg.size, 'free':False, 'seg': seg})
            self.blocks.insert(best_idx+1, new_block)
        return True

    def free_segment(self, pid:str, seg_id:int):
        for b in self.blocks:
            if not b['free'] and b['seg'].pid == pid and b['seg'].seg_id == seg_id:
                b.update({'free':True, 'seg':None})
        self.coalesce()

    def coalesce(self):
        merged=[]
        for b in self.blocks:
            if merged and merged[-1]['free'] and b['free']:
                merged[-1]['size'] += b['size']
            else:
                merged.append(b.copy())
        self.blocks = merged

    def compact(self):
        used = [b for b in self.blocks if not b['free']]
        used_size = sum(b['size'] for b in used)
        free_block = {'start': used_size, 'size': self.total - used_size, 'free': True, 'seg': None}
        self.blocks = used + [free_block]

    def snapshot(self):
        result = []
        for b in self.blocks:
            if b['free']:
                result.append({'size': b['size'], 'free': True, 'seg': None})
            else:
                # Group segments by PID for better display
                seg_data = {
                    'pid': b['seg'].pid,
                    'seg_id': b['seg'].seg_id,
                    'size': b['size']
                }
                result.append({'size': b['size'], 'free': False, 'seg': seg_data})
        return result
