from abc import ABC, abstractmethod
from dataStructures import CircularQueue
from history import History
import random

class Cache(ABC):
    def __repr__(self) -> str:
        if self._blocks_per_set > 1:
            return f"{self.__qualname__}({self._words_per_block}B blocks in {self._blocks_per_set}-way Set Associative. {self._number_of_sets} Sets and {self._blocks} Blocks)"
        else:
            return f"{self.__qualname__}({self._words_per_block}B blocks Direct Mapped. {self._blocks} Blocks)"

    def __init__(self, blocks, blocks_per_set, word_per_block):
        self._number_of_sets = blocks // blocks_per_set
        self._blocks_per_set = blocks_per_set
        self._blocks = blocks
        self._words_per_block = word_per_block
        self._sets = [[-1 for _ in range(self._blocks_per_set)] for _ in range(self._number_of_sets)]

        self.history = History()

    def _writeHistory(self, wasHit: bool, addr: int, setIndex: int, blockIndex: int, replaced: int | None = None):
        replace_txt = ""
        if replaced is None:
            replace_txt = "N/A"
        elif replaced == -1:
            replace_txt = "Invalid"
        else:
            replace_txt = f"{replaced}"
        self.history.append(f"Hit:{wasHit},\tRawAddr:{addr},\tRealAddr:{self._getBlockAddr(addr)},\tSetIndex:{setIndex},\tBlockIndex:{blockIndex},\tReplaced:{replace_txt}")

    def _getBlockValue(self, setIndex: int, blockIndex: int):
        return self._sets[setIndex][blockIndex]

    def _getBlockAddr(self, addr: int) -> int:
        return addr // self._words_per_block

    def _getSetIndex(self, addr: int) -> int:
        return int(self._getBlockAddr(addr) % self._number_of_sets)

    def getNumSlots(self) -> int:
        return self._blocks_per_set

    def _setBlockValue(self, setIndex: int, blockIndex: int, addr: int):
        self._sets[setIndex][blockIndex] = addr

    def _hit(self, addr: int, inCache: bool, setIndex: int, blockIndex: int):
        if inCache:
            print(f"Hit for {addr} located at" + ("" if self._blocks_per_set == 1 else f" Set {setIndex} in"), f"block {setIndex if self._blocks_per_set == 1 else blockIndex}")
            self._writeHistory(inCache, addr, setIndex, blockIndex)
            return True
        else:       
            return False

    def _findInSet(self, value: int, setIndex: int):
        l = self._sets[setIndex]
        for i in range(len(l)):
            if l[i] == value:
                return i
        return -1

    def _nextEmpty(self, setIndex: int):
        return self._findInSet(-1, setIndex)

    @abstractmethod
    def reset(self):
        self.history.append("Cache Cleared")
        for i in range(len(self._sets)):
            for j in range(len(self._sets[i])):
                self._sets[i][j] = -1

    @abstractmethod
    def _getNext(self, setIndex):
        pass

    @abstractmethod
    def push(self, addr: int) -> int:
        pass

    def addrInCache(self, addr) -> tuple[bool, int, int, int]:
        normalizedAddr = self._getBlockAddr(addr)
        setIndex = self._getSetIndex(addr)
        blockIndex = self._findInSet(normalizedAddr, setIndex)
        
        if blockIndex != -1:
            return True, setIndex, blockIndex, normalizedAddr
        else:
            return False, setIndex, -1, normalizedAddr

class RandomCache(Cache):
    def __init__(self, blocks, blocks_per_set, block_size) -> None:
        super().__init__(blocks, blocks_per_set, block_size)

    def _getNext(self, setIndex):
        return random.randint(0, self.getNumSlots() - 1)

    def reset(self):
        return super().reset()

    def push(self, addr: int):
        inCache, setIndex, blockIndex, normalizedAddr = self.addrInCache(addr)
        if self._hit(addr, inCache, setIndex, blockIndex):
            return addr
        else:
            blockIndex = self._getNext(setIndex)
            oldVal = self._getBlockValue(setIndex, blockIndex)
            self._writeHistory(inCache, addr, setIndex, blockIndex, oldVal)
            print(f"Miss! :(\nPutting {addr}" +"" if self._blocks_per_set == 1 else f" in Set {setIndex}", f"in block {setIndex if self._blocks_per_set == 1 else blockIndex}. Replacing {(oldVal if oldVal != -1 else 'Invalid')}")
            self._setBlockValue(setIndex, blockIndex, normalizedAddr)
        return oldVal
            
    
class LRUCache(Cache):
    def __init__(self, blocks, blocks_per_set, block_size) -> None:
        super().__init__(blocks, blocks_per_set, block_size)
        self._LRUS = [CircularQueue(blocks_per_set) for _ in range(self._number_of_sets)]
        
    def reset(self):
        super().reset()
        for LRU in self._LRUS:
            LRU.clear()

    def _getNext(self, setIndex):
        pass

    def push(self, addr: int):
        inCache, setIndex, blockIndex, normalizedAddr = self.addrInCache(addr)
        LRU : CircularQueue = self._LRUS[setIndex]
        if self._hit(addr, inCache, setIndex, blockIndex):
            LRU.find_and_append(normalizedAddr)
            return addr
        else:
            popped = LRU.enqueue(normalizedAddr)
            if popped is not None:
                oldVal = popped
            else:
                oldVal = -1

            blockIndex = self._findInSet(oldVal, setIndex)
            self._writeHistory(inCache, addr, setIndex, blockIndex, oldVal)
            print(f"Miss! :(\nPutting {addr} at" + ("" if self._blocks_per_set == 1 else f"Set {setIndex} in"), f"block {setIndex if self._blocks_per_set == 1 else blockIndex}. Replacing {(oldVal if oldVal != -1 else 'Invalid')}")
            self._setBlockValue(setIndex, blockIndex, normalizedAddr)
        return oldVal
            
