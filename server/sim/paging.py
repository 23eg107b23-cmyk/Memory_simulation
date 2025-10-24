# server/sim/paging.py
from collections import deque
from typing import List

class PagingSim:
    def __init__(self, frames:int):
        self.frames = frames
        self.memory: List[int] = []
        self.time = 0
        self.last_used = {}  # page -> last time used
        self.faults = 0
        self.queue = deque()  # for FIFO

    def access_sequence(self, refs:List[int], policy:str='LRU'):
        self.memory = []
        self.time = 0
        self.last_used={}
        self.faults=0
        self.queue=deque()
        trace=[]
        for p in refs:
            self.time += 1
            if p in self.memory:
                self.last_used[p] = self.time
            else:
                self.faults += 1
                if len(self.memory) < self.frames:
                    self.memory.append(p)
                    self.queue.append(p)
                else:
                    if policy == 'FIFO':
                        victim = self.queue.popleft()
                        i = self.memory.index(victim)
                        self.memory[i] = p
                        self.queue.append(p)
                    elif policy == 'LRU':
                        lru = min(self.memory, key=lambda x: self.last_used.get(x,0))
                        i = self.memory.index(lru)
                        self.memory[i] = p
                    # update queue for FIFO only; LRU uses last_used
                self.last_used[p] = self.time
            trace.append({'time':self.time, 'ref':p, 'frames':list(self.memory), 'faults':self.faults})
        return {'trace':trace, 'page_faults':self.faults}
