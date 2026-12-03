

class History:
    def __repr__(self) -> str:
        h = ''
        for i in self._history:
            h += '\n' + i
        return f"History({self._length} items)" + f": {h}" if self._length > 0 else ""

    def __init__(self) -> None:
        self._history = list()
        self._length = 0

    def append(self, item: str):
        self._history.append(item)
        self._length += 1

    def clear(self):
        self._history.clear()
        self._length = 0