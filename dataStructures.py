from abc import ABC, abstractmethod
# from enum import Enum

class _AbstractQueue(ABC):
    """
    Abstract FiFo
    """
    def __init__(self, maxSize: int = -1):
        self._l = list()
        self._maxSize = maxSize

    def __iter__(self):
        for i in self._l:
            yield i

    def __str__(self) -> str:
        return str([i for i in self])
    
    def __repr__(self) -> str:
        return f"{self.__qualname__}({self._l}{f', {self._maxSize}' if self._maxSize else ''})"
    
    def __len__(self):
        return len(self._l)

    @abstractmethod
    def find(self, item):
        """
        Find an item at an index
        """
        index = 0
        for i in self:
            if i == item:
                return index
            index += 1
        return None

    @abstractmethod
    def isFull(self) -> bool:
        return len(self._l) == self._maxSize

    @abstractmethod
    def isEmpty(self) -> bool:
        return len(self._l) == 0

    @abstractmethod
    def enqueue(self, item) -> bool:
        if self.isFull():
            return False
        self._l.append(item)
        return True

    @abstractmethod
    def dequeue(self):
        if self.isEmpty():
            return None
        return self._l.pop(0)

    @abstractmethod
    def clear(self):
        self._l.clear()

    @abstractmethod
    def peek(self, index: int):
        return self._l[index]
    
    def getMaxSize(self):
        return self._maxSize

class Queue(_AbstractQueue):
    def isFull(self):
        super().isFull()

    def isEmpty(self) -> bool:
        return super().isEmpty()
    
    def enqueue(self, item) -> bool:
        return super().enqueue(item)
    
    def dequeue(self):
        return super().dequeue()
    
    def clear(self):
        return super().clear()

class CircularQueue(_AbstractQueue):
    def __init__(self, maxSize: int):
        super().__init__(maxSize)
        [self._l.append(0) for _ in range(maxSize)]
        self._head = 0
        self._tail = 0
        self._size : int = 0
    
    def __iter__(self):
        if self._size == 0:
            return
        elif self._head <= self._tail:
            for i in range(self._tail, self._maxSize):
                yield self._l[i]
            for i in range(self._head):
                yield self._l[i]
        else:
            for i in range(self._tail, self._head):
                yield self._l[i]

    def __getitem__(self, key):
        if isinstance(key, slice):
            raise NotImplementedError
            start, stop, step = key.indices(len(self))
            if step != 1:
                raise NotImplementedError("Step Size must be one")
            q = CircularQueue((stop - start) + 1)
            for i in range(self._circlifyIndex(start), self._circlifyIndex(stop)):
                q.enqueue(self[i])
            return q
        else:
            return self._l[self._circlifyIndex(key)]
        

    def __repr__(self) -> str:
        return f"{self.__class__.__name__}({self.__str__()}, _size={self._size}, _maxSize={self._maxSize})"
    
    def __len__(self):
        return self._size

    def _circlifyIndex(self, index: int):
        """
        normalizes the index to be relative to the head, making it fit the Circular Queue's implementation
        """
        return (self._head + index) % self._size

    def _incrementHead(self):
        self._head = (self._head + 1) % self._maxSize

    def _incrementTail(self):
        self._tail = (self._tail + 1) % self._maxSize

    def isFull(self) -> bool:
        return self._size == self._maxSize
    
    def isEmpty(self) -> bool:
        return self._size == 0

    def peek(self, index: int):
        """
        Gets the value at an index
        """
        return super().peek(self._circlifyIndex(index))

    def peekHead(self):
        """
        Gets the most recently enqueued value
        """
        if self._size == 0:
            return None
        return self._l[self._head]
    
    def peekTail(self):
        """
        Gets the least recently enqueued value
        """
        if self._size == 0:
            return None
        return self._l[self._tail]

    def pluck_index(self, index):
        """
        remove an index from the list and then repopulate it
        """
        arr = list(self)
        arr.pop(index)

        self.clear()
        for i in arr:
            self.enqueue(i)

    def find(self, item):
        index = self._head
        for i in self:
            if i == item:
                return index % self._size
            index += 1
        return None
    
    def find_and_append(self, item):
        """
        Find the first instance of the item and put it at the end of the list

        Returns a boolean indicating whether it was successful or not
        """
        if self.isEmpty():
            return False

        found_index = self.find(item)
        if found_index == None:
            return False
        self.pluck_index(found_index)
        self.enqueue(item)
        return True

    def dequeue(self):
        """
        Remove an item from the list
        """
        if self.isEmpty():
            return None
        val = self._l[self._tail]
        self._incrementTail()
        self._size -= 1
        return val

    def enqueue(self, item):
        """
        Push an item onto the list. Will dequeue if full
        """
        old_val = None
        if self.isFull():
            old_val = self.dequeue()
        self._l[self._head] = item
        self._incrementHead()
        self._size += 1
        return old_val
    
    def clear(self):
        self._size = 0
        self._head = 0
        self._tail = 0



def _test_contains(queue, num, expecting):
    print(f"Check to see if {num} is in queue,", "expecting true" if expecting else "expecting false")
    if num in queue:
        print(f"True, {num} is in the Queue")
    else:
        print(f"False, {num} is not in the Queue")

def main():
    size = 5
    queue = CircularQueue(size)
    print("empty", queue)
    queue.enqueue(0)
    queue.enqueue(1)
    print("[0,1]", queue)
    queue.clear()
    print("empty", queue)
    for i in range(100, 100 + queue.getMaxSize()):
        queue.enqueue(i)
    print("Full", queue)
    print("get all indicies")
    test_str = ""
    for i in range(len(queue)):
        if test_str != "":
            test_str += ", "
        test_str += str(queue[i])
    print(test_str)
    print(101, "is second item, use find")
    print(101, "is at index", queue.find(101))
    print("confirm with array op,", queue[1])
    queue.enqueue(5)
    print("Overflow", queue)
    print(f"head index, tail index: {queue._head}, {queue._tail}")
    _test_contains(queue, 100, False)
    _test_contains(queue, 5, True)
    queue.dequeue()
    print("remove first", queue)
    # print("array slice in half, front", queue[:queue._size//2])
    # print("array slice in half, back", queue[queue._size//2:]) # fails
    print("before pluck", queue)
    queue.pluck_index(queue._size-1)
    print("Pluck last index", queue)
    queue.find_and_append(103)
    print("find and append 103", queue)
    queue.find_and_append(104)
    print("find and append 104", queue)
    while(queue.dequeue()): pass
    print("empty", queue)
    print("done")
    

if __name__ == "__main__":
    main()